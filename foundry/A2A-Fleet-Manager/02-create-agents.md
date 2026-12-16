# 2. Create both agents, then enable inbound A2A

[Guide home](README.md) | **2 of 8** | [← Prepare projects](01-prepare-projects.md) | [Next: Connect the agents →](03-connect-agents.md)

**Prerequisite:** Complete [chapter 1](01-prepare-projects.md) and run the commands from `fleet_a2a`.

[lab_agents.py](fleet_a2a/lab_agents.py) creates prompt-agent versions. [lab_inbound.py](fleet_a2a/lab_inbound.py) handles the Foundry data-plane PATCH and read-only identity/card checks.

```text
.venv/bin/python lab_agents.py create A
.venv/bin/python lab_agents.py create B
.venv/bin/python lab_inbound.py enable A B
.venv/bin/python lab_inbound.py verify A B
```

Use freshly named lab agents for `create`. If you already created the agents in the portal with the lab definitions, skip the two `create` commands. If the expected cards already exist, run `verify` first and skip `enable` for any agent that passes. `enable` is a write: it configures the lab card and the `responses` and `a2a` protocols on the target agent. `verify` checks both v1.0 cards and their expected skills (`unit-status` and `service-cost`), then confirms non-empty, distinct `instance_identity.principal_id` values. Stop if either check fails. For a discovery-only check, use `lab_inbound.py card A` or `card B`. A card lookup proves access for your tester, not the calling agent.

## Check endpoint version routing

New-model agents have stable endpoints without publishing a separate Agent Application. Leave **Always use latest** enabled in the Foundry **Publish** menu, or select the intended version after wiring. Inbound protocol and card configuration use the documented [API/SDK path][incoming]; seeing A2A listed in the portal is not itself proof that the v1.0 card is ready. [Endpoint configuration][configure] · [Migration and identities][migration]

---

[← Previous: Prepare projects](01-prepare-projects.md) | [All chapters](README.md#chapters) | [Next: Connect the agents →](03-connect-agents.md)

[incoming]: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/enable-agent-to-agent-endpoint
[configure]: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/configure-agent
[migration]: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/migrate-agent-applications
