# 3. Create two outbound connections and wire the tools

[Guide home](README.md) | **3 of 8** | [← Create the agents](02-create-agents.md) | [Next: Verify authorization →](04-verify-authorization.md)

**Prerequisite:** Complete [chapter 2](02-create-agents.md). Run the commands from `fleet_a2a`. Do not grant the runtime roles yet; chapter 4 starts with denied-baseline tests.

[lab_connections.py](fleet_a2a/lab_connections.py) creates or inspects a connection in the caller's project. It uses ARM for the connection and verifies the auth mode, target, category and audience without printing credentials. `lab_agents.py wire` then creates a version that attaches the saved connection as an A2A v1.0 tool and supplies the synthetic routing instructions, using the same tool definition as the [Azure SDK sample][sdk].

```text
.venv/bin/python lab_connections.py create AB
.venv/bin/python lab_connections.py create BA
.venv/bin/python lab_agents.py wire A
.venv/bin/python lab_agents.py wire B
```

If a connection already exists, use `show` instead of `create`; `create` uses ARM PUT and can replace a connection under that name. A Foundry portal alternative is **Tools > Connect tool > Custom > Agent2Agent (A2A)**, then **Connect from Foundry** with **Microsoft Entra Agent Identity**. Use the receiver's A2A base URL ending in `/endpoint/protocols/a2a`, not its card URL. Leave a custom card path unset. Confirm the saved settings with `show`. If you pinned a version, select the newly wired version in the portal.

## Understand the grant directions

| Route | Connection lives in | Runtime principal | Receiver scope |
| --- | --- | --- | --- |
| `AB` | A | A's agent principal ID | Agent B only |
| `BA` | B | B's agent principal ID | Agent A only |

The connection uses `AgenticIdentityToken` and audience `https://ai.azure.com`. Python requests `https://ai.azure.com/.default` for Foundry data-plane operations, and `https://management.azure.com/.default` for ARM. Neither token is put into a connection or prompt. Do not grant the runtime role until [chapter 4](04-verify-authorization.md). [Inbound RBAC][incoming] · [Outbound connections][outgoing]

---

[← Previous: Create the agents](02-create-agents.md) | [All chapters](README.md#chapters) | [Next: Verify authorization →](04-verify-authorization.md)

[incoming]: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/enable-agent-to-agent-endpoint
[outgoing]: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent
[sdk]: https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/ai/azure-ai-projects/samples/agents/tools/sample_agent_to_agent.py
