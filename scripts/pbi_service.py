"""Power BI requests for one environment. Never log response rows, tokens or connection strings."""

import os
import time
from contextlib import contextmanager
from urllib.parse import urljoin, urlsplit

from pbi_project import guid

BASE = "https://api.powerbi.com/v1.0/myorg/groups"
SCOPE = "https://analysis.windows.net/powerbi/api/.default"
FABRIC = "https://api.fabric.microsoft.com"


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

    def request(self, method, path, *, fabric=False, **kwargs):
        from azure.core.exceptions import AzureError
        from requests.exceptions import RequestException

        try:
            scope = FABRIC + "/.default" if fabric else SCOPE
            root = FABRIC + "/v1" if fabric else self.root
            token = self.credential.get_token(scope).token
            return self.session.request(method, root + "/" + path, headers={"Authorization": f"Bearer {token}"},
                                        timeout=(10, 60), allow_redirects=False, **kwargs)
        except (AzureError, RequestException) as error:
            raise RuntimeError(f"{'Fabric' if fabric else 'Power BI'} {method} failed ({type(error).__name__})") from None

    @staticmethod
    def expect(response, *codes):
        if response.status_code not in codes:
            raise RuntimeError(f"Service returned HTTP {response.status_code}")

    def sharepoint_connection(self, connection_id, site):
        connection_id = guid(connection_id)
        response = self.request("GET", "connections/" + connection_id, fabric=True)
        self.expect(response, 200)
        record = response.json()
        details = record.get("connectionDetails", {})
        if (record.get("id") != connection_id or record.get("connectivityType") != "ShareableCloud"
                or details.get("type") != "SharePoint"
                or str(details.get("path") or "").rstrip("/").casefold() != site.rstrip("/").casefold()):
            raise ValueError("The configured connection must be a shareable SharePoint connection for WORKFORCE_SOURCE_SITE")
        return {"id": connection_id, "connectivityType": "ShareableCloud",
                "connectionDetails": {"type": "SharePoint", "path": details["path"]}}

    def bind_connection(self, dataset, binding, *, timeout=120, clock=time.monotonic, pause=time.sleep):
        workspace = f"workspaces/{self.workspace}"
        dataset = guid(dataset)
        list_path = f"{workspace}/items/{dataset}/connections"
        deadline = clock() + timeout
        expected_site = binding["connectionDetails"]["path"].rstrip("/").casefold()

        def attached():
            token = None
            seen = set()
            matching = []
            while clock() < deadline:
                params = {"continuationToken": token} if token else {}
                page = self.request("GET", list_path, fabric=True, params=params)
                if page.status_code in {404, 429, 502, 503, 504}:
                    self.wait_for_read(page, deadline, clock, pause)
                    continue
                self.expect(page, 200)
                data = page.json()
                for item in data["value"]:
                    source = item.get("connectionDetails", {})
                    if (source.get("type") == "SharePoint"
                            and str(source.get("path") or "").rstrip("/").casefold() == expected_site):
                        matching.append(item)
                token = data.get("continuationToken")
                if not token:
                    return bool(matching) and all(item.get("id") == binding["id"]
                                                  and item.get("connectivityType") == "ShareableCloud" for item in matching)
                if token in seen:
                    raise RuntimeError("Fabric returned a repeated item connection continuation token")
                seen.add(token)
            raise RuntimeError("Timed out reading the semantic model's connections")

        if attached():
            return
        result = self.request("POST", f"{workspace}/semanticModels/{dataset}/bindConnection",
                              fabric=True, json={"connectionBinding": binding})
        self.expect(result, 200)
        while clock() < deadline:
            if attached():
                return
            pause(min(5, max(0, deadline - clock())))
        raise RuntimeError("Timed out verifying the semantic model's SharePoint connection")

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

    def fabric_targets(self, items):
        collection = f"workspaces/{self.workspace}/items"
        expected = {(item.kind, item.name.casefold()): item for item in items}
        targets = {}
        tokens = set()
        token = None
        while True:
            params = {"continuationToken": token} if token else {}
            response = self.request("GET", collection, fabric=True, params=params)
            self.expect(response, 200)
            body = response.json()
            for entry in body["value"]:
                item = expected.get((entry["type"], entry["displayName"].casefold()))
                if item is None:
                    continue
                if item.path in targets or entry["displayName"] != item.name:
                    raise ValueError(f"Ambiguous Fabric {item.kind} name in the target workspace: {item.name}")
                targets[item.path] = self.fabric_item_id(entry, item)
            token = body.get("continuationToken")
            if not token:
                return targets
            if token in tokens or len(tokens) >= 100:
                raise RuntimeError("Fabric item inventory pagination did not terminate")
            tokens.add(token)

    def fabric_item_id(self, body, item):
        if (body["type"] != item.kind or body["displayName"] != item.name
                or guid(body["workspaceId"]) != self.workspace):
            raise RuntimeError(f"Fabric returned a different identity for {item.name}")
        if body.get("logicalId") and guid(body["logicalId"]) != item.logical_id:
            raise RuntimeError(f"Fabric logical ID mismatch for {item.name}")
        return guid(body["id"])

    def publish_fabric_item(self, item, definition, existing_id=None):
        collection = f"workspaces/{self.workspace}/items"
        if existing_id is None:
            path = collection
            payload = {"displayName": item.name, "type": item.kind, "definition": definition}
            complete = 201
        else:
            existing_id = guid(existing_id)
            path = f"{collection}/{existing_id}/updateDefinition"
            payload = {"definition": definition}
            complete = 200
        print(f"Publishing {item.kind} {item.name}", flush=True)
        response = self.request("POST", path, fabric=True, json=payload)
        self.expect(response, complete, 202)
        if response.status_code == 202:
            response = self.wait_for_fabric_operation(response, result=existing_id is None)
        if existing_id is not None:
            return existing_id
        return self.fabric_item_id(response.json(), item)

    def wait_for_fabric_operation(self, response, *, result, timeout=900, pause=time.sleep, clock=time.monotonic):
        location = response.headers.get("Location")
        operation_id = response.headers.get("x-ms-operation-id")
        if not operation_id and not location:
            raise RuntimeError("Fabric accepted an item write without a correlation ID. Inspect the workspace before rerunning.")
        operation_id = guid(operation_id or urlsplit(location).path.rsplit("/", 1)[-1])
        operation = f"operations/{operation_id}"
        if location and urljoin(FABRIC, location) != f"{FABRIC}/v1/{operation}":
            raise RuntimeError("Fabric operation Location did not match the accepted operation ID")
        print(f"Polling Fabric operation {operation_id}", flush=True)
        deadline = clock() + timeout
        path = operation
        while clock() < deadline:
            self.wait_for_read(response, deadline, clock, pause)
            if clock() >= deadline:
                break
            response = self.request("GET", path, fabric=True)
            if response.status_code in {429, 502, 503, 504}:
                continue
            self.expect(response, 200)
            if path != operation:
                return response
            state = response.json()["status"]
            if state == "Succeeded":
                if result:
                    path = operation + "/result"
                else:
                    return None
            elif state not in {"NotStarted", "Running"}:
                raise RuntimeError(f"Fabric operation {operation_id} did not succeed")
        raise RuntimeError(f"Timed out waiting for Fabric operation {operation_id}. Inspect it before rerunning.")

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
