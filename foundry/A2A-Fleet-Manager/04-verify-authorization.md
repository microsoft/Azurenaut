# 4. Verify authorization and both directions independently

[Guide home](README.md) | **4 of 8** | [← Connect the agents](03-connect-agents.md) | [Next: Design a fleet pilot →](05-fleet-pilot.md)

**Prerequisite:** Complete [chapter 3](03-connect-agents.md). Keep both connections and tracing enabled. Run the commands from `fleet_a2a`. Start without either runtime role grant.

## Run the authorization sequence

[lab_smoke.py](fleet_a2a/lab_smoke.py) runs one request. [lab_access.py](fleet_a2a/lab_access.py) uses the caller's principal **object ID** and **Foundry Agent Consumer** at the target **agent** scope. It creates no grants unless you run `grant`. Run the following in order, not as one batch:

| Phase | Python command(s) | Expected result |
| --- | --- | --- |
| Denied baseline, before either grant | `lab_smoke.py AB`, then `lab_smoke.py BA` | Each source starts; its remote tool call fails authorization. The outer HTTP 400 alone is inconclusive. |
| Grant and test A to B | `lab_access.py grant AB`, then `lab_smoke.py AB` and `lab_smoke.py BA` after propagation | A returns `COST_OK` with the USD 1,100 breakdown; B's remote tool is still denied. |
| Grant and test B to A | `lab_access.py grant BA`, then `lab_smoke.py BA` and `lab_smoke.py AB` after propagation | B returns `OPS_OK`; A still succeeds. |

Prefix each command with `.venv/bin/python`. Save each grant's returned assignment ID. Allow up to 10 minutes for ordinary RBAC propagation. If both directions work when only one is granted, check inherited grants and connection authentication. To repeat the negative check after success, use `lab_access.py revoke BA --assignment-id '<returned assignment ID>'`, wait for propagation, and verify only BA fails. Revoke checks the target scope, principal and role; it does not delete broader assignments.

## Check the one-hop boundary

In **Build > Agents > Traces**, record the source response ID, time, agent versions, A2A span and matching target invocation. Correlate by IDs when available or by time and synthetic intent. Expand the A2A child span for the underlying error; do not treat a chat marker or an outer `tool_user_error` as proof. Verify no callback in either target trace. The script requires a tool only on the outer Responses call; the receiver gets a leaf intent and must not delegate. A prompt is not a hard recursion boundary; [chapter 5](05-fleet-pilot.md) describes server-side enforcement.

For card-access controls, run `lab_inbound.py anonymous-card B` without credentials, then `lab_inbound.py card B` while selecting a known unprivileged same-tenant account at browser sign-in. Expect the requests to be rejected. These are separate from the runtime identity tests; don't use the author account for the unprivileged check.

The two-agent synthetic lab ends here. Continue to [pilot design](05-fleet-pilot.md) before introducing fleet data, optionally [add the evidence specialist](06-add-evidence-specialist.md), or go directly to [cleanup](08-troubleshooting-cleanup.md#clean-up-lab-resources).

---

[← Previous: Connect the agents](03-connect-agents.md) | [All chapters](README.md#chapters) | [Next: Design a fleet pilot →](05-fleet-pilot.md)
