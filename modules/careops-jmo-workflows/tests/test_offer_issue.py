"""Offline tests for T21 offer clauses, template/clause binding, controlled issue, and reply reconciliation."""

import unittest

from intake.offer_issue import prepare_offer_draft, reconcile_offer_reply, record_controlled_issue


def _case():
    return {"caseReference": "JMO-T21-001", "decisionRef": "DEC-2026-001"}


class OfferIssueTests(unittest.TestCase):
    def test_draft_generation_binds_case_and_template_clause_editions(self):
        draft = prepare_offer_draft(
            _case(),
            template_edition="tpl-ed-3",
            clause_edition="cls-ed-2",
            required_clauses=["base-salary", "supervision-term"],
            optional_clauses=["relocation-allowance"],
        )
        self.assertEqual(draft["status"], "draft")
        self.assertEqual(draft["route"], "sharepoint-structured")
        self.assertEqual(draft["draftKey"], "offer/JMO-T21-001/tpl-ed-3/cls-ed-2")

    def test_missing_entitlement_falls_back_to_manual_word_route(self):
        draft = prepare_offer_draft(
            _case(),
            template_edition="tpl-ed-3",
            clause_edition="cls-ed-2",
            required_clauses=["base-salary"],
            entitlement_ok=False,
        )
        self.assertEqual(draft["route"], "manual-word-fallback")
        self.assertIsNotNone(draft["fallbackReason"])

    def test_email_issue_requires_express_user_approval(self):
        draft = prepare_offer_draft(
            _case(),
            template_edition="tpl-ed-3",
            clause_edition="cls-ed-2",
            required_clauses=["base-salary"],
        )
        with self.assertRaises(PermissionError):
            record_controlled_issue(
                draft,
                issuer="hr-issuer@example.invalid",
                approved_recipients=["candidate@example.invalid"],
                provider_route="email",
                user_email_approval=False,
            )

    def test_docusign_issue_holds_when_provider_receipt_missing(self):
        draft = prepare_offer_draft(
            _case(),
            template_edition="tpl-ed-3",
            clause_edition="cls-ed-2",
            required_clauses=["base-salary"],
        )
        result = record_controlled_issue(
            draft,
            issuer="hr-issuer@example.invalid",
            approved_recipients=["candidate@example.invalid"],
            provider_route="docusign",
            provider_receipt_id=None,
        )
        self.assertEqual(result["status"], "held")

    def test_duplicate_signed_replies_reconcile_to_single_accepted_outcome(self):
        draft = prepare_offer_draft(
            _case(),
            template_edition="tpl-ed-3",
            clause_edition="cls-ed-2",
            required_clauses=["base-salary"],
        )
        issued = record_controlled_issue(
            draft,
            issuer="hr-issuer@example.invalid",
            approved_recipients=["candidate@example.invalid"],
            provider_route="docusign",
            provider_receipt_id="ENV-T21-001",
        )
        reply = {
            "providerReceiptId": "ENV-T21-001",
            "draftKey": draft["draftKey"],
            "outcome": "signed",
            "signedHash": "abc123",
        }
        reconciled = reconcile_offer_reply(issued, [reply, dict(reply)])
        self.assertEqual(reconciled["status"], "reconciled")
        self.assertEqual(reconciled["duplicates"], 1)
        self.assertEqual(reconciled["conflicts"], [])

    def test_conflicting_or_missing_reply_is_held_or_pending(self):
        draft = prepare_offer_draft(
            _case(),
            template_edition="tpl-ed-3",
            clause_edition="cls-ed-2",
            required_clauses=["base-salary"],
        )
        issued = record_controlled_issue(
            draft,
            issuer="hr-issuer@example.invalid",
            approved_recipients=["candidate@example.invalid"],
            provider_route="manual-word-fallback",
        )
        self.assertEqual(reconcile_offer_reply(issued, [])["status"], "pending")
        bad = reconcile_offer_reply(
            issued,
            [{"providerReceiptId": "WRONG-ID", "draftKey": draft["draftKey"], "outcome": "signed", "signedHash": "x"}],
        )
        self.assertEqual(bad["status"], "held")
        self.assertEqual(len(bad["conflicts"]), 1)


if __name__ == "__main__":
    unittest.main()
