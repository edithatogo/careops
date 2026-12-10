"""Execute the screening workflows with fictional SharePoint rows and versioned PDFs."""

import json
import os
import re
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from threading import Barrier, Lock
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from clinician_onboarding.build import FLOW_IDS, load_package
from clinician_onboarding.contracts import (
    CHECKS,
    LISTS,
    PARAMETER,
    check_key,
    current_reviews,
)
from clinician_onboarding.flow import definition
from intake.solution import digest
from intake.solution import save as save_json
from tests.flow_fixture import ConnectorError, LostReply, Run, Terminated, compact
from workflow_support import SP

OFFICER = "workforce@fictional.invalid"
REVIEWERS = {"ahpra": "registration@fictional.invalid", "google": "screening@fictional.invalid"}
BINDINGS = {
    "site": "https://fictional.invalid/sites/jmo-screening",
    "uniqueKeysVerified": True,
    **{name: f"00000000-0000-4000-8000-{i:012x}" for i, name in enumerate(LISTS, start=1)},
}
CASE = {
    "ID": 101,
    "CaseReference": "JMO-DEMO-101",
    "Service": "fictional-service",
    "RecordState": "Open",
    "OnboardingRoleRef": "demo-medical-role",
    "OnboardingClaimsEdition": 1,
    "OnboardingAhpraEdition": 1,
    "OnboardingGoogleEdition": 1,
}


class ScreeningRun(Run):
    def evaluate(self, tree):
        if tree[0] == "call":
            name = tree[1]
            if name == "outputs" and tree[2] in (
                (("literal", "Select_page"),), (("literal", "Select_itemId"),),
            ):
                return {"body": super().evaluate(tree)}
            functions = {
                "addProperty": lambda record, key, value: {**record, key: value},
                "endsWith": str.endswith,
                "last": lambda value: value[-1],
                "skip": lambda value, count: value[count:],
                "take": lambda value, count: value[:count],
                "trim": str.strip,
                "xml": lambda record: record,
                "xpath": self.text_xpath,
            }
            if name in functions:
                return functions[name](*(self.evaluate(arg) for arg in tree[2]))
        return super().evaluate(tree)

    @staticmethod
    def text_xpath(record, query):
        match = re.fullmatch(r'not\(translate\(string\(/value\),"([^"]+)",""\)\)', query)
        assert match is not None, query
        return not (set(record["value"]) - set(match[1]))

    def action(self, name, action):
        if action["type"] == "Scope":
            self.block(action["actions"])
            return None
        if action["type"] == "ParseJson" and name in {"Actor", "Case_reference"}:
            content = self.resolve(action["inputs"]["content"])
            if isinstance(content, str):
                json.loads(content)
        return super().action(name, action)


def fictional_pdf(label):
    content = f"BT /F1 12 Tf 54 740 Td ({label}) Tj ET\n".encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources "
            b"<< /Font << /F1 5 0 R >> >> >>"
        ),
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    data, offsets = bytearray(b"%PDF-1.4\n"), [0]
    for i, body in enumerate(objects, start=1):
        offsets.append(len(data))
        data.extend(f"{i} 0 obj\n".encode() + body + b"\nendobj\n")
    start = len(data)
    data.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
    return bytes(data)


class SharePointFixture:
    def __init__(self, folder):
        self.file = folder / "records.sqlite"
        with closing(sqlite3.connect(self.file)) as db, db:
            db.execute(
                "create table records(id integer primary key, list text, key text, data text, unique(list,key))"
            )
        self.cases = [deepcopy(CASE)]
        self.request_rows = {}
        self.grants = {}
        self.library = {}
        self.pdfs = {}
        self.lost_reply = None
        self.race_key = None
        self.race = Barrier(2)
        self.calls = []
        self.lock = Lock()
        self.before_case_read = None
        self.after_metadata_read = None
        for name, actor in [
            ("workforce", OFFICER),
            *((CHECKS[kind]["role"], a) for kind, a in REVIEWERS.items()),
        ]:
            key = f"grant/{CASE['ID']}/{name}/{actor}"
            self.grants[key] = {
                "IntakeKey": key,
                "SourceSnapshot": compact(
                    {
                        "actor": actor,
                        "role": name,
                        "applicationId": CASE["ID"],
                        "authority": "demo-authority-" + name,
                        "service": CASE["Service"],
                        "validFrom": "2026-11-01T00:00:00Z",
                        "validUntil": "2026-12-01T00:00:00Z",
                    }
                ),
            }

    @property
    def case(self):
        return self.cases[0]

    def request(self, kind, action, review=None, *, actor=None, **changes):
        actor = actor or (REVIEWERS[kind] if action == "review" else OFFICER)
        data = {
            "roleRef": self.case["OnboardingRoleRef"],
            "claimsEdition": self.case["OnboardingClaimsEdition"],
            "evidenceEdition": self.case[CHECKS[kind]["edition"]],
            **changes,
        }
        if review is not None:
            data["review"] = review
        request_id = len(self.request_rows) + 1
        self.request_rows[request_id] = {
            "ID": request_id,
            "Title": self.case["CaseReference"],
            "ActionCode": f"onboarding-{kind}-{action}",
            "ScreeningPayload": compact(data),
            "{VersionNumber}": "1.0",
            "Author": {"Email": actor},
            "Editor": {"Email": actor},
        }
        return deepcopy(self.request_rows[request_id])

    def captures(self, kind, count=None, capture=None, **overrides):
        count = (1 if kind == "ahpra" else 5) if count is None else count
        capture = capture or f"DEMO-{kind}"
        files = []
        for page in range(1, count + 1):
            item_id = 1 + len(self.library)
            identifier = f"fixture-{item_id}"
            filename = f"{capture}-{page:02}.pdf"
            self.library[item_id] = {
                "ID": item_id,
                "{VersionNumber}": "1.0",
                "{Identifier}": identifier,
                "{FilenameWithExtension}": filename,
                "{IsFolder}": False,
                "ApplicationId": self.case["ID"],
                "RoleRef": self.case["OnboardingRoleRef"],
                "ClaimsEdition": self.case["OnboardingClaimsEdition"],
                "EvidenceEdition": self.case[CHECKS[kind]["edition"]],
                "CheckType": kind,
                "CaptureRef": capture,
                "ResultPage": page,
            }
            label = f"Fictional {kind} screening evidence. Results page {page}."
            self.pdfs[identifier] = fictional_pdf(label)
            files.append({"page": page, "itemId": item_id, "version": "1.0"})
        review = {
            "captureRef": capture,
            "checkedAt": "2026-11-26T23:30:00Z",
            "reason": "Fictional review finding.",
            "reviewedAll": True,
            "outcome": CHECKS[kind]["clear"],
            "files": files,
        }
        if kind == "ahpra":
            review.update(
                copyAuthority=True,
                identityMatched=True,
                registrationCurrent=True,
                categoryMatches=True,
                qualificationsMatch=True,
                conditionsCompatible=True,
            )
        else:
            review.update(
                query='"Fictional Clinician" DEMO',
                locale="en-AU",
                captureState="five-pages",
                shortfallReason="",
            )
        return {**review, **overrides}

    def rows(self, table, key=None):
        with closing(sqlite3.connect(self.file)) as db:
            sql = "select id,data from records where list=?"
            arguments = (table,)
            if key is not None:
                sql += " and key=?"
                arguments += (key,)
            return [{"ID": ident, **json.loads(data)} for ident, data in db.execute(sql, arguments)]

    def connector(self, operation, parameters):
        if parameters["dataset"] != BINDINGS["site"]:
            raise ConnectorError("Wrong fixture site")
        with self.lock:
            self.calls.append((operation, parameters.get("table")))
        if operation == "GetFileMetadata":
            size = len(self.pdfs[parameters["id"]])
            if self.after_metadata_read is not None:
                self.after_metadata_read()
            return {"Size": size}
        table = next(key for key in LISTS if BINDINGS[key] == parameters["table"])
        if operation == "GetItem":
            if table == "requests":
                return deepcopy(self.request_rows[parameters["id"]])
            assert table == "cases"
            if self.before_case_read is not None:
                self.before_case_read(self.case)
            return deepcopy(next(row for row in self.cases if row["ID"] == parameters["id"]))
        if operation == "GetFileItem":
            assert table == "library"
            if parameters["id"] not in self.library:
                raise ConnectorError("Fictional file missing")
            return deepcopy(self.library[parameters["id"]])
        if operation == "GetItems":
            column, value = re.fullmatch(
                r"(IntakeKey|CaseReference) eq '([^']+)'", parameters["$filter"]
            ).groups()
            if table == "cases":
                return {"value": [deepcopy(x) for x in self.cases if x[column] == value][:2]}
            if table == "grants":
                return {"value": [deepcopy(self.grants[value])] if value in self.grants else []}
            matches = self.rows(table, value)
            if self.race_key == value and not matches:
                self.race.wait(5)
            return {"value": matches[:2]}
        assert operation == "PostItem" and table in ("receipts", "reviews"), (operation, table)
        item = parameters["item"]
        with closing(sqlite3.connect(self.file)) as db, db:
            try:
                ident = db.execute(
                    "insert into records(list,key,data) values (?,?,?)",
                    (table, item["IntakeKey"], compact(item)),
                ).lastrowid
            except sqlite3.IntegrityError as ex:
                raise ConnectorError("Fixture unique key collision") from ex
        if self.lost_reply == item["IntakeKey"]:
            self.lost_reply = None
            raise LostReply("The fixture saved the row before the reply was lost")
        return {"ID": ident, **item}

    def execute(self, workflow, request, bindings=BINDINGS):
        (trigger,) = workflow["triggers"].values()
        run = ScreeningRun(self, request, {PARAMETER: compact(bindings)})
        if all(run.resolve(condition["expression"]) for condition in trigger["conditions"]):
            assert run.resolve(trigger["inputs"]["parameters"]) == {
                "dataset": bindings["site"],
                "table": bindings["requests"],
            }
            run.block(workflow["actions"])
            return run
        return None


class PackageReadbackTests(unittest.TestCase):
    def test_follows_solution_metadata_for_native_export_names(self):
        metadata = Element("ImportExportXml")
        workflows = SubElement(metadata, "Workflows")
        expected = {kind: definition(kind) for kind in CHECKS}
        package = BytesIO()
        with ZipFile(package, "w") as archive:
            for kind, workflow_id in FLOW_IDS.items():
                name = f"Workflows/Native{kind}-{workflow_id.upper()}.json"
                item = SubElement(workflows, "Workflow", WorkflowId="{" + workflow_id.upper() + "}")
                SubElement(item, "JsonFileName").text = "/" + name
                archive.writestr(name, json.dumps({"properties": {"definition": expected[kind]}}))
            archive.writestr("customizations.xml", tostring(metadata))
        self.assertEqual(load_package(package), expected)


class OnboardingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        archive = os.environ.get("JMO_ONBOARDING_ZIP")
        cls.workflows = load_package(archive) if archive else {kind: definition(kind) for kind in CHECKS}

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.target = SharePointFixture(Path(self.directory.name))

    def run_check(self, kind, request, **kwargs):
        return self.target.execute(self.workflows[kind], request, **kwargs)

    def open_check(self, kind):
        request = self.target.request(kind, "start")
        self.run_check(kind, request)
        return request

    def finding(self, kind, review):
        return self.run_check(kind, self.target.request(kind, "review", review))

    def reviews(self):
        return [row for row in self.target.rows("receipts") if row["EventType"] == "review"]

    def issue(self):
        return self.target.rows("reviews")[-1]["NextStep"]

    def test_both_checks_produce_the_current_case_review_pair(self):
        for kind in CHECKS:
            self.open_check(kind)
            self.finding(kind, self.target.captures(kind))
        receipts = self.target.rows("receipts")
        self.assertEqual(len(receipts), 4)
        self.assertEqual({r["ApplicationId"] for r in receipts}, {CASE["ID"]})
        self.assertEqual(self.target.rows("reviews"), [])
        status = current_reviews(self.target.case, receipts, self.target.rows("reviews"))
        self.assertEqual(status["status"], "Ready for workforce review")
        self.assertEqual(
            [len(json.loads(r["SourceSnapshot"])["review"]["files"]) for r in self.reviews()], [1, 5]
        )
        location = os.environ.get("JMO_ONBOARDING_EXAMPLE")
        if location:
            out = Path(location)
            out.mkdir()
            files = []
            for file in self.target.library.values():
                binary = self.target.pdfs[file["{Identifier}"]]
                filename = file["{FilenameWithExtension}"]
                (out / filename).write_bytes(binary)
                files.append(
                    {"name": filename, "sha256": digest(binary), "item": file["ID"], "version": "1.0"}
                )
            save_json(out / "fictional-binding.json", BINDINGS)
            save_json(out / "fictional-requests.json", list(self.target.request_rows.values()))
            save_json(
                out / "fictional-receipts.json", {"receipts": receipts, "current": status, "files": files}
            )

    def test_ahpra_conditions_or_qualifications_require_a_human_follow_up(self):
        self.open_check("ahpra")
        review = self.target.captures("ahpra", conditionsCompatible=False, qualificationsMatch=False)
        self.finding("ahpra", review)
        self.assertEqual(self.issue(), "ScreeningCaptureIncompleteOrInvalid")
        self.assertEqual(self.reviews(), [])
        self.finding("ahpra", {**review, "outcome": "follow-up"})
        self.assertEqual(self.reviews()[0]["WorkState"], "follow-up-required")
        self.assertEqual(self.issue(), "ReviewerFollowUpRequired")

    def test_ahpra_copy_requires_permission_but_missing_record_can_be_held(self):
        self.open_check("ahpra")
        evidence = self.target.captures("ahpra", copyAuthority=False)
        self.finding("ahpra", evidence)
        self.assertEqual(self.reviews(), [])
        self.assertNotIn("GetFileItem", [operation for operation, _ in self.target.calls])
        self.finding(
            "ahpra", {**evidence, "identityMatched": False, "files": [], "outcome": "unable-to-verify"}
        )
        self.assertEqual(self.reviews()[0]["Outcome"], "unable-to-verify")
        self.assertEqual(self.issue(), "ReviewerFollowUpRequired")

    def test_google_short_results_can_be_referred_and_never_clear(self):
        self.open_check("google")
        review = self.target.captures(
            "google", 3, captureState="natural-end", shortfallReason="Natural end."
        )
        self.finding("google", review)
        self.assertEqual(self.issue(), "ScreeningCaptureIncompleteOrInvalid")
        self.finding("google", {**review, "outcome": "refer"})
        self.assertEqual(self.reviews()[0]["Outcome"], "refer")
        self.assertEqual(self.issue(), "ReviewerFollowUpRequired")

    def test_google_blocked_capture_preserves_an_incomplete_finding(self):
        self.open_check("google")
        self.finding(
            "google",
            self.target.captures(
                "google",
                0,
                captureState="blocked-or-partial",
                shortfallReason="Blocked.",
                outcome="incomplete",
                reviewedAll=False,
            ),
        )
        self.assertEqual(self.reviews()[0]["Outcome"], "incomplete")
        self.assertEqual(self.issue(), "ReviewerFollowUpRequired")

    def test_duplicate_pages_duplication_of_files_and_unread_pages_cannot_clear(self):
        self.open_check("google")
        review = self.target.captures("google")
        for field in ("page", "itemId"):
            files = deepcopy(review["files"])
            files[-1][field] = files[0][field]
            with self.subTest(field=field):
                self.finding("google", {**review, "files": files})
                self.assertEqual(self.issue(), "ScreeningCaptureIncompleteOrInvalid")
        self.finding("google", {**review, "reviewedAll": False})
        self.assertEqual(self.reviews(), [])

    def test_unsaved_or_wrong_version_file_cannot_create_a_review(self):
        self.open_check("google")
        review = self.target.captures("google")
        item = review["files"][-1]["itemId"]
        for field, changed in (
            ("{VersionNumber}", "2.0"),
            ("CaptureRef", "DEMO-OTHER"),
            ("ApplicationId", 456),
            ("ResultPage", 2),
            ("{IsFolder}", True),
            ("{FilenameWithExtension}", "wrong.docx"),
        ):
            with self.subTest(field=field):
                original = self.target.library[item][field]
                self.target.library[item][field] = changed
                self.finding("google", review)
                self.assertEqual(self.issue(), "ScreeningEvidenceInvalid")
                self.target.library[item][field] = original
        del self.target.library[item]
        self.finding("google", review)
        self.assertEqual(self.issue(), "ScreeningProcessingUnconfirmed")
        self.assertEqual(self.reviews(), [])

    def test_review_requires_the_matching_opened_task(self):
        self.finding("ahpra", self.target.captures("ahpra"))
        self.assertEqual(self.issue(), "ScreeningTaskMissingOrInvalid")
        self.assertEqual(self.reviews(), [])

    def test_file_edition_changed_during_metadata_read_is_held(self):
        self.open_check("ahpra")
        review = self.target.captures("ahpra")
        file = self.target.library[review["files"][0]["itemId"]]
        self.target.after_metadata_read = lambda: file.update({"{VersionNumber}": "2.0"})
        self.finding("ahpra", review)
        self.assertEqual(self.issue(), "ScreeningEvidenceInvalid")
        self.assertEqual(self.reviews(), [])

    def test_an_open_exception_blocks_the_exact_current_review_pair(self):
        for kind in CHECKS:
            self.open_check(kind)
            self.finding(kind, self.target.captures(kind))
        self.finding("ahpra", self.target.captures("ahpra", capture="DEMO-conflict"))
        rows = self.target.rows("receipts")
        exceptions = self.target.rows("reviews")
        self.assertEqual(self.issue(), "ReceiptConflictOrUnconfirmed")
        self.assertEqual(
            current_reviews(self.target.case, rows, exceptions)["status"], "Follow-up required"
        )
        self.assertEqual(
            current_reviews(self.target.case, rows, [{**exceptions[0], "WorkState": "closed"}])["status"],
            "Ready for workforce review",
        )

    def test_short_google_capture_requires_contiguous_page_references(self):
        self.open_check("google")
        review = self.target.captures(
            "google", 2, captureState="natural-end", shortfallReason="Natural end.", outcome="refer"
        )
        last = review["files"][-1]
        last["page"] = 3
        self.target.library[last["itemId"]]["ResultPage"] = 3
        self.finding("google", review)
        self.assertEqual(self.issue(), "ScreeningEvidenceInvalid")
        self.assertEqual(self.reviews(), [])

    def test_replaying_a_stale_request_keeps_the_exception_on_its_original_edition(self):
        self.open_check("ahpra")
        request = self.target.request("ahpra", "review", self.target.captures("ahpra"))
        self.target.case["OnboardingAhpraEdition"] = 2
        self.run_check("ahpra", request)
        exception = self.target.rows("reviews")[0]
        self.assertEqual(self.issue(), "CaseEditionOrRequestTypeMismatch")
        self.target.case["OnboardingAhpraEdition"] = 3
        self.run_check("ahpra", request)
        self.assertEqual(self.target.rows("reviews"), [exception])
        self.assertEqual(
            current_reviews(self.target.case, self.target.rows("receipts"), [exception])["status"],
            "Awaiting review",
        )

    def test_binding_validation_rejects_a_reused_list_binding_before_reads(self):
        request = self.target.request("ahpra", "start")
        bindings = {**BINDINGS, "receipts": BINDINGS["reviews"]}
        with self.assertRaisesRegex(Terminated, "InvalidScreeningBindings"):
            self.run_check("ahpra", request, bindings=bindings)
        self.assertEqual(self.target.calls, [])

    def test_invalid_binding_and_case_reference_are_rejected_before_lookup(self):
        request = self.target.request("ahpra", "start")
        invalid_bindings = (
            {**BINDINGS, "site": BINDINGS["site"] + "?mode=test"},
            {**BINDINGS, "library": "z" + BINDINGS["library"][1:]},
        )
        for bindings in invalid_bindings:
            with self.assertRaisesRegex(Terminated, "InvalidScreeningBindings"):
                self.run_check("ahpra", request, bindings=bindings)
        self.assertEqual(self.target.calls, [])
        invalid_reference = "JMO-DEMO'101"
        request["Title"] = invalid_reference
        self.target.request_rows[request["ID"]]["Title"] = invalid_reference
        with self.assertRaisesRegex(Terminated, "InvalidScreeningCaseReference"):
            self.run_check("ahpra", request)
        self.assertEqual(self.target.calls, [("GetItem", BINDINGS["requests"])])

    def test_review_pattern_guards_prevent_weakening_the_source_contract(self):
        self.open_check("google")
        for invalid in (
            {"query": " \t"}, {"locale": "\u00a0 "}, {"reason": "\r\n"},
            {"checkedAt": "2026-11-26T23:30:00+00:00"},
        ):
            with self.subTest(fields=tuple(invalid)):
                self.finding("google", self.target.captures("google", **invalid))
                self.assertEqual(self.issue(), "ScreeningCaptureIncompleteOrInvalid")
        review = self.target.captures("google", capture="INVALID_SCOPE")
        self.finding("google", review)
        self.assertEqual(self.issue(), "ScreeningCaptureIncompleteOrInvalid")
        review = self.target.captures("google")
        file = review["files"][0]
        file["version"] = self.target.library[file["itemId"]]["{VersionNumber}"] = "01.0"
        self.finding("google", review)
        self.assertEqual(self.issue(), "ScreeningEvidenceInvalid")
        self.assertEqual(self.reviews(), [])

    def test_create_timeout_and_request_replays_return_one_immutable_receipt(self):
        request = self.open_check("ahpra")
        self.run_check("ahpra", request)
        self.open_check("ahpra")
        self.target.lost_reply = check_key(self.target.case, "ahpra", "review")
        review = self.target.captures("ahpra")
        command = self.target.request("ahpra", "review", review)
        run = self.run_check("ahpra", command)
        self.assertIn(["Create_Review", "LostReply"], run.errors)
        stored = self.target.rows("receipts")
        self.run_check("ahpra", command)
        self.finding("ahpra", dict(reversed(tuple(review.items()))))
        self.assertEqual(self.target.rows("receipts"), stored)
        self.assertEqual(self.target.rows("reviews"), [])
        self.assertEqual(sum(operation == "PostItem" for operation, _ in self.target.calls), 2)

    def test_competing_reviews_keep_the_first_commit_and_open_one_conflict(self):
        self.open_check("ahpra")
        review = self.target.captures("ahpra")
        requests = [
            self.target.request("ahpra", "review", {**review, "reason": f"Review {n}."}) for n in (1, 2)
        ]
        self.target.race_key = check_key(self.target.case, "ahpra", "review")
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda row: self.run_check("ahpra", row), requests))
        self.assertEqual(len(self.reviews()), 1)
        first = self.reviews()[0]
        self.assertEqual(len(self.target.rows("reviews")), 1)
        self.assertEqual(self.issue(), "ReceiptConflictOrUnconfirmed")
        for request in requests:
            self.run_check("ahpra", request)
        self.assertEqual(self.reviews(), [first])
        self.assertEqual(len(self.target.rows("reviews")), 1)

    def test_editions_are_read_again_before_writing_and_old_reviews_stay_historical(self):
        for kind in CHECKS:
            self.open_check(kind)
            self.finding(kind, self.target.captures(kind))
        old = deepcopy(self.reviews())
        self.target.case["OnboardingAhpraEdition"] = 2
        self.assertEqual(current_reviews(self.target.case, old, [])["status"], "Awaiting review")
        self.open_check("ahpra")
        capture = self.target.captures("ahpra")
        self.target.before_case_read = lambda case: case.update(OnboardingClaimsEdition=2)
        self.finding("ahpra", capture)
        self.assertEqual(self.issue(), "CaseEditionChanged")
        self.assertEqual(self.reviews(), old)

    def test_two_starts_for_a_replaced_ahpra_pdf_share_one_task(self):
        case = self.target.case
        for kind, reviewer in REVIEWERS.items():
            role = CHECKS[kind]["role"]
            key = f"grant/{case['ID']}/{role}/{OFFICER}"
            grant = self.target.grants.pop(f"grant/{case['ID']}/{role}/{reviewer}")
            self.target.grants[key] = {
                "IntakeKey": key,
                "SourceSnapshot": compact({**json.loads(grant["SourceSnapshot"]), "actor": OFFICER}),
            }

        self.open_check("ahpra")
        review = self.target.captures("ahpra")
        self.run_check("ahpra", self.target.request("ahpra", "review", review, actor=OFFICER))
        self.open_check("google")
        google = self.target.captures("google")
        self.run_check("google", self.target.request("google", "review", google, actor=OFFICER))
        original = {row["IntakeKey"]: row for row in self.target.rows("receipts")}
        google_key = check_key(case, "google", "review")

        case["OnboardingAhpraEdition"] = 2
        pdf = review["files"][0]
        item = self.target.library[pdf["itemId"]]
        item.update({"{VersionNumber}": "4.0", "EvidenceEdition": 2})
        self.target.pdfs[item["{Identifier}"]] = fictional_pdf("Replacement fictional Ahpra evidence.")
        updated = {**review, "files": [{**pdf, "version": "4.0"}]}
        starts = [self.target.request("ahpra", "start") for _ in range(2)]
        task_key = check_key(case, "ahpra", "task")
        self.target.race_key = task_key
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda request: self.run_check("ahpra", request), starts))
        (task,) = self.target.rows("receipts", task_key)
        self.assertIn(task["RequestId"], {request["ID"] for request in starts})
        self.assertEqual(current_reviews(case, self.target.rows("receipts"), [])["status"], "Awaiting review")

        request = self.target.request("ahpra", "review", updated, actor=OFFICER)
        self.run_check("ahpra", request)
        saved = {row["IntakeKey"]: row for row in self.target.rows("receipts")}
        self.assertEqual({key: saved[key] for key in original}, original)
        self.assertEqual(len(saved), 6)
        status = current_reviews(case, saved.values(), [])
        self.assertEqual(status["status"], "Ready for workforce review")
        self.assertEqual(status["checks"]["google"]["receiptId"], original[google_key]["ID"])
        self.assertEqual(status["checks"]["ahpra"]["receiptId"], saved[check_key(case, "ahpra", "review")]["ID"])
        for start in starts:
            self.run_check("ahpra", start)
        self.run_check("ahpra", request)
        self.assertEqual({row["IntakeKey"]: row for row in self.target.rows("receipts")}, saved)
        self.assertEqual(self.target.rows("reviews"), [])

    def test_expired_two_start_requests_need_authority_before_recovery(self):
        case = self.target.case
        case["OnboardingAhpraEdition"] = 2
        starts = [self.target.request("ahpra", "start") for _ in range(2)]
        grant = self.target.grants[f"grant/{case['ID']}/workforce/{OFFICER}"]
        original = json.loads(grant["SourceSnapshot"])
        grant["SourceSnapshot"] = compact({**original, "validUntil": "2026-11-02T00:00:00Z"})
        for request in starts:
            with self.assertRaisesRegex(Terminated, "ScreeningAuthorityNotEffective"):
                self.run_check("ahpra", request)
        self.assertEqual(self.target.rows("receipts"), [])
        self.assertEqual(self.target.rows("reviews"), [])

        # This is a fictional grant change, not an authorisation to renew a native grant.
        grant["SourceSnapshot"] = compact(original)
        for request in starts:
            self.run_check("ahpra", request)
        (task,) = self.target.rows("receipts", check_key(case, "ahpra", "task"))
        self.assertIn(task["RequestId"], {request["ID"] for request in starts})
        self.assertEqual(len(self.target.rows("receipts")), 1)
        self.assertEqual(current_reviews(case, self.target.rows("receipts"), [])["status"], "Awaiting review")
        for request in starts:
            self.run_check("ahpra", request)
        self.assertEqual(self.target.rows("receipts"), [task])

    def test_unauthorised_or_edited_requests_create_no_rows(self):
        request = self.target.request("ahpra", "start")
        edited = self.target.request_rows[request["ID"]]
        edited["{VersionNumber}"] = "2.0"
        with self.assertRaisesRegex(Terminated, "UnverifiedScreeningRequest"):
            self.run_check("ahpra", request)
        request = self.target.request("ahpra", "review", self.target.captures("ahpra"), actor=OFFICER)
        with self.assertRaisesRegex(Terminated, "ScreeningGrantUnavailable"):
            self.run_check("ahpra", request)
        request = self.target.request("google", "start")
        self.assertIsNone(self.run_check("ahpra", request))
        key = next(k for k in self.target.grants if k.endswith(OFFICER))
        grant = self.target.grants[key]
        grant["SourceSnapshot"] = compact(
            {**json.loads(grant["SourceSnapshot"]), "validUntil": "2026-11-02T00:00:00Z"}
        )
        with self.assertRaisesRegex(Terminated, "ScreeningAuthorityNotEffective"):
            self.run_check("google", request)
        self.assertEqual(self.target.rows("receipts") + self.target.rows("reviews"), [])

    def test_malformed_request_gets_a_safe_exception_after_authorization(self):
        request = self.target.request("google", "start", claimsEdition="not an edition")
        self.run_check("google", request)
        self.assertEqual(self.issue(), "ScreeningProcessingUnconfirmed")
        self.assertEqual(self.target.rows("receipts"), [])
        self.assertNotIn("not an edition", compact(self.target.rows("reviews")))

    def test_source_contains_only_the_approved_sharepoint_operations(self):
        operations = {"GetOnNewItems", "GetItems", "GetItem", "GetFileItem", "GetFileMetadata", "PostItem"}
        for workflow in self.workflows.values():
            seen = set()

            def verify(block, depth, names):
                self.assertLessEqual(depth, 8)
                for name, action in block.items():
                    self.assertNotIn(name.casefold(), names)
                    names.add(name.casefold())
                    self.assertTrue(set(action.get("runAfter", {})) <= set(block))
                    if action["type"] in {"Compose", "ParseJson"} and "runtimeConfiguration" in action:
                        self.assertEqual(
                            action["runtimeConfiguration"]["secureData"]["properties"], ["inputs"]
                        )
                    if action["type"] == "ParseJson":
                        schema = compact(action["inputs"]["schema"])
                        self.assertNotIn('"pattern":', schema)
                        self.assertNotIn('"patternProperties":', schema)
                    if action["type"] == "OpenApiConnection":
                        host = action["inputs"]["host"]
                        self.assertEqual(host["connectionName"], SP)
                        self.assertIn(host["operationId"], operations)
                        self.assertIn("outputs", action["runtimeConfiguration"]["secureData"]["properties"])
                        if host["operationId"] == "PostItem":
                            parameters = action["inputs"]["parameters"]
                            self.assertEqual(set(parameters), {"dataset", "table", "item"})
                            self.assertIsInstance(parameters["item"], dict)
                            self.assertIn("IntakeKey", parameters["item"])
                            self.assertEqual(action["inputs"]["retryPolicy"], {"type": "none"})
                    for children in (action.get("actions"), action.get("else", {}).get("actions")):
                        if children:
                            verify(children, depth + 1, names)

            verify(workflow["triggers"], 1, seen)
            verify(workflow["actions"], 1, seen)


if __name__ == "__main__":
    unittest.main()
