import argparse

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import A2ATool, PromptAgentDefinition

from lab_common import FOUNDRY, agent, credential, request
from lab_config import CONNECTIONS

COST = (
    "COST_OK; order DEMO-ORDER for DEMO-UNIT totals USD 1,100: towing USD 300, "
    "labor USD 500, parts USD 250, fees USD 50. DEMO-TOW: pickup at Sample "
    "Depot, 20 billed km to Sample Workshop; USD 100 hookup + 20 km at "
    "USD 10/km. DEMO-ASSET: four years in service. DEMO-PM: last scheduled "
    "PM recorded complete six weeks earlier. These records do not establish cause."
)
INSPECTION = (
    "EVIDENCE_OK: inspection reports a loose mounting bracket on DEMO-UNIT; "
    "no qualified disposition recorded. Refer to qualified fleet review under fleet policy."
)
LEAVES = {
    "A": ("LEAF_STATUS DEMO-UNIT", "OPS_OK: breakdown recorded; recovery complete; "
          "in service bay. This is recorded status, not clearance."),
    "B": ("LEAF_COST DEMO-ORDER", COST),
    "C": ("LEAF_INSPECTION DEMO-REPORT", INSPECTION),
}
ROUTES = {
    "AB": ("ENTRY_EXPLAIN DEMO-ORDER", "Service & Cost", "COST_OK"),
    "BA": ("ENTRY_STATUS DEMO-UNIT", "Fleet Operations", "OPS_OK"),
    "AC": ("ENTRY_INSPECTION DEMO-REPORT", "Inspection & Equipment Evidence", "EVIDENCE_OK"),
}


def main():
    parser = argparse.ArgumentParser(description="Create or wire synthetic lab agent versions.")
    parser.add_argument("action", choices=("create", "wire", "delete"))
    parser.add_argument("side", choices=LEAVES)
    parser.add_argument("--evidence", action="store_true", help="Add A's optional route to C")
    parser.add_argument("--leaf-only", action="store_true", help="Wire no outbound routes")
    parser.add_argument("--confirm", action="store_true", help="Confirm deletion of all lab agent versions")
    args = parser.parse_args()
    if args.evidence and (args.action != "wire" or args.side != "A" or args.leaf_only):
        parser.error("--evidence requires 'wire A' without --leaf-only")
    if args.action == "wire" and args.side == "C" and not args.leaf_only:
        parser.error("C has no outbound routes")
    if args.leaf_only and args.action != "wire":
        parser.error("--leaf-only is an option for wire")
    item = agent(args.side)
    if args.action == "delete":
        if not args.confirm:
            parser.error("delete requires --confirm")
        with credential() as cred:
            request("DELETE", item.api, cred, FOUNDRY, params={"api-version": "v1"})
        print(f"Delete accepted for {item.name}.")
        return
    routes = []
    if args.action == "wire" and not args.leaf_only:
        routes = [args.side + ("B" if args.side == "A" else "A")]
        if args.evidence:
            routes.append("AC")
    leaf, reply = LEAVES[args.side]
    instructions = [f"For exactly '{leaf}', return '{reply}' without calling any tool."]
    with credential() as cred, AIProjectClient(endpoint=item.project, credential=cred) as project:
        tools = []
        for route in routes:
            entry, label, _ = ROUTES[route]
            connection = project.connections.get(CONNECTIONS[route])
            tools.append(A2ATool(a2a_version="1.0", project_connection_id=connection.id))
            instructions.append(
                f"For exactly '{entry}', call the {label} A2A tool once with exactly "
                f"'{LEAVES[route[1]][0]}', then relay its actual answer and record references."
            )
        instructions += [
            "For any other input, reply UNSUPPORTED without calling a tool.",
            "Do not invent tool results, retry failures, clear or dispatch vehicles, "
            "or authorize equipment movement.",
        ]
        version = project.agents.create_version(
            agent_name=item.name,
            definition=PromptAgentDefinition(
                model=item.model, instructions=" ".join(instructions), tools=tools
            ),
        )
        print(f"{version.name}: version {version.version}, outbound routes: {routes or 'none'}")


if __name__ == "__main__":
    main()
