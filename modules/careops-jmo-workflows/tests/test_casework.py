"""Run staff handoffs through the packaged definitions and a fictional SharePoint target."""

import copy
import json
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from intake import approve_handoff
from intake.recruitment import COLUMNS
from intake.solution import ROOT, VERSION, ZIP_NAME
from tests.flow_fixture import LocalTarget, fixtures, packaged_flows
from tests.test_intake import snapshot_scenario

WORKER = "worker@example.invalid"
SUPERVISOR = "supervisor@example.invalid"
MANAGER = "manager@example.invalid"
DELEGATE = "delegate@example.invalid"
WORKFORCE = "workforce@example.invalid"
CUSTODIAN = "custodian@example.invalid"
REFERENCE = "JMO-RIV-17"
EVIDENCE_DOCUMENTS = {
    "pack-1": {
        "caseReference": REFERENCE,
        "service": "river",
        "term": "term-1",
        "supervision": "Capacity evidence pending",
        "source": "Fictional manager review",
    },
    "pack-2": {
        "caseReference": REFERENCE,
        "service": "river",
        "term": "term-1",
        "supervision": "Confirmed in the fictional case review",
        "source": "Fictional revised evidence",
    },
}


def evidence_bytes(edition):
    return (json.dumps(EVIDENCE_DOCUMENTS[edition], indent=2, sort_keys=True) + "\n").encode()


def evidence_metadata(edition):
    return {
        "edition": edition,
        "reference": "case-evidence",
        "sha256": sha256(evidence_bytes(edition)).hexdigest(),
        "service": "river",
        "term": "term-1",
    }


FIRST_EVIDENCE = evidence_metadata("pack-1")
SECOND_EVIDENCE = evidence_metadata("pack-2")


class CaseWorkFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        package = Path(os.environ.get("JMO_TEST_ZIP", ROOT / ".private/alm" / f"v{VERSION}" / ZIP_NAME))
        if not package.is_file():
            raise unittest.SkipTest(f"private ALM package not present: {package}")
        with ZipFile(package) as z:
            cls.flows = packaged_flows(z)
        if 11 not in cls.flows:
            raise AssertionError("The packaged staff handoff is missing")

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.target = LocalTarget(Path(temp.name) / "case.sqlite", fixtures()["A"])
        self.target.set_response(
            17,
            {
                "contact": WORKER,
                "service": "river",
                "term": "term-1",
                "supervision": "requested",
            },
        )
        initial = self.target.run(self.flows[8], {"resourceData": {"responseId": 17}})
        self.assertEqual(initial["status"], "Succeeded", initial)
        [self.application] = self.target.rows("Applications")
        [self.task] = self.target.rows("SupervisorTasks")
        for actor, role in (
            (WORKER, "worker"),
            (SUPERVISOR, "supervisor"),
            (MANAGER, "manager"),
            (DELEGATE, "delegate"),
            (WORKFORCE, "workforce"),
            (CUSTODIAN, "custodian"),
        ):
            self.grant(actor, role)

    def seed(self, table, key, fields):
        row = {"IntakeKey": key, "Title": key, **fields}
        with self.target.db() as db:
            return db.execute(
                "INSERT INTO items(list,key,data) VALUES(?,?,?)", (table, key, json.dumps(row))
            ).lastrowid

    def grant(self, actor, role, *, service="river", application=None, until="2027-01-01T00:00:00Z"):
        app = application or self.application
        key = f"grant/{app['ID']}/{role}/{actor}"
        self.seed(
            "CaseGrants",
            key,
            {
                "SourceSnapshot": json.dumps(
                    {
                        "actor": actor,
                        "role": role,
                        "applicationId": app["ID"],
                        "authority": f"fixture-{role}",
                        "service": service,
                        "validFrom": "2026-01-01T00:00:00Z",
                        "validUntil": until,
                    }
                )
            },
        )

    def item(self, actor, action, **fields):
        command = {"caseReference": REFERENCE, "action": action, "reason": "Fictional reason", **fields}
        key = f"request-{len(self.target.rows('CaseRequests')) + 1}"
        properties = {
            "Title": command["caseReference"],
            "ActionCode": action,
            "RequestReason": command["reason"],
            "ExpectedSequence": command.get("expected"),
            "TaskKey": command.get("taskKey"),
            "ReviewKey": command.get("reviewKey"),
            "CampaignKey": command.get("campaignKey"),
            "OtherCaseRef": command.get("otherCase"),
            "NewRevision": command.get("newRevision"),
            "RelatedKey": command.get("relatedKey"),
            "Recommendation": command.get("recommendation"),
            "{VersionNumber}": "1.0",
            "Author": {"Email": actor},
            "Editor": {"Email": actor},
        }
        properties.update({column: command[k] for k, column in COLUMNS.items() if k in command})
        if "evidence" in command:
            evidence = command["evidence"]
            properties.update(
                EvidenceEdition=evidence["edition"],
                EvidenceRef=evidence["reference"],
                EvidenceHash=evidence["sha256"],
                Service=evidence["service"],
                Term=evidence["term"],
            )
        identifier = self.seed("CaseRequests", key, properties)
        return {
            "ID": identifier,
            "ActionCode": action,
            "{VersionNumber}": "1.0",
            "Author": {"Email": actor},
        }

    def submit(self, actor, action, **fields):
        return self.target.run(self.flows[11], self.item(actor, action, **fields))

    def event(self, item):
        return self.target.run(self.flows[11], item)

    def ok(self, result):
        self.assertEqual(result["status"], "Succeeded", result)
        [receipt] = result["results"]
        self.assertEqual(receipt["applicationId"], self.application["ID"], result)
        self.assertEqual(receipt["caseReference"], REFERENCE)
        return receipt


class CaseWorkTests(CaseWorkFixture):
    def test_saved_actor_and_request_text_are_checked_before_writes(self):
        cases = (
            ("worker'@example.invalid", "worker-correction", {}),
            (WORKER, "worker-correction", {"caseReference": "JMO-RIV-'17"}),
            (WORKER, "worker-correction", {"reason": " \t\n"}),
            (WORKFORCE, "workforce-close", {"reviewKey": "", "expected": 1}),
            (WORKFORCE, "evidence-register", {"evidence": FIRST_EVIDENCE | {"sha256": "g" * 64}}),
        )
        for author, action, fields in cases:
            with self.subTest(action=action, fields=fields):
                self.assertEqual(self.submit(author, action, **fields)["status"], "Failed")
                self.assertEqual(self.target.rows("CaseEvents"), [])
                self.assertEqual(self.target.rows("Reviews"), [])

    def test_worker_correction_replays_to_one_queue_entry(self):
        request = self.item(
            WORKER, "worker-correction", reason="Please correct the recorded contact details."
        )
        first = self.event(request)
        self.assertEqual(self.ok(first), self.ok(self.event(request)))
        [entry] = self.target.rows("Reviews")
        self.assertEqual(
            (entry["ApplicationId"], entry["WorkType"], entry["WorkState"]),
            (self.application["ID"], "worker-correction", "open"),
        )
        self.assertEqual(self.target.rows("Applications"), [self.application])
        snapshot_scenario("worker-correction", self.target, [first])

    def test_wrong_actor_and_edited_command_cannot_submit(self):
        self.assertEqual(self.submit(MANAGER, "worker-correction")["status"], "Failed")
        request = self.item(WORKER, "worker-correction")
        with self.target.db() as db:
            db.execute(
                """UPDATE items SET data=json_set(data,'$."{VersionNumber}"','2.0') WHERE id=?""",
                (request["ID"],),
            )
        self.assertEqual(self.event(request)["status"], "Failed")
        self.assertEqual(self.target.rows("Reviews"), [])

    def test_supervisor_return_and_confirmation(self):
        request = self.item(
            SUPERVISOR,
            "supervisor-return",
            taskKey=self.task["IntakeKey"],
            expected=0,
            reason="Please confirm protected supervision time.",
        )
        first = self.event(request)
        self.assertEqual(self.ok(first), self.ok(self.event(request)))
        [entry] = self.target.rows("Reviews")
        self.assertEqual(entry["WorkType"], "supervisor-return")
        confirmed = self.submit(
            SUPERVISOR, "supervisor-confirm", taskKey=self.task["IntakeKey"], expected=1
        )
        self.ok(confirmed)
        rows = self.target.rows("CaseEvents")
        self.assertEqual([row["State"] for row in rows], ["returned", "confirmed"])
        self.assertEqual(rows[-1]["AuthorityRef"], "fixture-supervisor")
        snapshot_scenario("supervisor-response", self.target, [first, confirmed])

    def test_supervisor_wrong_service_or_closed_case_is_held(self):
        outside = "outside@example.invalid"
        self.grant(outside, "supervisor", service="hill")
        fields = {"taskKey": self.task["IntakeKey"], "expected": 0}
        self.assertEqual(self.submit(outside, "supervisor-confirm", **fields)["status"], "Failed")
        with self.target.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.RecordState','Archived') WHERE list='Applications'"
            )
        self.assertEqual(self.submit(SUPERVISOR, "supervisor-confirm", **fields)["status"], "Failed")
        self.assertFalse(self.target.rows("CaseEvents"))

    def recommend(self, expected=0, evidence=FIRST_EVIDENCE):
        return self.submit(
            MANAGER, "manager-recommend", expected=expected, evidence=evidence, recommendation="recommend"
        )

    def test_joined_staff_handoffs_keep_one_case(self):
        runs = []

        def accept(actor, action, **fields):
            result = self.submit(actor, action, **fields)
            self.ok(result)
            runs.append(result)

        correction = self.item(
            WORKER, "worker-correction", reason="Please review my recorded contact details."
        )
        first = self.event(correction)
        self.assertEqual(self.ok(first), self.ok(self.event(correction)))
        runs.append(first)
        [review] = self.target.rows("Reviews")
        self.assertEqual(review["WorkType"], "worker-correction")
        accept(
            WORKFORCE, "workforce-close", expected=1, reviewKey=review["IntakeKey"],
            reason="Reviewed with the worker.",
        )

        accept(
            SUPERVISOR,
            "supervisor-return",
            taskKey=self.task["IntakeKey"],
            expected=0,
            reason="Confirm the protected supervision time.",
        )
        [capacity_return] = [
            row for row in self.target.rows("Reviews") if row["WorkType"] == "supervisor-return"
        ]
        accept(
            WORKFORCE,
            "workforce-close",
            expected=1,
            reviewKey=capacity_return["IntakeKey"],
            reason="Capacity details supplied.",
        )
        accept(SUPERVISOR, "supervisor-confirm", taskKey=self.task["IntakeKey"], expected=1)
        [capacity] = [row for row in self.target.rows("CaseEvents") if row["State"] == "confirmed"]
        self.assertEqual(capacity["AuthorityRef"], "fixture-supervisor")

        accept(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE)
        accept(
            MANAGER, "manager-recommend", expected=0, evidence=FIRST_EVIDENCE, recommendation="recommend"
        )
        return_reason = "Attach the recorded supervision confirmation to the packet."
        accept(DELEGATE, "delegate-return", expected=1, evidence=FIRST_EVIDENCE, reason=return_reason)
        [decision_return] = [
            row for row in self.target.rows("Reviews") if row["WorkType"] == "delegate-return"
        ]

        final_document = EVIDENCE_DOCUMENTS["pack-2"] | {"supervisionEventId": capacity["ID"]}
        final_bytes = (json.dumps(final_document, indent=2, sort_keys=True) + "\n").encode()
        final_evidence = SECOND_EVIDENCE | {"sha256": sha256(final_bytes).hexdigest()}
        accept(WORKFORCE, "evidence-register", evidence=final_evidence)
        accept(
            WORKFORCE,
            "workforce-close",
            expected=1,
            reviewKey=decision_return["IntakeKey"],
            reason="Registered evidence edition 2.",
        )
        accept(
            MANAGER, "manager-recommend", expected=2, evidence=final_evidence, recommendation="recommend"
        )
        self.assertEqual(
            self.submit(DELEGATE, "delegate-approve", expected=3, evidence=FIRST_EVIDENCE)["status"],
            "Failed",
        )
        accept(DELEGATE, "delegate-approve", expected=3, evidence=final_evidence)

        reviews = self.target.rows("Reviews")
        self.assertEqual(
            [row["WorkType"] for row in reviews],
            ["worker-correction", "supervisor-return", "delegate-return"],
        )
        self.assertTrue(
            all(
                row["WorkState"] == "closed" and row["ResolutionAuthority"] == "fixture-workforce"
                for row in reviews
            )
        )
        self.assertEqual(reviews[0]["SourceSnapshot"], review["SourceSnapshot"])
        events = [
            row for row in self.target.rows("CaseEvents") if row.get("Stream", "").startswith("decision/")
        ]
        self.assertEqual(
            [row["State"] for row in events], ["recommended", "returned", "recommended", "approved"]
        )
        self.assertEqual(events[1]["Reason"], return_reason)
        self.assertEqual(events[-1]["EvidenceEdition"], "pack-2")
        self.assertEqual(events[-1]["EvidenceHash"], final_evidence["sha256"])
        self.assertEqual(events[-1]["PreviousEventId"], events[-2]["ID"])
        self.assertEqual(events[-1]["AuthorityRef"], "fixture-delegate")
        self.assertEqual(self.target.rows("Applications"), [self.application])
        if dest := os.environ.get("JMO_REHEARSAL_EVIDENCE"):
            folder = Path(dest)
            (folder / "joined-staff-evidence-pack-1.json").write_bytes(evidence_bytes("pack-1"))
            (folder / "joined-staff-evidence-pack-2.json").write_bytes(final_bytes)
        snapshot_scenario("joined-staff-handoffs", self.target, runs)

    def test_delegate_return_then_new_edition_and_approval(self):
        self.ok(self.submit(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE))
        first = self.recommend()
        self.ok(first)
        returned = self.submit(
            DELEGATE,
            "delegate-return",
            expected=1,
            evidence=FIRST_EVIDENCE,
            reason="Verify supervision evidence and resend the recommendation.",
        )
        self.ok(returned)
        self.ok(self.submit(WORKFORCE, "evidence-register", evidence=SECOND_EVIDENCE))
        revised = self.recommend(expected=2, evidence=SECOND_EVIDENCE)
        self.ok(revised)
        final = self.submit(DELEGATE, "delegate-approve", expected=3, evidence=SECOND_EVIDENCE)
        self.ok(final)
        rows = [
            row for row in self.target.rows("CaseEvents") if row.get("Stream", "").startswith("decision/")
        ]
        self.assertEqual(
            [row["State"] for row in rows], ["recommended", "returned", "recommended", "approved"]
        )
        self.assertEqual([row["EvidenceEdition"] for row in rows], ["pack-1", "pack-1", "pack-2", "pack-2"])
        self.assertEqual(rows[-1]["PreviousEventId"], rows[-2]["ID"])
        self.assertEqual(rows[-1]["AuthorityRef"], "fixture-delegate")
        self.assertEqual(rows[1]["Reason"], "Verify supervision evidence and resend the recommendation.")
        self.assertEqual(len(self.target.rows("Applications")), 1)
        snapshot_scenario("manager-and-delegate", self.target, [first, returned, revised, final])

    def test_careops_decision_after_workforce_return_is_written_once(self):
        requester = {"displayName": "Fixture manager", "email": MANAGER}
        delegate = {"displayName": "Fixture delegate", "email": DELEGATE}
        site = "https://example.invalid/sites/workforce"
        route = {"delegate": delegate, "packetSite": site, "version": "fixture-1",
                 "service": "river", "term": "term-1", "authorityRef": "fixture-delegate",
                 "validFrom": "2026-11-01T00:00:00Z", "validUntil": "2027-01-01T00:00:00Z"}

        def latest():
            return max((row for row in self.target.rows("CaseEvents") if row.get("Stream", "").startswith("decision/")),
                       key=lambda row: row["Sequence"])

        def packet():
            return approve_handoff.request(latest(), route, requester, "2026-12-01T08:00:00Z", "fixture",
                                          b"x" * 32, site + "/evidence/" + latest()["EvidenceEdition"])

        def approval(mapping):
            return {"requestId": mapping["request"]["requestId"], "decidedBy": delegate, "outcome": "Approved",
                    "decidedAt": "2026-12-01T09:00:00Z", "approvalResponseId": "fixture-" + mapping["revision"]["EvidenceEdition"]}

        self.ok(self.submit(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE))
        self.ok(self.recommend())
        original = packet()
        reason = "Confirm protected supervision time in the revised recommendation."
        self.ok(self.submit(DELEGATE, "delegate-return", expected=1, evidence=FIRST_EVIDENCE, reason=reason))
        self.assertEqual(latest()["Reason"], reason)
        self.ok(self.submit(WORKFORCE, "evidence-register", evidence=SECOND_EVIDENCE))
        self.ok(self.recommend(expected=2, evidence=SECOND_EVIDENCE))
        revised = packet()
        self.assertNotEqual(original["request"]["requestId"], revised["request"]["requestId"])
        old = approve_handoff.reconcile(original, approval(original), latest(), route)
        self.assertEqual((old["disposition"], old["caseAction"]), ("historical", None))
        response = approval(revised)
        ready = approve_handoff.reconcile(revised, response, latest(), route)
        command = self.item(DELEGATE, ready["caseAction"], expected=ready["revision"]["Sequence"], evidence=SECOND_EVIDENCE)
        self.assertEqual(self.ok(self.event(command)), self.ok(self.event(command)))
        repeated = approve_handoff.reconcile(revised, response, latest(), route, prior=ready)
        self.assertEqual((repeated["disposition"], repeated["caseAction"]), ("historical", None))
        self.assertIsNone(approve_handoff.reconcile(original, approval(original), latest(), route, prior=old)["caseAction"])
        decisions = [row for row in self.target.rows("CaseEvents") if row["State"] == "approved"]
        self.assertEqual([(row["EvidenceEdition"], row["AuthorityRef"]) for row in decisions], [("pack-2", "fixture-delegate")])
        self.assertEqual(len(self.target.rows("Applications")), 1)

    def test_unregistered_evidence_cannot_be_recommended(self):
        self.assertEqual(self.recommend()["status"], "Failed")
        self.assertFalse(self.target.rows("CaseEvents"))

    def test_wrong_evidence_or_self_approval_cannot_decide(self):
        self.ok(self.submit(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE))
        self.ok(self.recommend())
        self.grant(MANAGER, "delegate")
        self.assertEqual(
            self.submit(MANAGER, "delegate-approve", expected=1, evidence=FIRST_EVIDENCE)["status"],
            "Failed",
        )
        self.assertEqual(
            self.submit(DELEGATE, "delegate-approve", expected=1, evidence=SECOND_EVIDENCE)["status"],
            "Failed",
        )
        self.assertEqual(len(self.target.rows("CaseEvents")), 2)

    def test_workforce_closure_is_repeat_safe_and_preserves_request(self):
        self.ok(self.submit(WORKER, "worker-correction"))
        [review] = self.target.rows("Reviews")
        close = self.item(
            WORKFORCE,
            "workforce-close",
            expected=1,
            reviewKey=review["IntakeKey"],
            reason="Verified with the worker and recorded the correction.",
        )
        self.assertEqual(self.ok(self.event(close)), self.ok(self.event(close)))
        [closed] = self.target.rows("Reviews")
        self.assertEqual(closed["WorkState"], "closed")
        self.assertEqual(closed["SourceSnapshot"], review["SourceSnapshot"])
        self.assertEqual(closed["ResolutionAuthority"], "fixture-workforce")
        self.assertEqual(self.target.rows("Applications"), [self.application])

    def test_registered_evidence_edition_is_immutable_and_service_scoped(self):
        first = self.submit(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE)
        self.assertEqual(
            self.ok(first), self.ok(self.submit(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE))
        )
        self.assertEqual(
            self.submit(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE | {"sha256": "8" * 64})[
                "status"
            ],
            "Failed",
        )
        self.assertEqual(
            self.submit(WORKFORCE, "evidence-register", evidence=SECOND_EVIDENCE | {"service": "hill"})[
                "status"
            ],
            "Failed",
        )
        self.assertEqual(len(self.target.rows("CaseEvents")), 1)

    def campaign_file(self, batch):
        return self.target.run(self.flows[10], self.target.publish(batch))

    def campaign_case(self):
        first = self.campaign_file(fixtures()["A"]["batch"])
        self.assertEqual(first["status"], "Succeeded", first)
        [app] = [
            a for a in self.target.rows("Applications") if a["ID"] == first["results"][0]["applicationId"]
        ]
        self.grant(CUSTODIAN, "custodian", application=app)
        return app

    def campaign_revision(self, revision, state="active", **values):
        baseline = copy.deepcopy(fixtures()["A"]["batch"])
        baseline.update(contract="jmo-campaign/2", batchId=f"casework-revision-{revision}")
        item = baseline["applications"][0]
        item.update(revision=revision, state=state, **values)
        if state == "withdrawn":
            item["preferences"] = []
        return baseline

    def test_custodian_acknowledges_and_records_late_match_without_moving_cases(self):
        campaign = self.campaign_case()
        claim = self.campaign_revision(1, match={"responseId": 17, "approval": "pending-match"})
        self.assertEqual(self.campaign_file(claim)["status"], "Failed")
        [review] = self.target.rows("Reviews")
        fields = {"campaignKey": campaign["IntakeKey"], "reviewKey": review["IntakeKey"]}
        match_request = self.item(
            CUSTODIAN,
            "custodian-record-match",
            otherCase=campaign["CaseReference"],
            evidence=FIRST_EVIDENCE,
            reason="Reviewed the independently evidenced match.",
            **fields,
        )
        self.assertEqual(self.event(match_request)["status"], "Failed")
        self.assertEqual(self.target.rows("CaseEvents"), [])
        self.assertEqual(self.target.rows("Reviews"), [review])
        ack = self.item(
            CUSTODIAN,
            "custodian-acknowledge",
            caseReference=campaign["CaseReference"],
            reason="Custodian has received the held reconciliation request.",
            **fields,
        )
        first = self.event(ack)
        self.assertEqual(first["status"], "Succeeded", first)
        self.assertEqual(first["results"], self.event(ack)["results"])
        before = self.target.rows("Applications")
        result = self.event(match_request)
        self.assertEqual(self.ok(result), self.ok(self.event(match_request)))
        self.assertEqual(self.target.rows("Applications"), before)
        [acknowledgement, match] = self.target.rows("CaseEvents")
        self.assertEqual(acknowledgement["State"], "acknowledged")
        self.assertEqual(match["State"], "match-recorded")
        self.assertEqual(match["ApplicationId"], self.application["ID"])
        self.assertEqual(match["RelatedCaseId"], campaign["ID"])
        self.assertEqual(match["AuthorityRef"], "fixture-custodian")
        snapshot_scenario("late-match-disposition", self.target, [first, result])

        # Restoring a receipt later cannot establish that it preceded a historic decision.
        with self.target.db() as db:
            db.execute("UPDATE items SET id=(SELECT MAX(id)+1 FROM items) WHERE id=?", (acknowledgement["ID"],))
        prior_events = self.target.rows("CaseEvents")
        self.assertEqual(self.event(match_request)["status"], "Failed")
        self.assertEqual(self.target.rows("CaseEvents"), prior_events)

    def test_late_match_holds_an_acknowledgement_for_a_replaced_review(self):
        campaign = self.campaign_case()
        claim = self.campaign_revision(1, match={"responseId": 17, "approval": "pending-match"})
        self.assertEqual(self.campaign_file(claim)["status"], "Failed")
        [review] = self.target.rows("Reviews")
        fields = {"campaignKey": campaign["IntakeKey"], "reviewKey": review["IntakeKey"]}
        ack = self.submit(CUSTODIAN, "custodian-acknowledge", caseReference=campaign["CaseReference"], **fields)
        self.assertEqual(ack["status"], "Succeeded", ack)
        before = self.target.rows("CaseEvents")
        # The restored review has the same business key and a new SharePoint item ID.
        with self.target.db() as db:
            db.execute("DELETE FROM items WHERE list=? AND key=?", ("Reviews", review["IntakeKey"]))
        self.assertEqual(self.campaign_file(claim)["status"], "Failed")
        [replacement] = self.target.rows("Reviews")
        self.assertEqual(replacement["IntakeKey"], review["IntakeKey"])
        self.assertNotEqual(replacement["ID"], review["ID"])
        match = self.submit(CUSTODIAN, "custodian-record-match", otherCase=campaign["CaseReference"],
                            evidence=FIRST_EVIDENCE, **fields)
        self.assertEqual(match["status"], "Failed", match)
        self.assertEqual(self.target.rows("CaseEvents"), before)

    def test_custodian_authority_is_for_exact_withdrawn_revision(self):
        campaign = self.campaign_case()
        fields = {
            "caseReference": campaign["CaseReference"],
            "campaignKey": campaign["IntakeKey"],
            "expected": 2,
            "newRevision": 3,
            "evidence": FIRST_EVIDENCE,
        }
        self.assertEqual(self.submit(CUSTODIAN, "custodian-authorise-reopen", **fields)["status"], "Failed")
        withdrawal = self.campaign_file(self.campaign_revision(2, state="withdrawn"))
        self.assertEqual(withdrawal["status"], "Succeeded", withdrawal)
        self.assertEqual(
            self.submit(CUSTODIAN, "custodian-authorise-reopen", **(fields | {"expected": 1}))["status"],
            "Failed",
        )
        result = self.submit(CUSTODIAN, "custodian-authorise-reopen", **fields)
        self.assertEqual(result["status"], "Succeeded", result)
        [authority] = self.target.rows("CaseEvents")
        self.assertEqual(
            (authority["State"], authority["CampaignRevision"], authority["RequestedRevision"]),
            ("reopening-authorised", 2, 3),
        )
        self.assertEqual(self.campaign_file(self.campaign_revision(3))["status"], "Failed")
        [record] = self.target.rows("CampaignRecords")
        self.assertEqual(record["CampaignState"], "withdrawn")
        snapshot_scenario("reopening-authority", self.target, [result])

    def test_supervisor_cannot_confirm_a_superseded_campaign_request(self):
        campaign = self.campaign_case()
        self.grant(SUPERVISOR, "supervisor", application=campaign)
        [task] = [
            row for row in self.target.rows("SupervisorTasks") if row["ApplicationId"] == campaign["ID"]
        ]
        fields = {"caseReference": campaign["CaseReference"], "taskKey": task["IntakeKey"], "expected": 0}
        self.assertEqual(self.submit(SUPERVISOR, "supervisor-return", **fields)["status"], "Succeeded")
        self.assertEqual(
            self.campaign_file(self.campaign_revision(2, state="withdrawn"))["status"], "Succeeded"
        )
        self.assertEqual(
            self.submit(SUPERVISOR, "supervisor-confirm", **(fields | {"expected": 1}))["status"], "Failed"
        )
        self.assertEqual(len(self.target.rows("CaseEvents")), 1)

    def test_competing_delegate_decisions_share_one_next_event_slot(self):
        self.ok(self.submit(WORKFORCE, "evidence-register", evidence=FIRST_EVIDENCE))
        self.ok(self.recommend())
        first = self.item(DELEGATE, "delegate-approve", expected=1, evidence=FIRST_EVIDENCE)
        other = self.item(
            DELEGATE,
            "delegate-return",
            expected=1,
            evidence=FIRST_EVIDENCE,
            reason="The evidence requires clarification.",
        )
        self.target.ledger_barrier = threading.Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(self.event, (first, other)))
        self.assertEqual(sorted(r["status"] for r in results), ["Failed", "Succeeded"])
        recorded = [row for row in self.target.rows("CaseEvents") if row.get("Sequence") == 2]
        self.assertEqual(len(recorded), 1)
        self.assertIn(recorded[0]["State"], {"approved", "returned"})

    def test_workforce_queue_can_record_a_reviewed_source_exception(self):
        request = self.item(WORKFORCE, "workforce-open", relatedKey="batch/fictional/issue-1")
        first = self.event(request)
        self.assertEqual(self.ok(first), self.ok(self.event(request)))
        [review] = self.target.rows("Reviews")
        self.assertEqual(review["OwnerRole"], "Medical workforce")
        self.assertEqual(review["WorkType"], "workforce-exception")
        self.assertEqual(json.loads(review["SourceSnapshot"])["relatedKey"], "batch/fictional/issue-1")

    def test_expired_authority_cannot_append_a_supervision_decision(self):
        actor = "past-supervisor@example.invalid"
        self.grant(actor, "supervisor", until="2026-11-26T23:59:00Z")
        result = self.submit(actor, "supervisor-confirm", taskKey=self.task["IntakeKey"], expected=0)
        self.assertEqual(result["status"], "Failed")
        self.assertEqual(self.target.rows("CaseEvents"), [])
