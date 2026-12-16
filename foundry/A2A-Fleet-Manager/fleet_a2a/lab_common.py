import re
from dataclasses import dataclass
from urllib.parse import urlsplit
from uuid import UUID

import httpx
from azure.identity import InteractiveBrowserCredential

from lab_config import PROJECTS, TENANT_ID

FOUNDRY = "https://ai.azure.com"
ARM = "https://management.azure.com"


@dataclass(frozen=True)
class Agent:
    project: str
    scope: str
    name: str
    model: str

    @property
    def api(self):
        return f"{self.project}/agents/{self.name}"

    @property
    def a2a(self):
        return f"{self.api}/endpoint/protocols/a2a"

    @property
    def target_scope(self):
        return f"{self.scope}/agents/{self.name}"


def agent(side):
    endpoint, scope, name, model = PROJECTS[side]
    endpoint, scope = endpoint.rstrip("/"), scope.rstrip("/")
    if any("<" in value or ">" in value for value in (endpoint, scope, name, model)):
        raise SystemExit(f"Fill in Project {side} in lab_config.py.")
    url = urlsplit(endpoint)
    if (
        url.scheme != "https"
        or not url.netloc.endswith(".services.ai.azure.com")
        or not re.fullmatch(r"/api/projects/[^/]+", url.path)
        or url.query or url.fragment
    ):
        raise SystemExit(f"Project {side} needs its full Foundry project HTTPS endpoint.")
    if not re.fullmatch(
        r"/subscriptions/[^/]+/resourceGroups/[^/]+/providers/"
        r"Microsoft\.CognitiveServices/accounts/([^/]+)/projects/([^/]+)",
        scope, flags=re.IGNORECASE,
    ):
        raise SystemExit(f"Project {side} needs its ARM project Resource ID.")
    account, project = scope.split("/")[-3::2]
    if (account.lower(), project.lower()) != (
        url.hostname.split(".")[0], url.path.split("/")[-1].lower()
    ):
        raise SystemExit(f"Project {side} endpoint and Resource ID name different projects.")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise SystemExit(f"Project {side} needs a simple lab agent name.")
    return Agent(endpoint, scope, name, model)


def credential():
    try:
        UUID(TENANT_ID)
    except ValueError as exc:
        raise SystemExit("Set TENANT_ID to your lab tenant UUID in lab_config.py.") from exc
    return InteractiveBrowserCredential(tenant_id=TENANT_ID)


def request(method, url, cred, audience, **kwargs):
    headers = kwargs.pop("headers", {})
    if cred is not None:
        headers["Authorization"] = f"Bearer {cred.get_token(audience + '/.default').token}"
    with httpx.Client(timeout=60) as client:
        response = client.request(method, url, headers=headers, **kwargs)
    if not response.is_success:
        raise SystemExit(f"{method} {url}: HTTP {response.status_code}\n{response.text}")
    return response


def principal_id(item, cred):
    details = request("GET", item.api, cred, FOUNDRY, params={"api-version": "v1"}).json()
    identity = details.get("instance_identity") or {}
    try:
        return str(UUID(identity.get("principal_id", "")))
    except (ValueError, AttributeError) as exc:
        raise SystemExit(f"{item.name} has no valid instance_identity.principal_id.") from exc
