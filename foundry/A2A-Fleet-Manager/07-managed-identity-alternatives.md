# 7. If you require an Azure managed identity

[Guide home](README.md) | **7 of 8** | [← Optional evidence specialist](06-add-evidence-specialist.md) | [Next: Troubleshooting and cleanup →](08-troubleshooting-cleanup.md)

**Alternative identity paths, not a required lab step.** The primary walkthrough uses each agent's Foundry-issued `instance_identity` with `AgenticIdentityToken`. Do not mix its grants with a managed-identity test. The alternatives below reuse the target endpoints from [chapter 2](02-create-agents.md) and the grant script from [chapter 4](04-verify-authorization.md).

## Foundry project managed identity

**Foundry project managed identity (native connection, conditional for this target).** Foundry documents `ProjectManagedIdentity` / `project-managed-identity` for A2A generally, with an ARM template and the project's managed principal. Inbound Foundry A2A explicitly accepts managed-identity tokens, but the Foundry-to-Foundry outbound instructions specifically select agentic identity for app-only calls; they don't demonstrate the project-MI combo against Foundry. If using this combo, validate it in your environment before relying on it: use the [documented ProjectManagedIdentity body][outgoing] in each caller project, keep the Foundry A2A base URL and `https://ai.azure.com` audience, point each tool version at its new connection and grant each **caller project's actual MI principal** at the other target scope. Use separate projects and distinct principals for an independent two-way test; all agents using that project's MI connection share its authorization. Repeat [chapter 4](04-verify-authorization.md), with no agent-identity grants masking the test. Don't infer a supported customer-assigned identity selector from this connection type.

## Customer-assigned Azure managed identity

**Customer-assigned Azure MI (direct A2A client, not a prompt-agent setting).** The [inbound contract][incoming] supports a managed identity as the incoming caller. Keep A and B in Foundry; run the calling code in a same-tenant Azure host with MI support, for example Azure Container Apps. Create two user-assigned identities if you need separately authorized callers. Attach each to its own caller app (**Settings > Identity > User assigned > Add**, [Container Apps guide][aca]). Grant the identity's **principal ID** at the intended target agent scope with `lab_access.py grant AB --principal-id '<MI object ID>'` for the A-side workload (or `grant BA` for the B-side workload); configure its **client ID** in the caller app as `A2A_MI_CLIENT_ID`. Set `A2A_URL` to B's base path for the A-side app and to A's base path for the B-side app. Run this as a lab probe in each host (e.g., a container startup/one-shot command with ingress disabled); no key or Azure CLI user login in the host. This proves the **Azure workload's MI → target** direction, not that A's native prompt runtime has assumed that identity. To make it part of a Foundry agent's runtime call path, you'd need a separately designed and authenticated broker/tool boundary; do not claim direct UAMI-to-prompt binding.

The [standalone Python probe](fleet_a2a/lab_mi_probe.py) follows Microsoft's [v1 client example][incoming], substituting an explicit [managed identity credential][mi-sdk]. In the probe image install `a2a-sdk==1.0.2`, `azure-identity==1.25.3` and `httpx==0.28.1`, as in the documented example. Set `A2A_LEAF` to `LEAF_COST DEMO-ORDER` for the A-side host calling B, and to `LEAF_STATUS DEMO-UNIT` for the B-side host calling A.

Run `python lab_mi_probe.py` inside the Azure host, not on your workstation.

Run the denied/allowed comparison for each MI by granting only one target at a time. A workstation sign-in does not validate the managed identity. Hosted Foundry agents are also a different runtime: Microsoft documents inbound hosted A2A only as v1.0 blocking single-turn `SendMessage`, and its outbound hosted example uses Toolbox/MCP (locally executed sample). Don't transpose the prompt tool code, the project infrastructure identity, or the container app's attachable UAMI onto a Foundry-hosted agent. [Hosted agents][hosted] · [A2A authentication][auth]

---

[← Previous: Optional evidence specialist](06-add-evidence-specialist.md) | [All chapters](README.md#chapters) | [Next: Troubleshooting and cleanup →](08-troubleshooting-cleanup.md)

[incoming]: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/enable-agent-to-agent-endpoint
[outgoing]: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent
[auth]: https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-to-agent-authentication
[hosted]: https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents
[aca]: https://learn.microsoft.com/en-us/azure/container-apps/managed-identity
[mi-sdk]: https://learn.microsoft.com/en-us/python/api/azure-identity/azure.identity.aio.managedidentitycredential
