"""Acceptance cases for the original eight workflow identities in the candidate ZIP."""

import json
import os
import unittest
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from intake.recruitment import PURPOSES, RECEIPT_STEPS
from intake.solution import BASE, ROOT, VERSION, ZIP_NAME
from tests.test_casework import (
    DELEGATE,
    FIRST_EVIDENCE,
    MANAGER,
    REFERENCE,
    SECOND_EVIDENCE,
    SUPERVISOR,
    WORKER,
    WORKFORCE,
    CaseWorkFixture,
)
from tests.test_intake import snapshot_scenario


class RecruitmentPackageTests(unittest.TestCase):
    def test_eight_templates_use_jmo_requests_without_external_delivery_actions(self):
        package = Path(os.environ.get("JMO_TEST_ZIP", ROOT / ".private/alm" / f"v{VERSION}" / ZIP_NAME))
        original_zip = next(BASE.glob("*.zip"), None)
        if original_zip is None or not package.is_file():
            self.skipTest("private ALM packages not present")
        with ZipFile(original_zip) as original, ZipFile(package) as current:
            for number in (1, 2, 3, 4, 5, 6, 7, 9):
                name = next(
                    n for n in original.namelist() if n.startswith(f"Workflows/JMOFlow{number:02}-")
                )
                with self.subTest(flow=number):
                    data = json.loads(current.read(name))["properties"]
                    self.assertNotEqual(original.read(name), current.read(name))
                    self.assertEqual(set(data["connectionReferences"]), {"shared_sharepointonline"})
                    [trigger] = data["definition"]["triggers"].values()
                    self.assertEqual(trigger["inputs"]["host"]["operationId"], "GetOnNewItems")
                    self.assertTrue(trigger["conditions"])

    def test_existing_binding_upgrades_without_changing_the_application_namespace(self):
        from tempfile import TemporaryDirectory

        from intake.target import EXTRA_RESOURCES, INTAKE_RESOURCES, settings_for
        from tests.flow_fixture import LocalTarget, fixtures

        package = Path(os.environ.get("JMO_TEST_ZIP", ROOT / ".private/alm" / f"v{VERSION}" / ZIP_NAME))
        current_tpl = package.parent / "deployment-settings.template.json"
        old_tpl = ROOT / ".private/alm/v0.4.0.0/deployment-settings.template.json"
        if not current_tpl.is_file() or not old_tpl.is_file():
            self.skipTest("private ALM deployment-settings templates not present")
        current = json.loads(current_tpl.read_text())
        old = json.loads(old_tpl.read_bytes())
        with TemporaryDirectory() as directory:
            t = LocalTarget(Path(directory) / "upgrade.sqlite", fixtures()["A"])
            profile = t.profile
            target = {
                "profile": {k: v for k, v in profile.items() if k not in ("batch", "site")},
                "site": profile["site"],
                "resources": {n: g for g, n in t.tables.items() if n in INTAKE_RESOURCES},
            }
            old_settings, previous = settings_for(target, old)
            target["resources"].update({n: g for g, n in t.tables.items() if n in EXTRA_RESOURCES})
            new_settings, updated = settings_for(target, current)
            self.assertEqual(previous, {k: updated[k] for k in previous})
            self.assertEqual(
                {(v["SchemaName"], v["Value"]) for v in old_settings["EnvironmentVariables"]},
                {
                    (v["SchemaName"], v["Value"])
                    for v in new_settings["EnvironmentVariables"]
                    if v["SchemaName"].removeprefix("jmow_") not in EXTRA_RESOURCES
                },
            )
            self.assertEqual({k for k in updated if k not in previous}, {k + "Id" for k in EXTRA_RESOURCES})


class RecruitmentTests(CaseWorkFixture):
    def setUp(self):
        super().setUp()
        self.director = "director@example.invalid"
        self.panel = "panel-one@example.invalid"
        self.grant(self.director, "director")
        self.grant(self.panel, "panel")
        for edition in (FIRST_EVIDENCE, SECOND_EVIDENCE):
            self.ok(self.submit(WORKFORCE, "evidence-register", evidence=edition))
        self.routes = {
            "manager": ("manager", MANAGER),
            "worker": ("worker", WORKER),
            "director": ("director", self.director),
            "hr": ("hr", "contracts@example.invalid"),
            "education": ("education", "education@example.invalid"),
            "access-owner": ("access-owner", "access@example.invalid"),
            "panel-one": ("panel", self.panel),
            "first": ("referee", "ref-one@example.invalid"),
            "second": ("referee", "ref-two@example.invalid"),
        }
        for route, (role, address) in self.routes.items():
            self.asset(self.route_key(route), {"role": role, "address": address, "edition": "routing-1"})
        for purpose, spec in PURPOSES.items():
            for variant in spec.variants:
                self.asset(
                    f"material/{purpose}/{variant}",
                    {
                        "edition": "template-1",
                        "reference": f"templates/{purpose}/{variant}",
                        "subject": "[case] " + purpose,
                        "text": "For [case] in [service], [term].",
                        "minutes": 35 if variant == "teams" else 45 if variant == "in-person" else 0,
                    },
                )
        self.runs = []

    def route_key(self, route):
        return f"route/{self.application['ID']}/river/term-1/{route}"

    def asset(self, key, value):
        self.seed("RecruitmentResources", key, {"SourceSnapshot": json.dumps(value)})

    def request(self, action, expected, *, actor=WORKFORCE, evidence=FIRST_EVIDENCE, slot="main", **fields):
        purpose, verb = action.split("-", 1)
        if verb in RECEIPT_STEPS and purpose != "eligibility":
            fields = {
                "receipt": f"proof/{purpose}/{slot}/{verb}",
                "occurred": "2026-11-26T01:35:00Z",
                **fields,
            }
        return self.item(actor, action, expected=expected, slot=slot, evidence=evidence, **fields)

    def run_request(self, request):
        purpose = request["ActionCode"].split("-", 1)[0]
        number = 3 if purpose == "eligibility" else PURPOSES[purpose].number
        result = self.target.run(self.flows[number], request)
        self.runs.append(result)
        return result

    def advance(self, action, expected, **fields):
        return self.ok(self.run_request(self.request(action, expected, **fields)))

    def refused(self, action, expected, **fields):
        result = self.run_request(self.request(action, expected, **fields))
        self.assertEqual(result["status"], "Failed", result)

    def release(self, purpose, variant, *, slot="main", start=0, **fields):
        self.advance(purpose + "-prepare", start, variant=variant, slot=slot, **fields)
        self.advance(purpose + "-claim", start + 1, slot=slot)
        self.advance(purpose + "-deliver", start + 2, slot=slot)
        return start + 3

    def decision(self, state="approve"):
        self.ok(
            self.submit(
                MANAGER,
                "manager-recommend",
                expected=0,
                recommendation="recommend",
                evidence=FIRST_EVIDENCE,
            )
        )
        self.ok(self.submit(DELEGATE, "delegate-" + state, expected=1, evidence=FIRST_EVIDENCE))

    def work(self, purpose):
        return [
            r for r in self.target.rows("CaseEvents") if r.get("Purpose") == purpose and r.get("Sequence")
        ]

    def accepted_offer(self):
        self.decision()
        self.release("checklist", "external")
        self.advance("checklist-sign", 3, actor=self.director, evidence=SECOND_EVIDENCE)
        self.release("offer", "temporary", decision=2, dependency=4)
        self.advance("offer-accept", 3, actor=WORKER)

    def test_eligibility_workspace_kit_and_separate_submission_advice(self):
        self.refused("kit-prepare", 0, variant="internal", dependency=1, due="2026-12-01T00:00:00Z")
        self.advance("eligibility-refer", 0)
        self.release("guidance", "campaign-route", dependency=1)
        cmd = self.request("eligibility-clear", 1)
        self.assertEqual(self.ok(self.run_request(cmd)), self.ok(self.run_request(cmd)))
        with self.target.db() as db:
            self.assertEqual(db.execute("SELECT name FROM folders").fetchall(), [(REFERENCE,)])
        self.assertEqual(json.loads(self.work("eligibility")[-1]["Packet"])["Name"], REFERENCE)
        self.refused("kit-prepare", 0, variant="internal", dependency=2, due="2026-11-15T00:00:00Z")
        self.release("kit", "internal", dependency=2, due="2026-12-01T00:00:00Z")
        self.release("briefing", "external", dependency=2, due="2026-12-07T00:00:00Z")
        self.assertNotEqual(
            json.loads(self.work("kit")[0]["Packet"])["due"],
            json.loads(self.work("briefing")[0]["Packet"])["due"],
        )
        self.advance("kit-acknowledge", 3, actor=WORKER)
        self.release("acknowledgement", "received")
        self.assertEqual(len(self.target.rows("Reviews")), 1)
        self.assertEqual(self.work("kit")[-1]["State"], "acknowledged")
        snapshot_scenario("eligibility-kit", self.target, self.runs)

    def test_signed_checklist_approved_offer_acceptance_contract_access_orientation(self):
        self.refused("offer-prepare", 0, variant="temporary", decision=2, dependency=4)
        self.accepted_offer()
        for purpose in ("contract", "orientation", "access"):
            self.release(purpose, purpose, dependency=4)
            self.refused(purpose + "-finish", 3)
            self.advance(purpose + "-finish", 3, evidence=SECOND_EVIDENCE)
            self.assertEqual(self.work(purpose)[-1]["State"], "completed")
        self.release("managerhandoff", "contract-ready", dependency=4)
        self.advance("managerhandoff-confirm", 3, actor=MANAGER)
        signed = self.work("checklist")[-1]
        self.assertEqual(
            (signed["Actor"], signed["State"], signed["EvidenceEdition"]),
            (self.director, "signed", "pack-2"),
        )
        self.assertEqual(self.work("offer")[-1]["Actor"], WORKER)
        snapshot_scenario("offer-onboarding", self.target, self.runs)

    def test_panel_disclosure_recusal_and_two_distinct_referees(self):
        self.release("coi", "declaration", slot="panel-one")
        self.refused("coi-disclose", 3, slot="panel-one", actor=WORKER, evidence=SECOND_EVIDENCE)
        self.advance("coi-disclose", 3, actor=self.panel, slot="panel-one", evidence=SECOND_EVIDENCE)
        self.advance("coi-recuse", 4, actor=MANAGER, slot="panel-one", evidence=FIRST_EVIDENCE)
        for slot in ("first", "second"):
            self.release("reference", "reference", slot=slot)
            self.advance("reference-receive", 3, slot=slot, evidence=SECOND_EVIDENCE)
        received = [r for r in self.work("reference") if r["State"] == "received"]
        self.assertEqual(
            {json.loads(r["Packet"])["audience"]["address"] for r in received},
            {"ref-one@example.invalid", "ref-two@example.invalid"},
        )
        self.assertEqual(self.work("coi")[-1]["State"], "recused")
        snapshot_scenario("panel-references", self.target, self.runs)

    def test_reject_same_second_referee_and_stale_material(self):
        with self.target.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.SourceSnapshot',(SELECT json_extract(data,'$.SourceSnapshot') FROM items WHERE key=?)) WHERE key=?",
                (self.route_key("first"), self.route_key("second")),
            )
        self.refused("reference-prepare", 0, variant="reference", slot="second")
        self.advance("acknowledgement-prepare", 0, variant="received")
        with self.target.db() as db:
            material_id = "material/acknowledgement/received"
            db.execute(
                "UPDATE items SET data=json_set(data,'$.SourceSnapshot',json_set(json_extract(data,'$.SourceSnapshot'),'$.edition','template-2')) WHERE key=?",
                (material_id,),
            )
        self.refused("acknowledgement-claim", 1)
        self.assertEqual([r["State"] for r in self.work("acknowledgement")], ["preview"])

    def test_brisbane_interviews_and_separately_gated_questions(self):
        for variant, utc, minutes in (
            ("teams", "2026-01-19T23:15:00Z", 35),
            ("in-person", "2026-07-19T23:15:00Z", 45),
        ):
            with self.subTest(variant=variant):
                sequence = len(self.work("interview"))
                self.advance("interview-prepare", sequence, variant=variant, scheduled=utc)
                draft = json.loads(self.work("interview")[-1]["Packet"])
                start = datetime.fromisoformat(utc)
                self.assertEqual(
                    draft["startBrisbane"],
                    start.astimezone(ZoneInfo("Australia/Brisbane")).strftime("%Y-%m-%d %H:%M"),
                )
                self.assertEqual(
                    (datetime.fromisoformat(draft["endUtc"]) - start).total_seconds(), minutes * 60
                )
        self.advance("interview-claim", 2)
        self.advance("interview-deliver", 3)
        self.refused(
            "panelinvite-prepare",
            0,
            slot="panel-one",
            variant="teams",
            scheduled="2026-07-19T23:15:00Z",
            dependency=4,
        )
        self.release(
            "panelinvite", "in-person", slot="panel-one", scheduled="2026-07-19T23:15:00Z", dependency=4
        )
        self.advance("panelinvite-confirmseat", 3, actor=self.panel, slot="panel-one")
        self.advance(
            "questions-prepare", 0, variant="questions", scheduled="2026-12-01T01:00:00Z", dependency=4
        )
        self.refused("questions-claim", 1)
        self.advance(
            "questions-prepare", 1, variant="questions", scheduled="2026-11-26T00:00:00Z", dependency=4
        )
        self.advance("questions-claim", 2)
        self.advance("questions-deliver", 3)
        snapshot_scenario("interview-questions", self.target, self.runs)

    def test_delayed_negative_outcome_and_reconcile_uncertain_receipt(self):
        self.decision("decline")
        self.refused("outcome-prepare", 0, variant="progress", scheduled="2026-11-27T00:00:00Z", decision=2)
        self.advance(
            "outcome-prepare",
            0,
            variant="delayed-non-progress",
            scheduled="2026-12-01T01:00:00Z",
            decision=2,
        )
        self.refused("outcome-claim", 1)
        self.advance(
            "outcome-prepare",
            1,
            variant="delayed-non-progress",
            scheduled="2026-11-20T01:00:00Z",
            decision=2,
        )
        self.refused("outcome-claim", 2, evidence=SECOND_EVIDENCE)
        self.advance("outcome-claim", 2)
        self.advance("outcome-uncertain", 3)
        self.refused("outcome-claim", 4)
        self.refused("outcome-deliver", 4, occurred="2027-01-01T00:00:00Z")
        cmd = self.request("outcome-deliver", 4)
        self.assertEqual(self.ok(self.run_request(cmd)), self.ok(self.run_request(cmd)))
        self.assertEqual(len([r for r in self.work("outcome") if r["State"] == "delivered"]), 1)
        snapshot_scenario("outcome-recovery", self.target, self.runs)

    def test_placement_preferences_allocation_and_occupied_slot(self):
        self.accepted_offer()
        self.refused("allocation-prefer", 0, actor=WORKER, firstChoice="ward-a", secondChoice="ward-a")
        self.advance("allocation-prefer", 0, actor=WORKER, firstChoice="ward-a", secondChoice="ward-b")
        args = {"variant": "allocated", "dependency": 4, "capacity": 1, "placement": "ward-a"}
        self.refused("allocation-prepare", 1, **args)
        self.ok(self.submit(SUPERVISOR, "supervisor-confirm", expected=0, taskKey=self.task["IntakeKey"]))
        for placement in ("ward-a", "ward-b"):
            self.asset(
                "slot/river/term-1/" + placement,
                {
                    "service": "river",
                    "term": "term-1",
                    "placement": placement,
                    "accredited": True,
                    "available": True,
                    "edition": "slots-1",
                },
            )
        self.seed(
            "CaseEvents",
            "reservation/river/term-1/ward-a",
            {"ApplicationId": 999, "State": "reserved", "SourceSnapshot": '{"applicationId":999}'},
        )
        self.advance("allocation-prepare", 1, **args)
        self.assertEqual(self.advance("allocation-claim", 2)["disposition"], "Queued")
        self.refused("allocation-deliver", 3)
        self.advance("allocation-replan", 3, reason="Review occupied first preference")
        self.release("allocation", "allocated", start=4, dependency=4, capacity=1, placement="ward-b")
        self.advance("allocation-accept", 7, actor=WORKER)
        self.assertEqual(self.work("allocation")[-1]["State"], "accepted")
        reservation = next(r for r in self.target.rows("CaseEvents") if r["IntakeKey"].endswith("/ward-b"))
        self.assertEqual(reservation["ApplicationId"], self.application["ID"])
        snapshot_scenario("placement-allocation", self.target, self.runs)

    def test_waitlist_before_offer_does_not_reserve_a_placement(self):
        self.decision()
        self.advance("allocation-prefer", 0, actor=WORKER, firstChoice="ward-a", secondChoice="ward-b")
        self.release("allocation", "waitlist", start=1, decision=2)
        self.advance("allocation-accept", 4, actor=WORKER)
        self.assertEqual(self.work("allocation")[-1]["State"], "waitlist-acknowledged")
        self.assertFalse(any(r["State"] == "reserved" for r in self.target.rows("CaseEvents")))

    def test_mismatched_binding_and_unrelated_trigger_do_not_process(self):
        cmd = self.request("eligibility-clear", 0)
        self.assertEqual(self.target.run(self.flows[1], cmd)["status"], "Skipped")
        with self.target.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.RecruitmentDocumentsId','wrong') WHERE list='SourceBindings'"
            )
        self.assertEqual(self.run_request(cmd)["status"], "Failed")
        self.assertEqual(self.work("eligibility"), [])
