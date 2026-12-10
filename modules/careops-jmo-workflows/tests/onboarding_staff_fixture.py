"""Rehearse staff requests and an existing casework flow on one fictional SharePoint store."""

import json
from copy import deepcopy
from datetime import datetime
from zipfile import ZipFile

from clinician_onboarding.build import load_package
from clinician_onboarding.contracts import CHECKS, PARAMETER, RECEIPT_COLUMNS
from clinician_onboarding.flow import definition as screening_definition
from clinician_onboarding.handoff import (
    ACTION_INDEX,
    OWNERS,
    HandoffError,
    case_scope,
    closure_request,
    evidence_advance,
    evidence_items,
    present_file,
    screening_request,
    workforce_view,
)
from intake.casework import casework
from intake.solution import CASEWORK_ID
from tests.flow_fixture import LocalTarget, fixtures
from tests.test_clinician_onboarding import CASE, ScreeningRun, fictional_pdf
from tests.workflow_rehearsal import ConnectorError, Terminated, compact
from workflow_support import digest

NOW = "2026-11-27T00:00:00Z"
PERSONAS = {
    "workforce": ("Workforce officer", "workforce@example.invalid"),
    "ahpra": ("Registration reviewer", "registration@example.invalid"),
    "google": ("Screening reviewer", "screening@example.invalid"),
    "custodian": ("Evidence edition custodian", "evidence-owner@example.invalid"),
    "unassigned": ("Staff member without a case grant", "unassigned@example.invalid"),
}
EXTRA = {"receipts": "ScreeningReceipts", "library": "ScreeningEvidence"}
CODE_TO_LIST = {
    "requests": "CaseRequests",
    "cases": "Applications",
    "grants": "CaseGrants",
    "reviews": "Reviews",
    **EXTRA,
}


def closure_definition(archive):
    with ZipFile(archive) as bundle:
        (member,) = [
            name
            for name in bundle.namelist()
            if name.startswith("Workflows/") and name.lower().endswith(f"-{CASEWORK_ID}.json")
        ]
        return json.loads(bundle.read(member))["properties"]["definition"]


class StaffTarget(LocalTarget):
    """Add the screening resources to the retained casework rehearsal connector."""

    def __init__(self, path):
        from uuid import NAMESPACE_URL, uuid5

        super().__init__(path, fixtures()["A"])
        for name in EXTRA.values():
            self.tables[str(uuid5(NAMESPACE_URL, self.profile["site"] + "/" + name))] = name
        by_name = {name: ident for ident, name in self.tables.items()}
        self.bindings = {
            "site": self.profile["site"],
            "uniqueKeysVerified": True,
            **{key: by_name[name] for key, name in CODE_TO_LIST.items()},
        }
        self.params[PARAMETER] = compact(self.bindings)
        self.pdfs = {}
        self.pdf_bytes = {}
        self.http_allowed = True
        self.http_writes = []
        self.before_http_write = None

    def insert(self, list_name, key, row, item_id=None):
        with self.db() as db:
            return db.execute(
                "INSERT INTO items(id,list,key,data) VALUES(?,?,?,?)",
                (item_id, list_name, key, compact(row)),
            ).lastrowid

    def versioned_rows(self, table):
        with self.db() as db:
            return [
                {**json.loads(data), "ID": number, "{VersionNumber}": f"{version}.0"}
                for number, data, version in db.execute(
                    "SELECT id,data,version FROM items WHERE list=? ORDER BY id", (table,)
                )
            ]

    def connector(self, op, params):
        if params.get("dataset") != self.profile["site"]:
            raise ConnectorError("Wrong fictional site")
        if op == "HttpRequest" and not self.http_allowed:
            raise ConnectorError("Fictional policy refused the SharePoint HTTP action")
        if op == "HttpRequest" and params["parameters/method"] == "POST":
            self.http_writes.append(params["parameters/headers"]["IF-MATCH"])
            if self.before_http_write is not None:
                self.before_http_write()
        table = self.tables.get(params.get("table"))
        if op == "PostItem" and table == "ScreeningReceipts":
            fields = params["item"]
            assert fields.keys() <= {"Title", *RECEIPT_COLUMNS}
            return {**fields, "ID": self.insert(table, fields["IntakeKey"], fields)}
        if op == "GetFileItem" and table == "ScreeningEvidence":
            if params["id"] not in self.pdfs:
                raise ConnectorError("Fictional screening PDF unavailable")
            return deepcopy(self.pdfs[params["id"]])
        if op == "GetFileMetadata":
            key = next((row for row in self.pdfs.values() if row["{Identifier}"] == params["id"]), None)
            if not key:
                raise ConnectorError("Fictional screening PDF unavailable")
            return {"Size": len(self.pdf_bytes[(key["ID"], key["{VersionNumber}"])])}
        return super().connector(op, params)

    def run_screening(self, workflow, request):
        (trigger,) = workflow["triggers"].values()
        run = ScreeningRun(self, {"value": [request]}, dict(self.params))
        assert run.resolve(trigger["inputs"]["parameters"]) == {
            "dataset": self.bindings["site"],
            "table": self.bindings["requests"],
        }
        [run.trigger] = run.resolve(trigger["splitOn"])
        assert all(run.resolve(condition["expression"]) for condition in trigger["conditions"])
        try:
            run.block(workflow["actions"])
        except ConnectorError, Terminated:
            return False
        return True


class StaffRehearsal:
    def __init__(self, folder, onboarding_zip=None, casework_zip=None, *, operator_email=None):
        self.personas = (
            PERSONAS
            if operator_email is None
            else {
                duty: (label, operator_email)
                for duty, (label, _) in PERSONAS.items()
                if duty != "unassigned"
            }
        )
        self.workflow = (
            load_package(onboarding_zip)
            if onboarding_zip is not None
            else {kind: screening_definition(kind) for kind in CHECKS}
        )
        if casework_zip is None:
            trigger, actions, _ = casework()
            self.closure_flow = {"triggers": {"When_received": trigger}, "actions": actions}
        else:
            self.closure_flow = closure_definition(casework_zip)
        self.package_hashes = {
            "onboarding": digest(onboarding_zip.read_bytes()) if onboarding_zip else None,
            "casework": digest(casework_zip.read_bytes()) if casework_zip else None,
            "closureDefinition": digest(compact(self.closure_flow).encode()),
        }
        self.target = StaffTarget(folder / "staff.sqlite")
        case = CASE | {"Service": self.target.profile["service"]}
        self.target.insert("Applications", "demo-clinician", case, case["ID"])
        for persona in ("workforce", *CHECKS):
            _, actor = self.personas[persona]
            role = self.role(persona)
            key = f"grant/{case['ID']}/{role}/{actor}"
            grant = {
                "actor": actor,
                "role": role,
                "applicationId": case["ID"],
                "authority": "fictional-" + role,
                "service": case["Service"],
                "validFrom": "2026-11-01T00:00:00Z",
                "validUntil": "2027-01-01T00:00:00Z",
            }
            self.target.insert("CaseGrants", key, {"IntakeKey": key, "SourceSnapshot": compact(grant)})
        self.advance_log = []
        for kind in CHECKS:
            self.add_capture(kind)

    @staticmethod
    def role(persona):
        return CHECKS[persona]["role"] if persona in CHECKS else persona

    def case(self):
        (row,) = self.target.versioned_rows("Applications")
        return row

    def authorised(self, persona):
        if persona == "custodian":
            return True  # This separate fictional assignment only exercises evidence edition custody.
        if persona not in self.personas or persona == "unassigned":
            return False
        case, actor, role = self.case(), self.personas[persona][1], self.role(persona)
        key = f"grant/{case['ID']}/{role}/{actor}"
        grants = [row for row in self.target.rows("CaseGrants") if row["IntakeKey"] == key]
        if len(grants) != 1:
            return False
        grant = json.loads(grants[0]["SourceSnapshot"])
        return (
            grant["actor"] == actor
            and grant["role"] == role
            and grant["applicationId"] == case["ID"]
            and grant["service"] == case["Service"]
            and datetime.fromisoformat(grant["validFrom"])
            <= datetime.fromisoformat(NOW)
            < datetime.fromisoformat(grant["validUntil"])
        )

    def view(self):
        return workforce_view(
            self.case(),
            self.target.rows("ScreeningReceipts"),
            self.target.versioned_rows("Reviews"),
            self.target.pdfs.values(),
        )

    def visible_state(self, persona):
        if not self.authorised(persona):
            raise PermissionError("This fictional identity has no current case assignment.")
        view = self.view()
        result = {
            "case": view["case"],
            "checks": view["checks"],
            "owners": OWNERS,
            "persona": persona,
            "access": {key: label for key, (label, _) in self.personas.items()},
        }
        if persona in CHECKS:
            result["checks"] = {kind: check for kind, check in view["checks"].items() if kind == persona}
        else:
            result["status"] = view["status"]
            result["exceptions"] = view["exceptions"] if persona == "workforce" else []
        for kind in result["checks"]:
            result["checks"][kind]["files"] = [
                present_file(row) for row in evidence_items(self.case(), kind, self.target.pdfs.values())
            ]
        if persona == "workforce":
            result["closurePolicy"] = "Allow" if self.target.http_allowed else "Block"
        return result

    def pdf(self, persona, item_id, version):
        if not self.authorised(persona):
            raise PermissionError("This fictional identity has no current case assignment.")
        file = self.target.pdfs.get(item_id)
        if file is None or file["ApplicationId"] != self.case()["ID"]:
            raise HandoffError("The fictional PDF is unavailable.")
        if persona in CHECKS and persona != file["CheckType"]:
            raise PermissionError("This reviewer is assigned to the other check.")
        data = self.target.pdf_bytes.get((item_id, version))
        if data is None:
            raise HandoffError("The selected PDF version is unavailable.")
        return data

    def add_capture(self, kind):
        case, count = self.case(), 1 if kind == "ahpra" else 5
        edition = case_scope(case, kind)["evidenceEdition"]
        capture = f"DEMO-{kind}-{edition}"
        for page in range(1, count + 1):
            item = 1 + len(self.target.pdfs)
            self.target.pdfs[item] = {
                "ID": item,
                "{Identifier}": f"fictional-pdf-{item}",
                "{VersionNumber}": "1.0",
                "{FilenameWithExtension}": f"{capture}-{page:02}.pdf",
                "{IsFolder}": False,
                "ApplicationId": case["ID"],
                "RoleRef": case["OnboardingRoleRef"],
                "ClaimsEdition": case["OnboardingClaimsEdition"],
                "EvidenceEdition": edition,
                "CheckType": kind,
                "CaptureRef": capture,
                "ResultPage": page,
            }
            self.target.pdf_bytes[item, "1.0"] = fictional_pdf(
                f"Fictional {kind} evidence, page {page}, edition {edition}."
            )

    def save_request(self, persona, fields):
        actor = self.personas[persona][1]
        row = {
            **fields,
            "{VersionNumber}": "1.0",
            "Author": {"Email": actor},
            "Editor": {"Email": actor},
        }
        number = self.target.insert(
            "CaseRequests", f"staff-{len(self.target.rows('CaseRequests')) + 1}", row
        )
        return {**row, "ID": number}

    def submit(self, persona, action, expected, review=None):
        if action not in ACTION_INDEX:
            raise HandoffError("Select one of the four screening actions.")
        kind, event = ACTION_INDEX[action]
        if persona != ("workforce" if event == "start" else kind) or not self.authorised(persona):
            raise PermissionError("The current case grant does not allow this action.")
        fields = screening_request(self.case(), action, expected, review)
        request = self.save_request(persona, fields)
        completed = self.target.run_screening(self.workflow[kind], request)
        held = any(
            row["IntakeKey"].endswith(f"/exception/{request['ID']}") for row in self.target.rows("Reviews")
        )
        return {
            "requestId": request["ID"],
            "status": "Follow-up required" if held or not completed else "Recorded",
        }

    def close(self, persona, item_id, version, reason):
        if persona != "workforce" or not self.authorised(persona):
            raise PermissionError("Closing an exception requires the current workforce grant.")
        row = next((item for item in self.target.versioned_rows("Reviews") if item["ID"] == item_id), {})
        fields = closure_request(self.case(), row, version, reason)
        request = self.save_request(persona, fields)
        result = self.target.run(self.closure_flow, request)
        after = next(item for item in self.target.versioned_rows("Reviews") if item["ID"] == item_id)
        verified = (
            result["status"] == "Succeeded"
            and after["WorkState"] == "closed"
            and after["Resolution"] == reason
            and after["ResolvedBy"] == self.personas[persona][1]
            and after["ResolutionAuthority"] == "fictional-workforce"
        )
        return {
            "requestId": request["ID"],
            "status": "Closed" if verified else "Closure unconfirmed",
            "reviewId": item_id,
            "version": after["{VersionNumber}"],
        }

    def change_pdf(self, persona, kind):
        if persona != "custodian":
            raise PermissionError("The fictional case custodian owns evidence version changes.")
        check = self.view()["checks"].get(kind)
        if not check or not check.get("receiptId"):
            raise HandoffError("Record a review before demonstrating a PDF version change.")
        files = evidence_items(self.case(), kind, self.target.pdfs.values())
        if not files:
            raise HandoffError("The current evidence packet has no PDF to replace.")
        file = files[0]
        version = f"{1 + int(file['{VersionNumber}'].split('.')[0])}.0"
        file["{VersionNumber}"] = version
        self.target.pdf_bytes[file["ID"], version] = fictional_pdf(
            f"Fictional revised {kind} evidence v{version}."
        )
        return {"status": "PDF version changed", "version": version}

    def advance(self, persona, kind, expected):
        if persona != "custodian":
            raise PermissionError("The fictional case custodian owns evidence editions.")
        before = self.case()
        changes = evidence_advance(before, kind, expected, self.view())
        with self.target.db() as db:
            result = db.execute(
                "UPDATE items SET data=json_patch(data,?), version=version+1 "
                "WHERE list='Applications' AND id=? AND version=?",
                (compact(changes), before["ID"], int(before["{VersionNumber}"].split(".")[0])),
            )
            if result.rowcount != 1:
                raise HandoffError("The case changed before the evidence edition was saved.")
        self.add_capture(kind)
        self.advance_log.append(
            {"role": OWNERS["advanceEvidenceEdition"], "actor": self.personas[persona][1], **changes}
        )
        return {"status": "Evidence edition advanced", "edition": self.case()[CHECKS[kind]["edition"]]}
