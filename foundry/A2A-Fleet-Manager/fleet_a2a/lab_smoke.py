import argparse

from azure.ai.projects import AIProjectClient
from openai import APIStatusError

from lab_agents import ROUTES
from lab_common import agent, credential


def main():
    parser = argparse.ArgumentParser(description="Run one synthetic outbound A2A smoke test.")
    parser.add_argument("route", choices=ROUTES)
    args = parser.parse_args()
    caller = agent(args.route[0])
    entry, _, marker = ROUTES[args.route]
    try:
        with credential() as cred, AIProjectClient(endpoint=caller.project, credential=cred) as project:
            with project.get_openai_client(agent_name=caller.name) as client:
                result = client.responses.create(input=entry, tool_choice="required")
    except APIStatusError as exc:
        raise SystemExit(
            f"{args.route}: Responses HTTP {exc.status_code}; request ID={exc.request_id}; "
            f"{exc.message}\nInspect the child A2A tool span; the outer status alone "
            "does not prove an authorization denial."
        ) from exc
    print(f"{args.route}: response ID={result.id}\n{result.output_text}")
    print("Output item types:", [item.type for item in result.output])
    if marker not in result.output_text:
        raise SystemExit(f"Expected {marker}; inspect the trace.")
    print("Marker found; confirm the target invocation in traces.")


if __name__ == "__main__":
    main()
