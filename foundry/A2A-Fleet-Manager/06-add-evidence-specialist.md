# 6. Optional: add Inspection & Equipment Evidence

[Guide home](README.md) | **6 of 8** | [← Fleet pilot design](05-fleet-pilot.md) | [Next: Managed identity alternatives →](07-managed-identity-alternatives.md)

**Optional extension.** Complete the [two-agent lab](04-verify-authorization.md) first and read the [pilot boundaries](05-fleet-pilot.md). Use the same Python environment and `fleet_a2a` directory. If you do not need a third owner or permission boundary, keep two agents and continue to [cleanup](08-troubleshooting-cleanup.md#clean-up-lab-resources).

Keep the customer-facing routes **A → B** for service and cost, and **A → C** for inspection and equipment evidence. C is a leaf: **no outbound A2A tool, no grants on A or B, no dispatch or write operations**. There is no B → C or C → B route. Retire the reverse B → A smoke-test grant after [chapter 4](04-verify-authorization.md) for a strictly acyclic lab; it is not part of the customer flow. If a separate reverse status-only route is needed later, use the narrow trusted boundary in [chapter 5](05-fleet-pilot.md); never invoke it as a callback.

## Deploy and authorize C

Configure C in `lab_config.py` using the prerequisites in [chapter 1](01-prepare-projects.md). If the lab BA grant still exists, revoke it using its assignment ID as in [chapter 4](04-verify-authorization.md) and confirm `lab_smoke.py BA` fails remotely before testing the acyclic setup. C gets no outbound tool or role on A or B.

```text
.venv/bin/python lab_agents.py create C
.venv/bin/python lab_inbound.py enable C
.venv/bin/python lab_inbound.py verify A B C
.venv/bin/python lab_connections.py create AC
.venv/bin/python lab_agents.py wire A --evidence
```

This creates an AC connection in A's project and attaches both AB and AC to a new A version. Select that version if pinned. The runtime caller is A's existing Entra Agent ID, never a project managed identity or the tester. Don't run `wire A` without `--evidence` unless you intend to revert to AB only.

## Verify isolation in order

1. Run `.venv/bin/python lab_smoke.py AC` before granting the route; verify A → C authorization is denied. Run `.venv/bin/python lab_smoke.py AB` and confirm A → B still succeeds.
2. Run `.venv/bin/python lab_access.py grant AC` and save its assignment ID. After propagation rerun both smoke tests. Expect `EVIDENCE_OK` for AC and `COST_OK` for AB. Check traces for the one intended target per request, no fan-out and no callback. Native tool selection here is model-directed; a correct text marker on its own doesn't prove routing.
3. Check role inheritance and agent definitions: B has no grant on C, C has no outbound tools. A signed-in, unprivileged test account can verify C's card denial with `lab_inbound.py card C`; that does not prove a denial of B's runtime identity. Don't grant extra access to manufacture a test.
4. In the trusted pilot harness, test callback attempts, wrong intents and replayed references using [chapter 5](05-fleet-pilot.md). When the hop budget is exhausted the broker rejects another delegation; the tool layer permits only reads bound to the approved leaf intent. C cannot fetch invoices, enumerate units or write data.

## Scope C's reads and output

| Request routed by A | C's proposed allowlisted read | Expected output |
| --- | --- | --- |
| “What did the driver report for this unit?” | `get_inspection(report_ref)` and `get_triage_policy(policy_version)` | Quote the recorded defect, source/time and documented disposition, or say “no qualified disposition recorded.” Refer to the qualified fleet team under policy; never decide whether the unit can leave or defer a repair. |
| “What is the attachment's recorded rating, and what does the fitment record say?” | `get_equipment_spec(asset_ref)` and `get_approved_fitment(asset_ref, from_unit_ref, to_unit_ref)` | Return approved evidence with revision, configuration and units. Check both units and the asset; missing, stale or conflicting records go to qualified equipment staff. Never infer safe capacity/fitment or authorize a move. |

Move those read contracts from A to C when enabling the specialist; A continues to check the manager's entitlement and route the request, not duplicate the evidence policy. Give C only those record classes in the trusted tool layer, with per-request account, unit, asset and report constraints. Foundry endpoint RBAC isn't a data entitlement. The synthetic code implements only the fixed inspection probe; fitment, data-access enforcement and human escalation integrations are pilot work, not features deployed by these commands.

---

[← Previous: Fleet pilot design](05-fleet-pilot.md) | [All chapters](README.md#chapters) | [Next: Managed identity alternatives →](07-managed-identity-alternatives.md)
