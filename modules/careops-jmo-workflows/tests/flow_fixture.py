"""Offline adapter for the action and expression subset in the two packaged workflows."""

import base64
import json
import re
import sqlite3
import threading
from contextlib import closing, contextmanager
from pathlib import Path
from urllib.parse import urlsplit
from uuid import NAMESPACE_URL, UUID, uuid5
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring

from intake.contracts import KEY_FIELD, LIST_FIELDS, list_columns
from intake.recruitment import TITLES
from intake.solution import CAMPAIGN_ID, CASEWORK_ID, LOCAL_INTAKE_ID
from intake.target import RESOURCES, settings_for
from tests import workflow_rehearsal
from tests.workflow_rehearsal import ConnectorError, LostReply, Run, Terminated, compact

expression = workflow_rehearsal.expression


def fixtures():
    doc = json.loads(Path(__file__).with_name("fictional.json").read_bytes())
    return {k: {**doc["common"], **p, "batch": doc["batch"]} for k, p in doc["profiles"].items()}


def packaged_flows(archive):
    """Read inactive definitions through their manifest entries in local and native packages."""
    numbers = {UUID(LOCAL_INTAKE_ID): 8, CAMPAIGN_ID: 10, CASEWORK_ID: 11}
    titles = {title: number for number, title in TITLES.items()}
    root = SafeET.fromstring(archive.read("customizations.xml"))
    flows = {}
    for node in root.findall(".//Workflows/Workflow"):
        member = (node.findtext("JsonFileName") or "").lstrip("/")
        number = numbers.get(UUID(node.attrib["WorkflowId"]), titles.get(node.attrib["Name"]))
        if number is None:
            local = re.fullmatch(r"Workflows/JMOFlow(\d+)-[\w-]+\.json", member)
            if not local:
                continue
            number = int(local[1])
        assert number not in flows, member
        assert (node.findtext("StateCode"), node.findtext("StatusCode")) == ("0", "1")
        flows[number] = json.loads(archive.read(member))["properties"]["definition"]
    return flows


class LocalTarget:
    """Use a new SQLite connection per connector call, including competing creates."""

    def __init__(self, path, profile):
        self.path = path
        self.answers = {}
        self.barrier = self.lose_ack = self.hide_reads = self.reject_once = None
        self.lock = threading.Lock()
        self.files = {}
        self.delayed_reads = {}
        self.denied_metadata = None
        self.lose_merge_reply = self.merge_barrier = self.ledger_barrier = None
        with self.db() as db:
            db.execute(
                "CREATE TABLE items(id INTEGER PRIMARY KEY, list TEXT NOT NULL, key TEXT NOT NULL COLLATE NOCASE, data TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1, UNIQUE(list,key))"
            )
            db.execute("CREATE TABLE folders(library TEXT, name TEXT, uid TEXT, PRIMARY KEY(library,name))")
            for prop in ("ReferencePrefix", "SourceFormId"):
                db.execute(
                    f"CREATE UNIQUE INDEX binding_{prop} ON items(json_extract(data,'$.{prop}')) WHERE list='SourceBindings'"
                )
            db.execute(
                "CREATE UNIQUE INDEX canonical_key ON items(list,json_extract(data,'$.CanonicalKey') COLLATE NOCASE) WHERE list IN ('ConfirmedMatches','CampaignRecords')"
            )
        self.configure(profile)

    @contextmanager
    def db(self):
        with closing(sqlite3.connect(self.path, timeout=10)) as connection, connection:
            yield connection

    def configure(self, profile, register=True):
        self.profile = profile
        self.publisher = profile["publisher"]
        self.tables = {str(uuid5(NAMESPACE_URL, profile["site"] + "/" + name)): name for name in RESOURCES}
        self.columns = {s: dict(KEY_FIELD) for s in [*LIST_FIELDS, "SourceBindings"]}
        self.field_types = {
            t: {
                f["name"]: {
                    "InternalName": f["name"],
                    "TypeAsString": f["type"],
                    **{k: f["uniqueKey"] for k in ("Indexed", "EnforceUniqueValues", "Required")},
                }
                for f in list_columns(t)
            }
            for t in self.columns
        }
        target = {
            "profile": {k: v for k, v in profile.items() if k not in ("batch", "site")},
            "site": profile["site"],
            "resources": {s: g for g, s in self.tables.items()},
        }
        template = {
            "EnvironmentVariables": [
                {"SchemaName": "jmow_" + k} for k in ["IntakeProfile", "Site", "FormId", *RESOURCES]
            ],
            "ConnectionReferences": [],
        }
        settings, row = settings_for(target, template)
        self.params = {
            v["SchemaName"].removeprefix("jmow_") + " (" + v["SchemaName"] + ")": v["Value"]
            for v in settings["EnvironmentVariables"]
        }
        if register:
            with self.db() as db:
                db.execute(
                    "INSERT INTO items(list,key,data) VALUES(?,?,?) ON CONFLICT(list,key) DO NOTHING",
                    ("SourceBindings", row["IntakeKey"], compact(row)),
                )

    def set_response(self, rid, values):
        self.answers[(self.profile["formId"], rid)] = {
            self.profile["questions"][k]: v for k, v in values.items()
        }

    def publish(self, batch):
        item = len(self.files) + 1
        props = {
            "ID": item,
            "{Identifier}": str(item),
            "{VersionNumber}": "1.0",
            "Author": {"Email": self.publisher},
            "Editor": {"Email": self.publisher},
        }
        self.files[str(item)] = (props, base64.b64encode(compact(batch).encode()).decode())
        return props

    @staticmethod
    def connector_ids(value):
        result = set()
        if isinstance(value, dict):
            if "apiId" in value:
                result.add(value["apiId"].split("/")[-1])
            for v in value.values():
                result.update(LocalTarget.connector_ids(v))
        if isinstance(value, list):
            for item in value:
                result.update(LocalTarget.connector_ids(item))
        return result

    def run(self, flow, event, *, item_list="CaseRequests", runner=Run):
        envelope = {"value": [event]}
        run = runner(self, envelope, dict(self.params))
        try:
            (trigger,) = flow["triggers"].values()
            inputs = trigger["inputs"]
            bound = run.resolve(inputs["parameters"])
            op = inputs["host"]["operationId"]
            if op == "CreateFormWebhook":
                if bound["form_id"] != self.profile["formId"]:
                    raise ConnectorError("Fictional form subscription did not match")
            elif op in ("GetOnNewFileItems", "GetOnNewItems"):
                expected_table = "CampaignLibrary" if op == "GetOnNewFileItems" else item_list
                if (
                    bound["dataset"] != self.profile["site"]
                    or self.tables.get(bound["table"]) != expected_table
                ):
                    raise ConnectorError("Fictional library subscription did not match")
            else:
                raise AssertionError("Unsupported trigger: " + op)
            [run.trigger] = run.resolve(trigger["splitOn"])
            if any(not run.resolve(condition["expression"]) for condition in trigger.get("conditions", [])):
                return {"status": "Skipped", "results": [], "issues": [], "errors": []}
            run.block(flow["actions"])
            status = "Succeeded"
        except (Terminated, ConnectorError) as exc:
            status = "Failed"
            run.errors.append(["final", str(exc)])
        return {
            "status": status,
            "results": run.variables.get("Results", []),
            "issues": run.variables.get("Issues", []),
            "errors": run.errors,
        }

    def rows(self, table):
        with self.db() as db:
            return [
                json.loads(r[1]) | {"ID": r[0]}
                for r in db.execute("SELECT id,data FROM items WHERE list=? ORDER BY id", (table,))
            ]

    def staff_edit(self, table, key, note):
        with self.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.StaffNote',?),version=version+1 WHERE list=? AND key=?",
                (note, table, key),
            )

    def list_item_request(self, table, item_id, p):
        headers = p["parameters/headers"]
        assert headers["Accept"] == "application/json;odata=verbose"
        if p["parameters/method"] == "GET":
            with self.db() as db:
                observed = db.execute(
                    "SELECT data,version FROM items WHERE id=? AND list=?", (item_id, table)
                ).fetchone()
            if observed is None:
                raise ConnectorError("Item missing")
            data, version = observed
            return {
                "d": {
                    **json.loads(data),
                    "ID": item_id,
                    "__metadata": {"etag": f'"{version}"', "type": f"SP.Data.{table}ListItem"},
                }
            }
        assert p["parameters/method"] == "POST" and headers["X-HTTP-Method"] == "MERGE"
        match = re.fullmatch(r'"([0-9]+)"', headers["IF-MATCH"])
        assert match, "Expected an exact ETag"
        payload = json.loads(p["parameters/body"])
        assert payload.pop("__metadata") == {"type": f"SP.Data.{table}ListItem"}
        assert set(payload) <= set(LIST_FIELDS[table]) | {"SourceSnapshot"}
        if self.merge_barrier and table == "CampaignRecords":
            self.merge_barrier.wait(timeout=8)
        with self.db() as db:
            updated = db.execute(
                "UPDATE items SET data=json_patch(data,?),version=version+1 WHERE id=? AND list=? AND version=?",
                (compact(payload), item_id, table, int(match[1])),
            ).rowcount
        if updated != 1:
            raise ConnectorError("412 ETag mismatch")
        with self.lock:
            if self.lose_merge_reply == table:
                self.lose_merge_reply = None
                raise LostReply("Committed, acknowledgement lost")
        return {}

    def connector(self, op, p):
        if op == "GetFormResponseById":
            try:
                return self.answers[p["form_id"], p["response_id"]]
            except KeyError:
                raise ConnectorError("Unknown response")
        if p["dataset"] != self.profile["site"]:
            raise ConnectorError("Wrong site")
        if op == "HttpRequest":
            uri = p["parameters/uri"]
            match = re.fullmatch(r"_api/web/lists\(guid'([a-fA-F0-9-]{36})'\)(.*)", uri)
            assert match, uri
            gid, suffix = match.groups()
            if gid not in self.tables:
                raise ConnectorError("Wrong list")
            table = self.tables[gid]
            if row := re.fullmatch(r"/items\(([1-9][0-9]*)\)", suffix):
                return self.list_item_request(table, int(row[1]), p)
            assert p["parameters/method"] == "GET"
            if self.denied_metadata == table:
                raise ConnectorError("Schema read unavailable")
            if suffix.startswith("/RootFolder"):
                assert table == "RecruitmentDocuments"
                root = urlsplit(self.profile["site"]).path.rstrip("/") + "/FictionalCases"
                if suffix == "/RootFolder?$select=ServerRelativeUrl":
                    return {"ServerRelativeUrl": root}
                folder = re.fullmatch(
                    r"/RootFolder/Folders\('([A-Za-z0-9-]+)'\)\?\$select=Name,ServerRelativeUrl,UniqueId",
                    suffix,
                )
                assert folder, suffix
                with self.db() as db:
                    row = db.execute(
                        "SELECT uid FROM folders WHERE library=? AND name=?", (gid, folder[1])
                    ).fetchone()
                if not row:
                    raise ConnectorError("Missing case folder")
                return {"Name": folder[1], "ServerRelativeUrl": root + "/" + folder[1], "UniqueId": row[0]}
            if suffix.startswith(
                "/fields?$select=InternalName,TypeAsString,Indexed,Required,EnforceUniqueValues&$filter="
            ):
                fields = self.field_types[table] | {"IntakeKey": self.columns[table]}
                names = re.findall(r"InternalName eq '([A-Za-z]+)'", suffix)
                return {"value": [fields[name] for name in names if name in fields]}
            assert suffix == "?$select=Id,EnableVersioning", uri
            return {"Id": gid, "EnableVersioning": True}
        if op == "GetFileContent":
            return {"$content": self.files[p["id"]][1]}
        table = self.tables.get(p["table"])
        if table is None:
            raise ConnectorError("Unbound table")
        if op == "CreateNewFolder":
            assert table == "RecruitmentDocuments"
            name = p["parameters/path"]
            with self.db() as db:
                try:
                    db.execute(
                        "INSERT INTO folders VALUES(?,?,?)",
                        (p["table"], name, str(uuid5(NAMESPACE_URL, p["table"] + name))),
                    )
                except sqlite3.IntegrityError as exc:
                    raise ConnectorError("Folder exists") from exc
            return {"Name": name}
        if op == "GetFileItem":
            assert table == "CampaignLibrary"
            return self.files[str(p["id"])][0]
        if op == "GetItem":
            with self.db() as db:
                row = db.execute(
                    "SELECT data,version FROM items WHERE list=? AND id=?", (table, p["id"])
                ).fetchone()
            if row is None:
                raise ConnectorError("Item unavailable")
            fields = json.loads(row[0]) | {"ID": p["id"]}
            if table == "Reviews":
                fields["{VersionNumber}"] = f"{row[1]}.0"
            return fields
        if op == "GetItems":
            if self.hide_reads == table:
                raise ConnectorError("Read unavailable")
            if self.delayed_reads.get(table, 0) > 0:
                self.delayed_reads[table] -= 1
                return {"value": []}
            match = re.fullmatch(r"(IntakeKey|CaseReference) eq '([A-Za-z0-9@._+/-]+)'", p["$filter"])
            assert match and p["$top"] == 2, p
            with self.db() as db:
                return {
                    "value": [
                        json.loads(data) | {"ID": i}
                        for i, data in db.execute(
                            "SELECT id,data FROM items WHERE list=? AND "
                            + (
                                "key=?"
                                if match[1] == "IntakeKey"
                                else "json_extract(data,'$.CaseReference')=?"
                            )
                            + " LIMIT 2",
                            (table, match[2]),
                        )
                    ]
                }
        if op == "PostItem":
            fields = p["item"] if "item" in p else {k[5:]: v for k, v in p.items() if k.startswith("item/")}
            assert set(fields) <= self.writable_columns(table) | {"Title", "IntakeKey", "SourceSnapshot"}, (
                table,
                fields.keys(),
            )
            if table == "CaseEvents" and self.ledger_barrier:
                self.ledger_barrier.wait(timeout=8)
            if table == "Applications" and self.barrier:
                self.barrier.wait(timeout=8)
            with self.lock:
                if self.reject_once == table:
                    self.reject_once = None
                    raise ConnectorError("Fictional temporary write failure")
            try:
                with self.db() as db:
                    row = db.execute(
                        "INSERT INTO items(list,key,data) VALUES(?,?,?)",
                        (table, fields["IntakeKey"], compact(fields)),
                    )
                    item_id = row.lastrowid
            except sqlite3.IntegrityError as exc:
                raise ConnectorError("Unique constraint") from exc
            with self.lock:
                if self.lose_ack == table:
                    self.lose_ack = None
                    raise LostReply("Committed, acknowledgement lost")
            return fields | {"ID": item_id}
        raise AssertionError("Unmocked connector operation: " + op)

    def writable_columns(self, table):
        return set(LIST_FIELDS[table])
