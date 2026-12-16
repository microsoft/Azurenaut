import argparse
from uuid import UUID, uuid4

from lab_common import ARM, agent, credential, principal_id, request
from lab_config import CONNECTIONS

CONSUMER_ROLE = "eed3b665-ab3a-47b6-8f48-c9382fb1dad6"
API = {"api-version": "2022-04-01"}


def main():
    parser = argparse.ArgumentParser(description="Grant or revoke scoped access for one lab route.")
    parser.add_argument("action", choices=("grant", "revoke"))
    parser.add_argument("route", choices=CONNECTIONS)
    parser.add_argument("--assignment-id", help="Full ID printed by grant (required for revoke)")
    parser.add_argument("--principal-id", type=UUID, help="Override with an external MI object ID")
    args = parser.parse_args()
    if args.action == "revoke" and not args.assignment_id:
        parser.error("revoke requires the full --assignment-id printed by grant")
    caller, target = map(agent, args.route)
    scope = target.target_scope
    subscription = scope.split("/")[2]
    role = f"/subscriptions/{subscription}/providers/Microsoft.Authorization/roleDefinitions/{CONSUMER_ROLE}"
    prefix = f"{scope}/providers/Microsoft.Authorization/roleAssignments/"
    with credential() as cred:
        principal = str(args.principal_id) if args.principal_id else principal_id(caller, cred)
        if args.action == "grant":
            result = request("PUT", ARM + prefix + str(uuid4()), cred, ARM, params=API,
                             json={"properties": {"roleDefinitionId": role, "principalId": principal,
                                                   "principalType": "ServicePrincipal"}}).json()
            print(result["id"])
            return
        assignment = args.assignment_id
        if assignment.rsplit("/", 1)[0].lower() + "/" != prefix.lower():
            parser.error("assignment ID is not at the selected target agent scope")
        try:
            UUID(assignment.rsplit("/", 1)[1])
        except ValueError:
            parser.error("assignment ID must end in a UUID")
        props = request("GET", ARM + assignment, cred, ARM, params=API).json()["properties"]
        if (props["principalId"].lower() != principal.lower()
                or props["roleDefinitionId"].split("/")[-1].lower() != CONSUMER_ROLE):
            raise SystemExit("Refusing to delete an assignment for a different principal or role.")
        request("DELETE", ARM + assignment, cred, ARM, params=API)
        print(f"Removed {assignment}")


if __name__ == "__main__":
    main()
