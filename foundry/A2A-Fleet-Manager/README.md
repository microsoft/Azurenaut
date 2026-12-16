# Fleet operations: a Foundry A2A walkthrough guide

**Synthetic lab only. All fleet records, locations, quantities and names below are fictional test fixtures. No Azure resources were deployed for this guide.**

Build two **ordinary prompt agents** in **Foundry (new)** for fleet managers. **Agent A, Fleet Operations**, is the entry point for operating status, breakdowns, inspection reports and approved equipment records. It calls **Agent B, Service & Cost**, to explain service orders and compare corrective and preventive maintenance (PM) history. A separate reverse test asks B to request one narrow status summary from A. Neither agent calls back when it receives a leaf request. Each agent has a stable endpoint and its own Entra **Agent ID**; native A2A uses Entra tokens and Azure RBAC, not API keys or delegated user tokens.

Chapters 1–4 use fixed synthetic records baked into prompts to prove the A2A path. They provision **no fleet connectors** and do **not** establish account entitlement, human triage or a production release boundary. [Chapter 5](05-fleet-pilot.md) shows how to add those controls outside the model before onboarding any fleet data.

**Recommendation:** Two agents are enough for the initial read-only pilot. Add **Agent C, Inspection & Equipment Evidence**, only when the workflow needs a separate fleet-safety/equipment owner, narrower data permissions, its own evaluation/release process, or an independent audit trail. Keep Operations as the entry point and Service & Cost as the owner of service orders, towing, PM and replacement comparisons. Don't add an agent for each topic; a scoped tool or deterministic service is enough when ownership and controls don't change.

**Identity distinction:** The primary route uses the Foundry-issued `instance_identity` via `AgenticIdentityToken`. That is not an Azure user-assigned managed identity you create and attach. If your requirement is an Azure managed identity, see [the two alternatives](07-managed-identity-alternatives.md). Don't treat the identity types as interchangeable.

## Chapters

| Chapter | What you will do | Path |
| --- | --- | --- |
| [1. Prepare two lab projects](01-prepare-projects.md) | Check permissions, models and tracing; set up Python and configure the lab scripts. | Required lab |
| [2. Create the agents](02-create-agents.md) | Create A and B, enable inbound A2A and inspect cards using the companion scripts. | Required lab |
| [3. Connect the agents](03-connect-agents.md) | Create outbound connections, wire tools and prepare target-scoped RBAC. | Required lab |
| [4. Verify authorization](04-verify-authorization.md) | Prove denied and allowed directions independently; collect trace evidence. | Required lab |
| [5. Design a fleet pilot](05-fleet-pilot.md) | Review synthetic examples, trusted read contracts, entitlements and release gates. | Design before live data |
| [6. Add the evidence specialist](06-add-evidence-specialist.md) | Extend A with a separate inspection/equipment leaf agent and isolation tests. | Optional lab extension |
| [7. Managed identity alternatives](07-managed-identity-alternatives.md) | Distinguish project MI connections from direct customer-assigned MI probes. | Alternative identity paths |
| [8. Troubleshooting and cleanup](08-troubleshooting-cleanup.md) | Diagnose failures and remove only the lab resources and grants you created. | Reference / finish |

## Choose your path

- **Run the two-agent lab:** Follow chapters [1](01-prepare-projects.md), [2](02-create-agents.md), [3](03-connect-agents.md) and [4](04-verify-authorization.md) in order, then [clean up](08-troubleshooting-cleanup.md#clean-up-lab-resources). Run the companion Python scripts from `fleet_a2a`, using the configuration and virtual environment from chapter 1.
- **Plan a fleet pilot:** Read [chapter 5](05-fleet-pilot.md) after the lab. Its application contracts and enforcement controls are proposed work, not features implemented by the lab commands.
- **Extend or change the lab:** Add [C in chapter 6](06-add-evidence-specialist.md) only if a separate owner or control boundary is needed. Read [chapter 7](07-managed-identity-alternatives.md) only if you require an Azure managed identity; it is not an extra step in the agent-identity route.

Every chapter includes a link home, its position in the guide, and previous/next navigation. Use **All chapters** to jump to another page. Troubleshooting and cleanup are available independently of the optional chapters.

**[Start: Prepare two lab projects →](01-prepare-projects.md)**
