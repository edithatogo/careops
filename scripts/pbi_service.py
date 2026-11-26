"""Power BI requests for one environment. Never log response rows, tokens or connection strings."""

import os
import time
from contextlib import contextmanager
from urllib.parse import urljoin, urlsplit

from pbi_project import guid

BASE = "https://api.powerbi.com/v1.0/myorg/groups"
SCOPE = "https://analysis.windows.net/powerbi/api/.default"


def required(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Set {name} in the selected GitHub Environment")
    return value


@contextmanager
def power_bi():
    import requests
    from azure.identity import ClientSecretCredential

    with ClientSecretCredential(tenant_id=guid(required("AZURE_TENANT_ID")),
                                client_id=guid(required("AZURE_CLIENT_ID")),
                                client_secret=required("AZURE_CLIENT_SECRET")) as credential, requests.Session() as session:
        yield Service(required("FABRIC_WORKSPACE_ID"), credential, session)


class Service:
    def __init__(self, workspace, credential, session):
        self.workspace = guid(workspace)
        self.root = f"{BASE}/{self.workspace}"
        self.credential = credential
        self.session = session

    def request(self, method, path, **kwargs):
        from azure.core.exceptions import AzureError
        from requests.exceptions import RequestException

        try:
            token = self.credential.get_token(SCOPE).token
            return self.session.request(method, self.root + "/" + path, headers={"Authorization": f"Bearer {token}"},
                                        timeout=(10, 60), allow_redirects=False, **kwargs)
        except (AzureError, RequestException) as error:
            raise RuntimeError(f"Power BI {method} failed ({type(error).__name__})") from None

    @staticmethod
    def expect(response, *codes):
        if response.status_code not in codes:
            raise RuntimeError(f"Power BI returned HTTP {response.status_code}")

    def check_targets(self, collection, items):
        response = self.request("GET", collection)
        self.expect(response, 200)
        expected = {item.name.casefold(): item.name for item in items}
        seen = set()
        for existing in response.json()["value"]:
            name = existing["name"]
            key = name.casefold()
            if key in expected:
                if key in seen or expected[key] != name:
                    raise ValueError(f"Ambiguous {collection} name in the target workspace: {name}")
                seen.add(key)

    def item(self, collection, item_id, *, timeout=120, pause=time.sleep, clock=time.monotonic):
        path = f"{collection}/{guid(item_id)}"
        deadline = clock() + timeout
        while clock() < deadline:
            response = self.request("GET", path)
            if response.status_code not in {404, 429, 502, 503, 504}:
                self.expect(response, 200)
                return response.json()
            self.wait_for_read(response, deadline, clock, pause)
        raise RuntimeError(f"Timed out reading the published {collection} item")

    @staticmethod
    def wait_for_read(response, deadline, clock, pause):
        delay = response.headers.get("Retry-After", "10")
        seconds = max(1, int(delay)) if delay.isdigit() else 10
        pause(min(seconds, max(0, deadline - clock())))

    def refresh(self, dataset_id, *, timeout=3600, pause=time.sleep, clock=time.monotonic):
        path = f"datasets/{guid(dataset_id)}/refreshes"
        response = self.request("POST", path, json={"type": "full", "commitMode": "transactional", "retryCount": 0})
        self.expect(response, 202)
        location = response.headers.get("Location")
        request_id = response.headers.get("x-ms-request-id")
        if location:
            collection = self.root + "/" + path + "/"
            url = urlsplit(urljoin(collection, location))
            refresh_id = guid(url.path.rsplit("/", 1)[-1])
            if url.geturl() != collection + refresh_id:
                raise RuntimeError("Refresh Location did not identify this workspace and model")
            if request_id and guid(request_id) != refresh_id:
                raise RuntimeError("Refresh request ID differs from the Location header")
        elif request_id:
            refresh_id = guid(request_id)
        else:
            raise RuntimeError("Refresh accepted without a correlation ID. Inspect refresh history before rerunning.")
        print(f"Polling refresh {refresh_id}", flush=True)
        deadline = clock() + timeout
        while clock() < deadline:
            poll = self.request("GET", f"{path}/{refresh_id}")
            if poll.status_code not in {429, 503}:
                self.expect(poll, 200, 202)
                body = poll.json()
                status = body.get("status")
                if poll.status_code == 200 and status == "Completed":
                    return refresh_id
                if status not in {"Unknown", "NotStarted", "Queued", "InProgress", "Running"}:
                    raise RuntimeError(f"Refresh {refresh_id} ended with status {status!r}")
            self.wait_for_read(poll, deadline, clock, pause)
        raise RuntimeError(f"Timed out waiting for refresh {refresh_id}. Inspect that operation before rerunning.")
