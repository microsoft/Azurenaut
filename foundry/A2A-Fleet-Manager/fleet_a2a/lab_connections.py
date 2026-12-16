import argparse

from lab_common import ARM, FOUNDRY, agent, credential, request
from lab_config import CONNECTIONS


def main():
    parser = argparse.ArgumentParser(description="Manage an outbound A2A project connection.")
    parser.add_argument("action", choices=("create", "show", "delete"))
    parser.add_argument("route", choices=CONNECTIONS)
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    if args.action == "delete" and not args.confirm:
        parser.error("delete requires --confirm; remove agent versions using this connection first")
    caller, target = map(agent, args.route)
    name = CONNECTIONS[args.route]
    if not name or not all(ch.isascii() and (ch.isalnum() or ch in "_-") for ch in name):
        parser.error("Use a simple connection name in lab_config.py")
    url = f"{ARM}{caller.scope}/connections/{name}"
    api = {"api-version": "2025-04-01-preview"}
    expected = {"authType": "AgenticIdentityToken", "category": "RemoteA2A",
                "target": target.a2a, "audience": FOUNDRY}
    with credential() as cred:
        if args.action == "delete":
            request("DELETE", url, cred, ARM, params=api)
            print(f"Delete accepted for {name} in the caller project.")
            return
        if args.action == "create":
            request("PUT", url, cred, ARM, params=api,
                    json={"properties": {**expected, "Credentials": {}, "metadata": {}}})
        result = request("GET", url, cred, ARM, params=api).json()
    props = result["properties"]
    actual = {key: props.get(key) for key in expected}
    if actual != expected:
        raise SystemExit(f"{name}: expected {expected}; found {actual}")
    print(f"{name}: {actual}")


if __name__ == "__main__":
    main()
