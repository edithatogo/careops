"""Test exact staff submission, workforce readback and exception closure."""

import os
import tempfile
import unittest
from pathlib import Path

from clinician_onboarding.contracts import CHECKS
from clinician_onboarding.handoff import OWNERS, HandoffError, case_scope, closure_request, resource_map
from tests.onboarding_staff_fixture import PERSONAS, StaffRehearsal
from workflow_support import digest, save_json

ONBOARDING = os.environ.get("JMO_ONBOARDING_ZIP")
CASEWORK = os.environ.get("JMO_CASEWORK_ZIP")
CAPTURE = os.environ.get("JMO_ONBOARDING_BINDING_CAPTURE")


class StaffHandoffTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.rehearse(self.folder)

    def rehearse(self, folder, *, operator_email=None):
        self.demo = StaffRehearsal(
            folder,
            Path(ONBOARDING) if ONBOARDING else None,
            Path(CASEWORK) if CASEWORK else None,
            operator_email=operator_email,
        )

    def open(self, kind):
        return self.demo.submit("workforce", f"onboarding-{kind}-start", case_scope(self.demo.case(), kind))

    def example(self, kind):
        view = self.demo.visible_state(kind)["checks"][kind]
        files = view["files"]
        checked = {
            "captureRef": files[0]["capture"],
            "checkedAt": "2026-11-26T23:30:00Z",
            "reason": "Fictional evidence and finding reviewed.",
            "reviewedAll": True,
            "outcome": CHECKS[kind]["clear"],
            "files": [
                {"page": file["page"], "itemId": file["id"], "version": file["version"]} for file in files
            ],
        }
        if kind == "ahpra":
            checked.update(
                copyAuthority=True,
                identityMatched=True,
                registrationCurrent=True,
                categoryMatches=True,
                qualificationsMatch=True,
                conditionsCompatible=True,
            )
        else:
            checked.update(
                query='"Fictional Clinician" DEMO',
                locale="en-AU",
                captureState="five-pages",
                shortfallReason="",
            )
        return checked

    def review(self, kind, details=None):
        return self.demo.submit(
            kind,
            f"onboarding-{kind}-review",
            case_scope(self.demo.case(), kind),
            self.example(kind) if details is None else details,
        )

    def exception(self):
        self.open("google")
        review = self.example("google")
        review["files"][-1]["version"] = "9.0"
        self.assertEqual(self.review("google", review)["status"], "Follow-up required")
        (row,) = self.demo.view()["exceptions"]
        return row

    def test_all_four_actions_and_current_workforce_status(self):
        actions = []
        for kind in CHECKS:
            actions.append(self.open(kind))
            actions.append(self.review(kind))
        rows = self.demo.target.rows("CaseRequests")
        self.assertEqual(
            [r["ActionCode"] for r in rows],
            [
                "onboarding-ahpra-start",
                "onboarding-ahpra-review",
                "onboarding-google-start",
                "onboarding-google-review",
            ],
        )
        self.assertEqual(
            [r["Author"]["Email"] for r in rows],
            [
                PERSONAS["workforce"][1],
                PERSONAS["ahpra"][1],
                PERSONAS["workforce"][1],
                PERSONAS["google"][1],
            ],
        )
        self.assertTrue(all(r["status"] == "Recorded" for r in actions))
        state = self.demo.view()
        self.assertEqual(state["status"], "Ready for workforce review")
        self.assertEqual([r["status"] for r in state["checks"].values()], ["Review recorded"] * 2)
        self.assertEqual(len({r["receiptId"] for r in state["checks"].values()}), 2)
        self.assertEqual(state["exceptions"], [])

    def test_one_operator_can_rehearse_with_separate_case_grants(self):
        folder = self.folder / "single-operator"
        folder.mkdir()
        operator = "operator@example.invalid"
        self.rehearse(folder, operator_email=operator)
        self.assertEqual(
            set(self.demo.visible_state("workforce")["access"]),
            {"workforce", "ahpra", "google", "custodian"},
        )

        exception = self.exception()
        closed = self.demo.close(
            "workforce", exception["id"], exception["version"], "Reconciled fictional PDF."
        )
        self.assertEqual(closed["status"], "Closed")
        self.assertEqual(self.demo.target.rows("Reviews")[0]["ResolvedBy"], operator)
        self.assertEqual(self.review("google")["status"], "Recorded")
        self.assertEqual(self.open("ahpra")["status"], "Recorded")
        self.assertEqual(self.review("ahpra")["status"], "Recorded")
        self.assertEqual(self.demo.view()["status"], "Ready for workforce review")

        receipts = self.demo.target.rows("ScreeningReceipts")
        self.assertEqual(self.review("ahpra")["status"], "Recorded")
        self.assertEqual(self.demo.target.rows("ScreeningReceipts"), receipts)
        self.demo.change_pdf("custodian", "ahpra")
        self.assertEqual(self.demo.view()["checks"]["ahpra"]["status"], "Evidence changed")
        self.assertEqual(
            self.demo.advance("custodian", "ahpra", case_scope(self.demo.case(), "ahpra"))["edition"], 2
        )
        self.assertEqual(self.demo.advance_log[-1]["actor"], operator)
        self.assertEqual(
            {row["Author"]["Email"] for row in self.demo.target.rows("CaseRequests")}, {operator}
        )
        self.assertEqual(
            {row["IntakeKey"] for row in self.demo.target.rows("CaseGrants")},
            {
                f"grant/{self.demo.case()['ID']}/{self.demo.role(duty)}/{operator}"
                for duty in ("workforce", *CHECKS)
            },
        )

    def test_roles_and_pdf_access_are_scoped(self):
        self.open("ahpra")
        with self.assertRaises(PermissionError):
            self.demo.visible_state("unassigned")
        with self.assertRaises(PermissionError):
            self.demo.submit("google", "onboarding-ahpra-review", case_scope(self.demo.case(), "ahpra"))
        self.assertEqual(set(self.demo.visible_state("google")["checks"]), {"google"})
        file = self.demo.visible_state("ahpra")["checks"]["ahpra"]["files"][0]
        with self.assertRaises(PermissionError):
            self.demo.pdf("google", file["id"], file["version"])
        self.assertTrue(self.demo.pdf("ahpra", file["id"], file["version"]).startswith(b"%PDF"))

    def test_missing_or_changed_input_is_held_before_request_creation(self):
        scope = case_scope(self.demo.case(), "ahpra")
        with self.assertRaisesRegex(HandoffError, "edition changed"):
            self.demo.submit("workforce", "onboarding-ahpra-start", scope | {"evidenceEdition": 2})
        with self.assertRaisesRegex(HandoffError, "required value"):
            self.demo.submit("ahpra", "onboarding-ahpra-review", scope, {})
        self.assertEqual(self.demo.target.rows("CaseRequests"), [])

    def test_open_exception_blocks_current_pair_and_readback_confirms_closure(self):
        item = self.exception()
        self.open("ahpra")
        self.review("ahpra")
        self.review("google")
        before = self.demo.view()
        self.assertEqual(before["status"], "Follow-up required")
        snapshot = self.demo.target.rows("Reviews")[0]["SourceSnapshot"]
        message = "Reconciled after reading the verified fictional version."
        self.demo.target.lose_merge_reply = "Reviews"
        closed = self.demo.close("workforce", item["id"], item["version"], message)
        (current,) = self.demo.target.versioned_rows("Reviews")
        self.assertEqual(closed["status"], "Closed")
        self.assertEqual(closed["version"], "2.0")
        self.assertEqual(current["SourceSnapshot"], snapshot)
        self.assertEqual(self.demo.target.http_writes, ['"1"'])
        request = self.demo.target.rows("CaseRequests")[-1]
        replay = self.demo.target.run(self.demo.closure_flow, request)
        self.assertEqual(replay["status"], "Succeeded")
        self.assertEqual(self.demo.target.http_writes, ['"1"'])
        self.assertEqual(self.demo.view()["status"], "Ready for workforce review")

    def test_policy_denial_keeps_the_same_exception_open(self):
        item = self.exception()
        self.demo.target.http_allowed = False
        before = self.demo.target.versioned_rows("Reviews")
        result = self.demo.close("workforce", item["id"], item["version"], "Fictional closure.")
        self.assertEqual(result["status"], "Closure unconfirmed")
        self.assertEqual(self.demo.target.versioned_rows("Reviews"), before)
        self.assertEqual(self.demo.target.http_writes, [])
        self.assertEqual(self.demo.target.rows("CaseRequests")[-1]["ActionCode"], "workforce-close")

    def test_stale_closure_and_unassigned_actor_cannot_submit(self):
        item = self.exception()
        with self.assertRaises(PermissionError):
            self.demo.close("google", item["id"], item["version"], "Fictional closure.")
        with self.assertRaisesRegex(HandoffError, "exception changed"):
            self.demo.close("workforce", item["id"], "2.0", "Fictional closure.")
        self.assertEqual(len(self.demo.target.rows("CaseRequests")), 2)
        self.assertEqual(self.demo.target.http_writes, [])

    def test_prior_edit_and_unversioned_request_both_leave_the_review_open(self):
        item = self.exception()
        target = self.demo.target
        before, = target.versioned_rows("Reviews")
        fields = closure_request(self.demo.case(), before, item["version"], "Fictional signed-off review.")
        self.assertEqual(fields["ExpectedSequence"], 1)
        request = self.demo.save_request("workforce", fields)
        target.staff_edit("Reviews", before["IntakeKey"], "Subsequent reviewer observation.")
        stale = target.run(self.demo.closure_flow, request)
        self.assertFalse(any(row.get("disposition") == "Closed" for row in stale["results"]))
        legacy = dict(fields)
        del legacy["ExpectedSequence"]
        run = target.run(self.demo.closure_flow, self.demo.save_request("workforce", legacy))
        self.assertEqual(run["status"], "Failed")
        saved, = target.versioned_rows("Reviews")
        self.assertEqual((saved["WorkState"], saved["{VersionNumber}"], saved["StaffNote"]),
                         ("open", "2.0", "Subsequent reviewer observation."))
        self.assertFalse(target.http_writes)
        self.assertEqual(self.demo.close("workforce", saved["ID"], "2.0", "Reviewed updated item.")["status"], "Closed")

    def test_conditional_closure_preserves_another_staff_edit(self):
        item = self.exception()
        target = self.demo.target
        (observed,) = target.rows("Reviews")
        target.before_http_write = lambda: target.staff_edit(
            "Reviews", observed["IntakeKey"], "Another fictional reviewer left a note."
        )
        result = self.demo.close("workforce", item["id"], item["version"], "Fictional closure.")
        (saved,) = target.versioned_rows("Reviews")
        self.assertEqual(result["status"], "Closure unconfirmed")
        self.assertEqual(saved["WorkState"], "open")
        self.assertEqual(saved["{VersionNumber}"], "2.0")
        self.assertEqual(saved["StaffNote"], "Another fictional reviewer left a note.")

    def test_case_custodian_advances_only_the_affected_evidence_edition(self):
        for kind in CHECKS:
            self.open(kind)
            self.review(kind)
        old_rows = self.demo.target.rows("ScreeningReceipts")
        prior = self.demo.view()
        self.demo.change_pdf("custodian", "ahpra")
        held = self.demo.view()
        self.assertEqual(held["status"], "Follow-up required")
        self.assertEqual(held["checks"]["ahpra"]["status"], "Evidence changed")
        self.assertEqual(held["checks"]["google"]["receiptId"], prior["checks"]["google"]["receiptId"])
        expected = held["checks"]["ahpra"]["scope"]
        with self.assertRaises(PermissionError):
            self.demo.advance("workforce", "ahpra", expected)
        result = self.demo.advance("custodian", "ahpra", expected)
        self.assertEqual(result["edition"], 2)
        self.assertEqual(self.demo.case()["OnboardingGoogleEdition"], 1)
        self.assertEqual(self.demo.target.rows("ScreeningReceipts"), old_rows)
        self.assertIsNone(self.demo.view()["checks"]["ahpra"]["taskId"])
        with self.assertRaisesRegex(HandoffError, "case edition changed"):
            self.demo.advance("custodian", "ahpra", expected)

    @unittest.skipUnless(CAPTURE, "The frozen SharePoint capture is a private qualification input.")
    def test_six_resources_are_mapped_from_the_frozen_readbacks(self):
        mapping = resource_map(Path(CAPTURE))
        resources = mapping["resources"]
        self.assertEqual(len(resources), 6)
        self.assertEqual(
            [key for key, record in resources.items() if record["id"] is None], ["receipts", "library"]
        )
        self.assertIn("ScreeningPayload", resources["requests"]["changes"])
        self.assertIn("OnboardingAhpraEdition", resources["cases"]["changes"])
        self.assertIn("OnboardingGoogleEdition", resources["cases"]["changes"])
        self.assertFalse(mapping["pilotSettingsTemplate"]["uniqueKeysVerified"])
        self.assertEqual(mapping["owners"], OWNERS)

    def test_walkthrough_receipt(self):
        item = self.exception()
        self.open("ahpra")
        self.review("ahpra")
        self.review("google")
        stages = {"currentPairWithException": self.demo.view()}
        reason = "Fictional version discrepancy reconciled."
        self.demo.target.http_allowed = False
        stages["blockedClosure"] = self.demo.close("workforce", item["id"], item["version"], reason)
        self.demo.target.http_allowed = True
        stages["allowedClosure"] = self.demo.close("workforce", item["id"], item["version"], reason)
        stages["currentPairAfterClosure"] = self.demo.view()
        self.demo.change_pdf("custodian", "ahpra")
        stages["changedPdf"] = self.demo.view()
        self.demo.advance("custodian", "ahpra", stages["changedPdf"]["checks"]["ahpra"]["scope"])
        stages["afterEditionAdvance"] = self.demo.view()
        self.assertEqual(stages["blockedClosure"]["status"], "Closure unconfirmed")
        self.assertEqual(stages["allowedClosure"]["status"], "Closed")
        self.assertEqual(stages["currentPairAfterClosure"]["status"], "Ready for workforce review")
        self.assertEqual(stages["changedPdf"]["checks"]["ahpra"]["status"], "Evidence changed")
        self.assertEqual(stages["afterEditionAdvance"]["status"], "Awaiting review")

        location = os.environ.get("JMO_ONBOARDING_STAFF_EXAMPLE")
        if location:
            root = Path(location)
            root.mkdir(mode=0o700)
            files = {}
            for (item_id, version), data in self.demo.target.pdf_bytes.items():
                name = f"fictional-pdf-{item_id}-v{version}.pdf"
                (root / name).write_bytes(data)
                files[name] = digest(data)
            save_json(
                root / "staff-walkthrough.json",
                {
                    "packages": self.demo.package_hashes,
                    "stages": stages,
                    "requests": self.demo.target.rows("CaseRequests"),
                    "closureETags": self.demo.target.http_writes,
                    "evidenceEditionChanges": self.demo.advance_log,
                    "files": files,
                    "nativeAcceptance": "Exact policy, staff identities, permissions and bindings pending",
                },
            )


if __name__ == "__main__":
    unittest.main()
