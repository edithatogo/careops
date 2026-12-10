"""Rehearse the staff intake definition and its durable storage contract."""

import json
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from canvas.intake_flow import FLOW_ID, PARAMETER, RECEIPT_COLUMNS, intake
from intake.casework import casework
from intake.solution import CASEWORK_ID

from .flow_fixture import LocalTarget, fixtures
from .test_clinician_onboarding import ScreeningRun
from .workflow_rehearsal import compact

AUTHOR = "workforce@example.invalid"
DRAFT = "canvas/57cfac3b-18c7-4cba-82b8-bfb995f8f575"


class CanvasTarget(LocalTarget):
    def configure(self, profile, register=True):
        super().configure(profile, register)
        for label in ("CanvasIntake", "CanvasIntakeReceipts"):
            guid = str(uuid5(NAMESPACE_URL, profile["site"] + "/" + label))
            self.tables[guid] = label
        ids = {table: identifier for identifier, table in self.tables.items()}
        self.binding = {
            "site": profile["site"],
            "source": "workforce-pilot",
            "mapEdition": 1,
            "staging": ids["CanvasIntake"],
            "receipts": ids["CanvasIntakeReceipts"],
            "applications": ids["Applications"],
            "reviews": ids["Reviews"],
            "uniqueKeysVerified": True,
            "submitters": [AUTHOR],
        }

    def submit(self, flow, event):
        self.params[PARAMETER] = compact(self.binding)
        return self.run(flow, event, item_list="CanvasIntake", runner=ScreeningRun)

    def writable_columns(self, table):
        return (
            set(RECEIPT_COLUMNS)
            if table == "CanvasIntakeReceipts"
            else super().writable_columns(table)
        )

    def seed(self, table, key, fields):
        with self.db() as db:
            return db.execute(
                "INSERT INTO items(list,key,data) VALUES(?,?,?)",
                (table, key, compact(fields)),
            ).lastrowid

    def stage(self, key=DRAFT, actor=AUTHOR, **overrides):
        event = {
            "Title": key,
            "IntakeKey": key,
            "Contact": "doctor@example.invalid",
            "Service": "river",
            "Term": "term-1",
            "Supervision": "requested",
            "Author": {"Email": actor},
            "Editor": {"Email": actor},
            "{VersionNumber}": "1.0",
            **overrides,
        }
        item_id = self.seed("CanvasIntake", key, event)
        return {**event, "ID": item_id}


class CanvasIntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        package = os.environ.get("JMO_STAFF_ZIP")
        if package:
            with ZipFile(package) as archive:
                root = SafeET.fromstring(archive.read("customizations.xml"))
                indexed = {
                    flow.attrib["WorkflowId"].strip("{}").lower(): flow
                    for flow in root.findall(".//Workflow")
                }

                def definition(identifier):
                    metadata = indexed[identifier]
                    name = metadata.findtext("JsonFileName").lstrip("/")
                    assert (
                        metadata.findtext("StateCode"),
                        metadata.findtext("StatusCode"),
                    ) == ("0", "1")
                    return json.loads(archive.read(name))["properties"]["definition"]

                cls.flow = definition(FLOW_ID)
                cls.casework = definition(str(CASEWORK_ID))
        else:
            trigger, actions, _ = intake()
            cls.flow = {"triggers": {"When_received": trigger}, "actions": actions}
            trigger, actions, _ = casework()
            cls.casework = {"triggers": {"When_received": trigger}, "actions": actions}

    def setUp(self):
        scratch = self.enterContext(tempfile.TemporaryDirectory())
        self.target = CanvasTarget(
            Path(scratch) / "canvas.sqlite", next(iter(fixtures().values()))
        )

    def run_request(self, request):
        return self.target.submit(self.flow, request)

    def accepted(self, result):
        self.assertEqual(result["status"], "Succeeded", result)
        (receipt,) = result["results"]
        self.assertEqual(receipt["disposition"], "accepted")
        return receipt

    def test_staging_is_distinct_from_accepted_application(self):
        request = self.target.stage()
        self.assertFalse(self.target.rows("CanvasIntakeReceipts"))
        receipt = self.accepted(self.run_request(request))
        (row,) = self.target.rows("Applications")
        (saved,) = self.target.rows("CanvasIntakeReceipts")
        self.assertEqual(saved["RequestId"], request["ID"])
        self.assertEqual(saved["ApplicationId"], row["ID"])
        self.assertEqual(saved["CaseReference"], row["CaseReference"])
        self.assertNotIn("doctor@example.invalid", saved["SourceSnapshot"])
        self.target.staff_edit("Applications", DRAFT, "Staff work stays")
        self.assertEqual(self.accepted(self.run_request(request)), receipt)
        self.assertEqual(self.target.rows("CanvasIntakeReceipts"), [saved])
        self.assertEqual(
            self.target.rows("Applications")[0]["StaffNote"], "Staff work stays"
        )

    def test_receipt_relationship_corruption_is_not_accepted_or_replaced(self):
        request = self.target.stage()
        self.accepted(self.run_request(request))
        for field, value in (("ApplicationId", 9999), ("RequestId", 9999),
                             ("CaseReference", "JMO-WRONG")):
            with self.subTest(field=field):
                with self.target.db() as db:
                    original = db.execute(
                        "SELECT data FROM items WHERE list='CanvasIntakeReceipts'"
                    ).fetchone()[0]
                    db.execute(
                        "UPDATE items SET data=json_set(data, ?, ?) WHERE list='CanvasIntakeReceipts'",
                        ("$." + field, value),
                    )
                changed = self.target.rows("CanvasIntakeReceipts")
                cases = self.target.rows("Applications")
                result = self.run_request(request)
                self.assertEqual(result["status"], "Failed", result)
                self.assertEqual(self.target.rows("CanvasIntakeReceipts"), changed)
                self.assertEqual(self.target.rows("Applications"), cases)
                with self.target.db() as db:
                    db.execute("UPDATE items SET data=? WHERE list='CanvasIntakeReceipts'", (original,))

    def test_two_valid_applications_by_same_person_keep_distinct_keys(self):
        first = self.accepted(self.run_request(self.target.stage()))
        second = self.accepted(
            self.run_request(
                self.target.stage("canvas/aaaaac3b-18c7-4cba-82b8-bfb995f8f575")
            )
        )
        self.assertNotEqual(first["caseReference"], second["caseReference"])
        self.assertEqual(len(self.target.rows("Applications")), 2)

    def test_verified_source_change_holds_one_discrepancy(self):
        request = self.target.stage()
        self.accepted(self.run_request(request))
        original = self.target.rows("Applications")
        first = self.target.rows("CanvasIntakeReceipts")
        self.target.binding["mapEdition"] += 1
        for _ in range(2):
            result = self.run_request(request)
            self.assertEqual(result["status"], "Succeeded", result)
            self.assertEqual(result["results"][0]["disposition"], "held")
        self.assertEqual(self.target.rows("Applications"), original)
        self.assertEqual(self.target.rows("CanvasIntakeReceipts"), first)
        self.assertEqual(len(self.target.rows("Reviews")), 1)

    def test_different_answers_cannot_replace_the_saved_canonical_answer(self):
        request = self.target.stage(Term="term-2")
        self.target.seed(
            "Applications",
            DRAFT,
            {
                "IntakeKey": DRAFT,
                "CaseReference": "JMO-CANVAS-" + DRAFT.removeprefix("canvas/"),
                "RecordState": "Open",
                "Term": "term-1",
                "SourceSnapshot": compact(
                    {
                        "source": self.target.binding["source"],
                        "mapEdition": 1,
                        "actor": AUTHOR,
                        "answers": {
                            "contact": request["Contact"],
                            "service": request["Service"],
                            "term": "term-1",
                            "supervision": request["Supervision"],
                        },
                    }
                ),
            },
        )
        before = self.target.rows("Applications")
        for _ in range(2):
            self.assertEqual(
                self.run_request(request)["results"][0]["disposition"], "held"
            )
        self.assertEqual(self.target.rows("Applications"), before)
        self.assertEqual(len(self.target.rows("Reviews")), 1)
        self.assertFalse(self.target.rows("CanvasIntakeReceipts"))

    def test_accepted_canvas_case_reopens_in_existing_casework(self):
        accepted = self.accepted(self.run_request(self.target.stage()))
        case_id = accepted["applicationId"]
        reference = accepted["caseReference"]
        grant_key = f"grant/{case_id}/worker/{AUTHOR}"
        self.target.seed(
            "CaseGrants",
            grant_key,
            {
                "IntakeKey": grant_key,
                "SourceSnapshot": compact(
                    {
                        "actor": AUTHOR,
                        "role": "worker",
                        "applicationId": case_id,
                        "service": "river",
                        "authority": "fixture-worker",
                        "validFrom": "2026-01-01T00:00:00Z",
                        "validUntil": "2027-01-01T00:00:00Z",
                    }
                ),
            },
        )
        event = {
            "ActionCode": "worker-correction",
            "{VersionNumber}": "1.0",
            "Author": {"Email": AUTHOR},
            "Editor": {"Email": AUTHOR},
        }
        event["ID"] = self.target.seed(
            "CaseRequests",
            "fictional-correction",
            event
            | {
                "Title": reference,
                "RequestReason": "Confirm the preferred term",
            },
        )
        first = self.target.run(self.casework, event)
        self.assertEqual(first["status"], "Succeeded", first)
        self.assertEqual(
            self.target.run(self.casework, event)["results"], first["results"]
        )
        (review,) = self.target.rows("Reviews")
        self.assertEqual(
            (review["ApplicationId"], review["CaseReference"]), (case_id, reference)
        )
        self.assertEqual(len(self.target.rows("Applications")), 1)

    def test_rejects_unauthorised_edited_or_mismatched_item(self):
        attempts = [
            self.target.stage(actor="other@example.invalid"),
            self.target.stage(
                "canvas/aaaaac3b-18c7-4cba-82b8-bfb995f8f575",
                Editor={"Email": "other@example.invalid"},
            ),
            self.target.stage(
                "canvas/bbbbbc3b-18c7-4cba-82b8-bfb995f8f575",
                **{"{VersionNumber}": "2.0"},
            ),
            self.target.stage("canvas/cccccc3b-18c7-4cba-82b8-bfb995f8f575")
            | {"Term": "term-2"},
            self.target.stage(
                "canvas/dddddc3b-18c7-4cba-82b8-bfb995f8f575", Service="river' invalid"
            ),
            self.target.stage("canvas/malformed"),
        ]
        for attempt in attempts:
            with self.subTest(request_id=attempt["ID"]):
                self.assertEqual(self.run_request(attempt)["status"], "Failed")
        self.assertFalse(self.target.rows("Applications"))
        self.assertFalse(self.target.rows("CanvasIntakeReceipts"))

    def test_invalid_or_aliased_binding_fails_closed(self):
        request = self.target.stage()
        self.target.binding["reviews"] = self.target.binding["receipts"]
        self.assertEqual(self.run_request(request)["status"], "Failed")
        self.assertFalse(self.target.rows("Applications"))

    def test_race_and_lost_reply_use_one_application_and_receipt(self):
        request = self.target.stage()
        self.target.barrier = threading.Barrier(2)
        self.target.lose_ack = "Applications"
        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = pool.map(self.run_request, (request, request))
        self.assertEqual(self.accepted(first), self.accepted(second))
        self.assertEqual(len(self.target.rows("Applications")), 1)
        self.assertEqual(len(self.target.rows("CanvasIntakeReceipts")), 1)

    def test_failed_receipt_write_leaves_one_case_and_an_owned_recovery_item(self):
        request = self.target.stage()
        self.target.reject_once = "CanvasIntakeReceipts"
        self.assertEqual(self.run_request(request)["status"], "Failed")
        (case,) = self.target.rows("Applications")
        self.assertFalse(self.target.rows("CanvasIntakeReceipts"))
        (recovery,) = self.target.rows("Reviews")
        self.assertEqual(recovery["CaseReference"], case["CaseReference"])
        self.assertIn("readback", recovery["SourceSnapshot"])
        self.assertEqual(
            self.accepted(self.run_request(request))["applicationId"], case["ID"]
        )
        self.assertEqual(self.target.rows("Applications"), [case])

    def test_withdrawn_or_archived_case_replay_never_creates_another(self):
        request = self.target.stage()
        receipt = self.accepted(self.run_request(request))
        with self.target.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.RecordState','Archived') WHERE list='Applications'"
            )
        result = self.run_request(request)
        self.assertEqual(result["status"], "Succeeded", result)
        self.assertEqual(result["results"][0]["disposition"], "closed")
        self.assertEqual(
            result["results"][0]["applicationId"], receipt["applicationId"]
        )
        self.assertEqual(len(self.target.rows("CanvasIntakeReceipts")), 1)
