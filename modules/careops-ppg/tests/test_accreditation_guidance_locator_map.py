import tempfile
import unittest
from pathlib import Path

from scripts.build_accreditation_guidance_locator_map import (
    ACTION_RE,
    EXPECTED_ACTIONS_BY_STANDARD,
    NORMATIVE_CAPTURE_KEY,
    NORMATIVE_SHA256,
    parse_toc_locators,
    index_pinned_actions,
    write_new_output,
)


class AccreditationGuidanceLocatorMapTests(unittest.TestCase):
    @staticmethod
    def pinned_audit():
        actions = []
        for standard, count in EXPECTED_ACTIONS_BY_STANDARD.items():
            for number in range(1, count + 1):
                code = f"{standard}.{number:02d}"
                key = f"nsqhs-2-2021-{code}"
                actions.append({
                    "sourceNodeKey": key,
                    "targetRequirementKey": key,
                    "kind": "action",
                    "publisherCode": code,
                    "sourceSegmentSha256": "a" * 64,
                })
        return {
            "kind": "nsqhs_normative_source_audit",
            "edition": "nsqhs-2-2021",
            "source": {
                "PublicationKey": "acsqhc:nsqhs",
                "EditionKey": "edition:nsqhs-2-2021",
                "CaptureKey": NORMATIVE_CAPTURE_KEY,
                "sha256": NORMATIVE_SHA256,
            },
            "counts": {
                "pdfPages": 92,
                "standards": 8,
                "criteria": 29,
                "actionRecords": 151,
                "letteredSubclauseLeads": 336,
                "nestedListItems": 9,
                "nativeWrites": 0,
            },
            "actionCountByStandard": EXPECTED_ACTIONS_BY_STANDARD,
            "technicalReconciliationPassed": True,
            "normativeSegmentAccountingComplete": True,
            "independentSourceReviewComplete": True,
            "normativeTextCopied": False,
            "nativeWrites": 0,
            "issues": [],
            "sourceToRecord": actions,
            "recordToSource": {"actions": [
                {"RequirementKey": row["targetRequirementKey"],
                 "publisherCode": row["publisherCode"],
                 "sourceSegmentSha256": row["sourceSegmentSha256"]}
                for row in actions
            ]},
        }

    def test_pinned_complete_bidirectional_normative_actions_are_accepted(self):
        self.assertEqual(len(index_pinned_actions(self.pinned_audit())), 151)

    def test_wrong_source_identity_is_rejected(self):
        audit = self.pinned_audit()
        audit["source"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "pinned NSQHS"):
            index_pinned_actions(audit)

    def test_duplicate_normative_action_code_is_rejected(self):
        audit = self.pinned_audit()
        audit["sourceToRecord"][-1] = dict(audit["sourceToRecord"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate normative action code"):
            index_pinned_actions(audit)

    def test_forward_reverse_source_hash_mismatch_is_rejected(self):
        audit = self.pinned_audit()
        audit["recordToSource"]["actions"][0]["sourceSegmentSha256"] = "b" * 64
        with self.assertRaisesRegex(ValueError, "ledgers disagree"):
            index_pinned_actions(audit)

    def test_toc_locators_keep_page_and_printed_page(self):
        pages = ["Action 1.01 First action 7\n", "Action 1.02 Second action 8\n"]
        self.assertEqual(parse_toc_locators(pages, ACTION_RE), {
            "1.01": {"pdfPage": 1, "printedPage": 7},
            "1.02": {"pdfPage": 2, "printedPage": 8},
        })

    def test_duplicate_action_pointer_is_rejected_instead_of_collapsed(self):
        pages = ["Action 1.01 First action 7\n", "Action 1.01 Repeated action 9\n"]
        with self.assertRaisesRegex(ValueError, "Duplicate action-code pointer.*1.01"):
            parse_toc_locators(pages, ACTION_RE)

    def test_output_creation_preserves_existing_reviewed_file(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "map.json"
            output.write_text("reviewed\n", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                write_new_output(output, "rebuilt\n")
            self.assertEqual(output.read_text(encoding="utf-8"), "reviewed\n")


if __name__ == "__main__":
    unittest.main()
