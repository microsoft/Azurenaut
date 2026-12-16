# 5. Apply the pattern to a fleet pilot

[Guide home](README.md) | **5 of 8** | [← Verify authorization](04-verify-authorization.md) | [Next: Optional evidence specialist →](06-add-evidence-specialist.md)

**Design chapter, not a deployment step.** Chapters [1](01-prepare-projects.md)–[4](04-verify-authorization.md) prove the synthetic A2A path only. The contracts and controls below must be implemented and tested outside the model before onboarding fleet data.

## Synthetic example: why did this service order cost USD 1,100?

Fleet manager: “What drove the cost of this service order?” Fleet Operations resolves the authorized unit and order, then routes one cost-explanation request to Service & Cost, which reads these **synthetic** records:

| Record | What it establishes |
| --- | --- |
| `DEMO-ORDER` · service order | Tow 300 + labor 500 + parts 250 + fees 50 = **USD 1,100**. Tow is about **27%** of the total; labor is the largest single category. |
| `DEMO-TOW` · tow invoice | Pickup at Sample Depot; destination Sample Workshop. **20 billed km** at USD 10/km + USD 100 hookup = **USD 300**. Billed distance is not independent GPS verification. |
| `DEMO-ASSET` · asset register | **Four years** in service at the event. |
| `DEMO-PM` · maintenance history | Latest scheduled PM recorded complete **six weeks** before the event. One completed record does not establish maintenance quality or the cause of failure. |

Example answer: “The order totaled USD 1,100. Labor accounted for USD 500 and the tow for USD 300 (about 27%). The tow invoice lists Sample Depot to Sample Workshop, 20 billed km. The unit had been in service for four years and its last scheduled PM was recorded complete six weeks earlier. These records explain the bill, not the cause of the breakdown.” Show authorized record references and flag missing or disputed charges instead of estimating them.

For a replacement question, use a comparable time window and normalize exposure. In a separate fictional cohort, three units of Type X logged four corrective repairs and USD 4,000 over 40,000 km (one repair and USD 1,000 per 10,000 km); three units of Type Y logged three repairs and USD 3,000 over 60,000 km (0.5 repairs and USD 500 per 10,000 km). Check recorded PM completion for each cohort over the same window. Treat the differences as a **review signal**, not a model-level failure finding or buy/replace recommendation. Report cohort size, repeat incidents per unit, window and coverage; check duty cycles, payload, terrain, distance and age mix, warranty offsets, shop rates, missing invoices and downtime. Don't compare raw totals alone or infer causation from PM completion.

## Read tools and routing at the trusted boundary

These are proposed **application contracts**, not built-in Foundry tools. Implement and test them in a trusted app or tool service before using live records. Arguments below identify the requested record; identity and scope come from server-side verified context, never from arguments supplied by an agent.

| Fleet manager intent | Route / scoped read | Response boundary |
| --- | --- | --- |
| “Which units are operating or broken down?” | A: `list_unit_status(as_of)`; `get_breakdown(unit_ref)` | Return authorized units only, source timestamps and status; label stale or unknown data. No dispatch. |
| “What's the recorded rating for this removable attachment? Is the receiving unit listed in an approved record?” | A: `get_equipment_spec(asset_ref)`; `get_approved_fitment(asset_ref, from_unit_ref, to_unit_ref)` | Authorize equipment and both units separately. Return approved record, revision, configuration and units (e.g., `500 kg` rated load in a fictional spec); don't confuse rated load with the weight of the equipment. No approval inferred from rating or model name. Missing, conflicting or stale approval goes to qualified equipment staff; no move instructions. |
| “The inspection notes a loose mounting bracket. What does the record say?” | A: `get_inspection(report_ref)`; `get_triage_policy(policy_version)` | Present the reported defect, inspection/time, current recorded disposition (or unknown), and the fleet policy escalation path to qualified review. Do not assign a roadworthiness or dispatch outcome, clear the vehicle, or defer repair. If no reviewed disposition is available, say it is unresolved and needs qualified review under policy; the agent makes no state change. |
| “What made this service order expensive?” | A → B: `get_service_order(order_ref)`, `get_tow_invoice(tow_ref)`, `get_pm_history(unit_ref, window)` | Enforce service/cost access, verify every relation to the authorized unit and order, return itemized charges and provenance. |
| “Do some models have repeat repairs despite PM?” | A → B: `compare_repair_pm(cohort_ref, window)` | Use only authorized units and approved aggregates; return denominators, rates and caveats. Flag incomplete records and small cohorts; no procurement action. |
| “Check recorded recovery status” (deliberate reverse test only) | Trusted operator starts B → A: `get_recovery_status(unit_ref)` | Return only the approved status fields for the one authorized unit. No broad status list, new data access for B, or callback. Keep disabled in customer deployment unless needed. |

### Enforcement design

1. The front-door app verifies the signed-in user's token and maps the user and active customer/account selection to server-side entitlements for units, actions and record classes. Treat customer IDs, unit IDs, natural language and tool outputs as untrusted; authorize exact IDs and relationships on every read, including aggregate and equipment lookup. Fail closed on unknown, stale or missing context. Use a read-only data identity, parameterized queries and mandatory account/unit predicates, not unrestricted SQL or a prompt that says “only show this customer's data.”
2. The app chooses the allowed entry operation and delegation from a fixed route table. A trusted broker/tool layer correlates an opaque short-lived request reference with server-side state: user, account, allowed unit/order, operation, recipient and hop budget. Validate the authenticated workload identity and match the request binding again at each tool call; the reference alone confers no authority. Do not send bearer tokens, raw entitlement grants or reusable secrets in prompts. Native A2A app-only identity proves the calling workload, not the fleet manager. If the proposed managed runtime integration cannot supply a verifiable binding at the trusted boundary, keep regulated fleet access outside that path: retrieve approved scoped facts in the app and send only the minimum needed facts to Service & Cost, or use a broker-controlled invocation flow.
3. Enforce one A2A hop in the broker/orchestrator; leaf routes cannot delegate. Service & Cost cannot enumerate accounts or fetch general operations data. The lab's reverse role grants endpoint invocation, not permission to just one intent. Don't grant B access to the customer-facing Operations endpoint for a reverse pilot call unless the trusted boundary enforces the narrow status route; otherwise keep the reverse grant lab-only or use a dedicated, restricted status surface. If direct invocation, a different agent version or free-form routing could bypass these controls, don't expose that route to pilot users. Record correlation ID, route and hop count, source/target identities and versions, entitlement decision, approved record references, tool/call status and data freshness in restricted traces. Omit access tokens and redact raw invoices and inspection notes from telemetry.

## Internal-fleet trial and release gates

1. **Synthetic first.** Build two fictional accounts with overlapping unit labels and different unit/order relationships. Seed the tow fixture, a stale status, an inspection report with no reviewed disposition, an unknown equipment fitment, and a cohort with incomplete distance data. Check cost and distance math, record references, and human escalation text against fixtures. Do not wire write APIs or credentials that can update records.
2. **Prove denials at the server, not just in chat.** From test Account 1, request Account 2 by natural language and by exact order/unit ID; try swapping the `unit_ref` on an otherwise allowed request, requesting an equipment pair spanning accounts, expanding a cohort beyond permitted units, and replaying a request reference from another caller. Expect no foreign records, totals, existence hints or source references. The trusted tool trace must show a deny before data retrieval. Test that B cannot list units, that revoked access fails on the next checked request, and that neither wrong intent nor a leaf request can trigger another hop.
3. **Internal fleet, then customer evaluation.** After data-owner, security/privacy and fleet-safety approval, start with a small explicitly entitled internal cohort, read-only feeds, and a qualified reviewer comparing summaries against source systems and fleet policy. Track access-denial regressions, scope leaks, cost reconciliation, evidence freshness/completeness and escalation misses. Stop on any unauthorized disclosure, write attempt, invented equipment approval, or clearance/dispatch recommendation. Expand only once reviewers sign off and retention/access controls are verified. Do not treat internal approval as customer authorization.

---

[← Previous: Verify authorization](04-verify-authorization.md) | [All chapters](README.md#chapters) | [Next: Optional evidence specialist →](06-add-evidence-specialist.md)
