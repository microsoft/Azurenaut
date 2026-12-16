import argparse

from lab_common import FOUNDRY, agent, credential, principal_id, request

CARDS = {
    "A": ("unit-status", "Fleet Operations: recorded synthetic unit status."),
    "B": ("service-cost", "Service & Cost: explain a synthetic service order."),
    "C": ("inspection-equipment-evidence", "Inspection & Equipment Evidence: summarize a synthetic report."),
}


def card_request(item, cred):
    return request("GET", f"{item.a2a}/agentCard/v1.0", cred, FOUNDRY,
                   headers={"A2A-Version": "1.0"}).json()


def main():
    parser = argparse.ArgumentParser(description="Enable inbound A2A or read its discovery card.")
    parser.add_argument("action", choices=("enable", "verify", "card", "anonymous-card"))
    parser.add_argument("side", nargs="+", choices=CARDS)
    args = parser.parse_args()
    items = [(side, agent(side)) for side in args.side]
    if args.action == "anonymous-card":
        for _, item in items:
            card_request(item, None)
            raise SystemExit(f"Unexpected anonymous success for {item.name}.")
    with credential() as cred:
        seen = set()
        for side, item in items:
            skill, description = CARDS[side]
            if args.action == "enable":
                request("PATCH", item.api, cred, FOUNDRY, params={"api-version": "v1"},
                        json={"agent_card": {"version": "1.0", "description": description,
                                              "skills": [{"id": skill, "name": skill,
                                                          "description": description}]},
                              "agent_endpoint": {"protocol_configuration": {"responses": {}, "a2a": {}}}})
                print(f"{item.name}: enabled inbound A2A")
                continue
            card = card_request(item, cred)
            if args.action == "card":
                print(card)
                continue
            versions = {card.get("protocolVersion")} | {
                interface.get("protocolVersion") for interface in card.get("supportedInterfaces", [])
            }
            if "1.0" not in versions or skill not in {entry["id"] for entry in card.get("skills", [])}:
                raise SystemExit(f"{item.name}: expected a v1.0 card with skill {skill}; got {card}")
            principal = principal_id(item, cred)
            if principal in seen:
                raise SystemExit(f"{item.name} shares a principal with another checked agent.")
            seen.add(principal)
            print(f"{item.name}: v1.0 card, skill={skill}, principal_id={principal}")


if __name__ == "__main__":
    main()
