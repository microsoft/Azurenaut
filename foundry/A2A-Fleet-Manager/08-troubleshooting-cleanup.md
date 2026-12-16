# 8. Diagnose and clean up

[Guide home](README.md) | **8 of 8** | [← Managed identity alternatives](07-managed-identity-alternatives.md)

Use this reference from any chapter. Cleanup applies only to resources and grants you created; the optional chapters are not prerequisites.

## Diagnose failures

| Signal | Check first |
| --- | --- |
| `401` | Missing/expired token, wrong tenant or audience, or accidental use of an ARM token. Direct card discovery uses the same Entra audience as invocation; no anonymous card on this path. |
| `403` | Identify the failing hop (caller endpoint, card, remote invocation, or ARM connection creation). Check principal **object** ID, target scope, auth mode, role inheritance/propagation and network policy. With Azure MI, some access changes are subject to longer caching, particularly group-based changes; prefer direct assignments for this lab. |
| `404` | Check project and agent names, base vs card path, inbound PATCH, version-specific card URL, and that the endpoint points to the intended agent. Don't use an old Agent Application endpoint or generic `.well-known` route. |
| `429` | Check model deployment limits and Foundry quotas on both sides. Honor `Retry-After` when present; use bounded backoff and fresh requests only when appropriate. Don't create a model-side tool retry loop. |
| `400` / unexpected success | Check v1 JSON-RPC vs v0.3, conflicting version selectors, active agent version and actual tool span. A JSON-RPC error may be inside a successful HTTP response. |

## Clean up lab resources

Remove only assignments created for the lab **before** deleting agents. For example, revoke AB with `.venv/bin/python lab_access.py revoke AB --assignment-id '<returned AB ID>'`. Repeat for BA and optional AC only if those grants still exist. For an external MI grant, supply the same `--principal-id` that you used when granting. Then delete only lab-owned agents and connections. For example:

```text
.venv/bin/python lab_agents.py delete A --confirm
.venv/bin/python lab_connections.py delete AB --confirm
```

Apply the same commands to B and its BA connection, and if applicable to C and the AC connection (which belongs to A's project). Delete agents before deleting connections they reference. Remove optional MI test hosts and their identities separately; leave shared projects, roles and telemetry intact. Foundry documents A2A task/context retention of 60 days from the latest write. Do not assume deleting an endpoint immediately erases telemetry or conversations.

---

[← Previous: Managed identity alternatives](07-managed-identity-alternatives.md) | [All chapters](README.md#chapters) | [Return to guide home](README.md)
