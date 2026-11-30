"""Build an action-code-only locator map for retained NSQHS guidance PDFs.

The output contains no source prose. Code matches are navigation aids and do
not assert edition equivalence, applicability, mandatory evidence, or sufficiency.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


ACTION_RE = re.compile(r"Action\s+(\d+)\.(\d+)\s+.*?\s+(\d{1,3})\s*$")
ADDENDUM_ACTION_RE = re.compile(r"Action\s+(\d+)\.(\d+)\s+(\d{1,3})\s*$")
NORMATIVE_EDITION_KEY = "edition:nsqhs-2-2021"
NORMATIVE_CAPTURE_KEY = "capture:f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97"
NORMATIVE_SHA256 = "f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97"
EXPECTED_ACTIONS_BY_STANDARD = {"1": 33, "2": 14, "3": 19, "4": 15,
                                "5": 36, "6": 11, "7": 10, "8": 13}


def action_code(standard: str, action: str) -> str:
    return f"{int(standard)}.{int(action):02d}"


def toc_locators(pdf: Path, page_count: int, pattern: re.Pattern[str]) -> dict[str, dict[str, int]]:
    result = subprocess.run(
        ["pdftotext", "-layout", "-f", "1", "-l", str(page_count), str(pdf), "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    return parse_toc_locators(result.stdout.split("\f"), pattern)


def parse_toc_locators(page_texts: list[str], pattern: re.Pattern[str]) -> dict[str, dict[str, int]]:
    """Parse one locator per action code; reject duplicate source rows."""
    locators: dict[str, dict[str, int]] = {}
    for pdf_page, page_text in enumerate(page_texts, start=1):
        for line in page_text.splitlines():
            match = pattern.search(line)
            if match:
                code = action_code(match.group(1), match.group(2))
                if code in locators:
                    raise ValueError(f"Duplicate action-code pointer in guidance TOC: {code}")
                locators[code] = {"pdfPage": pdf_page, "printedPage": int(match.group(3))}
    return locators


def write_new_output(path: Path, payload: str) -> None:
    """Create a new build artifact without replacing a reviewed output."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload)


def index_pinned_actions(audit: dict) -> dict[str, dict]:
    """Accept only a complete bidirectional audit of the pinned NSQHS edition."""
    source = audit.get("source", {})
    if (audit.get("kind") != "nsqhs_normative_source_audit"
            or audit.get("edition") != "nsqhs-2-2021"
            or source.get("PublicationKey") != "acsqhc:nsqhs"
            or source.get("EditionKey") != NORMATIVE_EDITION_KEY
            or source.get("CaptureKey") != NORMATIVE_CAPTURE_KEY
            or source.get("sha256") != NORMATIVE_SHA256):
        raise ValueError("Normative audit does not match the pinned NSQHS May 2021 source")
    counts = audit.get("counts", {})
    if (counts.get("pdfPages") != 92 or counts.get("standards") != 8
            or counts.get("criteria") != 29 or counts.get("actionRecords") != 151
            or counts.get("letteredSubclauseLeads") != 336
            or counts.get("nestedListItems") != 9 or counts.get("nativeWrites") != 0
            or audit.get("technicalReconciliationPassed") is not True
            or audit.get("normativeSegmentAccountingComplete") is not True
            or audit.get("independentSourceReviewComplete") is not True
            or audit.get("normativeTextCopied") is not False
            or audit.get("nativeWrites") != 0 or audit.get("issues") != []):
        raise ValueError("Normative audit is incomplete, inconsistent, or contains source prose")

    source_rows = [row for row in audit.get("sourceToRecord", []) if row.get("kind") == "action"]
    reverse_rows = audit.get("recordToSource", {}).get("actions", [])
    if len(source_rows) != 151 or len(reverse_rows) != 151:
        raise ValueError("Normative audit must have 151 forward and reverse action rows")
    actions: dict[str, dict] = {}
    reverse: dict[str, tuple[str, str]] = {}
    for row in source_rows:
        code = row.get("publisherCode")
        key = row.get("targetRequirementKey")
        if not isinstance(code, str) or not re.fullmatch(r"[1-8]\.\d{2}", code):
            raise ValueError("Normative action has an invalid publisher code")
        if key != row.get("sourceNodeKey") or key != f"nsqhs-2-2021-{code}":
            raise ValueError(f"Normative action key/code mismatch for {code}")
        if code in actions:
            raise ValueError(f"Duplicate normative action code: {code}")
        actions[code] = row
    actual_counts = {standard: sum(code.startswith(standard + ".") for code in actions)
                     for standard in EXPECTED_ACTIONS_BY_STANDARD}
    expected_codes = {f"{standard}.{number:02d}"
                      for standard, count in EXPECTED_ACTIONS_BY_STANDARD.items()
                      for number in range(1, count + 1)}
    if (audit.get("actionCountByStandard") != EXPECTED_ACTIONS_BY_STANDARD
            or actual_counts != EXPECTED_ACTIONS_BY_STANDARD
            or set(actions) != expected_codes):
        raise ValueError("Normative action code set/counts do not match the pinned edition")
    for row in reverse_rows:
        code = row.get("publisherCode")
        key = row.get("RequirementKey")
        segment_hash = row.get("sourceSegmentSha256")
        if code in reverse:
            raise ValueError(f"Duplicate reverse normative action code: {code}")
        reverse[code] = (key, segment_hash)
    expected_reverse = {code: (row["targetRequirementKey"], row.get("sourceSegmentSha256"))
                        for code, row in actions.items()}
    if reverse != expected_reverse:
        raise ValueError("Forward and reverse normative action ledgers disagree")
    return actions


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--normative-audit", type=Path, required=True)
    parser.add_argument("--workbook-pdf", type=Path, required=True)
    parser.add_argument("--addendum-pdf", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    audit = json.loads(args.normative_audit.read_text(encoding="utf-8"))
    actions = index_pinned_actions(audit)
    workbook = toc_locators(args.workbook_pdf, 20, ACTION_RE)
    addendum = toc_locators(args.addendum_pdf, 4, ADDENDUM_ACTION_RE)
    if len(workbook) != 148:
        raise SystemExit(f"Expected 148 workbook action-code pointers; found {len(workbook)}")
    if len(addendum) != 19:
        raise SystemExit(f"Expected 19 addendum action-code pointers; found {len(addendum)}")
    if set(workbook) - set(actions) or set(addendum) - set(actions):
        raise SystemExit("A guidance code is not present in the pinned normative action index")

    items = []
    for code, row in sorted(actions.items(), key=lambda pair: tuple(map(int, pair[0].split(".")))):
        guidance = []
        if code in workbook:
            guidance.append(
                {
                    "publicationKey": "acsqhc:nsqhs:accreditation-workbook",
                    "captureKey": "capture:acsqhc:nsqhs:accreditation-workbook:4efd1de5886a7ecff0d05aee",
                    "captureSha256": "4efd1de5886a7ecff0d05aeeeadaa4bb23a2b59a33c9e79bda0dffdda615e422",
                    "nativeVersionLabel": "1.0",
                    "publisherEditionAssertion": None,
                    "locator": workbook[code],
                    "relation": "same-action-code-only",
                }
            )
        if code in addendum:
            guidance.append(
                {
                    "publicationKey": "acsqhc:nsqhs:workbook-addendum",
                    "captureKey": "capture:acsqhc:nsqhs:workbook-addendum:16a6d9ea4887c0ee7e5ee226",
                    "captureSha256": "16a6d9ea4887c0ee7e5ee22686f90d31065fb1930f4fcf5636e744074e903806",
                    "nativeVersionLabel": "1.0",
                    "publisherEditionAssertion": "PDF title states Infection Prevention and Control Standard (2021); landing page reports an April 2026 update to the 2025 addendum",
                    "locator": addendum[code],
                    "relation": "same-action-code-only",
                }
            )
        items.append(
            {
                "requirementKey": row["targetRequirementKey"],
                "publisherCode": code,
                "normativeEditionKey": "edition:nsqhs-2-2021",
                "normativeCaptureKey": audit["source"]["CaptureKey"],
                "normativeLocator": row["locator"],
                "officialGuidanceReferences": guidance,
                "guidanceLocatorStatus": "code-match-only" if guidance else "no-action-code-pointer-in-retained-guidance-captures",
            }
        )

    covered = sum(bool(item["officialGuidanceReferences"]) for item in items)
    output = {
        "contractVersion": 1,
        "kind": "nsqhs_official_guidance_action_locator_map",
        "sourceCaptureDate": "2026-10-26",
        "nativeIdentityReceipt": ".local/accreditation-guidance-native-20261026/",
        "normativeSource": {
            "editionKey": "edition:nsqhs-2-2021",
            "captureKey": audit["source"]["CaptureKey"],
            "sha256": audit["source"]["sha256"],
            "actionCount": len(actions),
        },
        "guidanceSources": {
            "workbook": {
                "publicationKey": "acsqhc:nsqhs:accreditation-workbook",
                "captureKey": "capture:acsqhc:nsqhs:accreditation-workbook:4efd1de5886a7ecff0d05aee",
                "sha256": "4efd1de5886a7ecff0d05aeeeadaa4bb23a2b59a33c9e79bda0dffdda615e422",
                "nativeVersionLabel": "1.0",
                "editionKey": None,
                "publisherDateAssertion": "November 2017",
                "codePointerCount": len(workbook),
            },
            "infectionPreventionAddendum": {
                "publicationKey": "acsqhc:nsqhs:workbook-addendum",
                "captureKey": "capture:acsqhc:nsqhs:workbook-addendum:16a6d9ea4887c0ee7e5ee226",
                "sha256": "16a6d9ea4887c0ee7e5ee22686f90d31065fb1930f4fcf5636e744074e903806",
                "nativeVersionLabel": "1.0",
                "editionKey": None,
                "publisherDateAssertion": "Captured PDF states December 2025; landing page reports an update on 22 April 2026",
                "codePointerCount": len(addendum),
            },
        },
        "counts": {
            "actionNodes": len(items),
            "actionsWithOneOrMoreGuidanceCodePointers": covered,
            "actionsWithoutActionCodePointer": len(items) - covered,
            "workbookPointers": len(workbook),
            "addendumPointers": len(addendum),
        },
        "interpretation": {
            "matchBasis": "publisher action code and source locator only",
            "editionEquivalenceAsserted": False,
            "publisherObligation": False,
            "mandatoryEvidenceInferred": False,
            "applicabilityOrSufficiencyJudged": False,
            "sourceTextCopied": False,
            "unmatchedActionCodes": [item["publisherCode"] for item in items if not item["officialGuidanceReferences"]],
            "rightsNote": "Contains source identities, codes, hashes and locators only; retained PDFs remain the authoritative text."
        },
        "items": items,
    }
    write_new_output(args.output, json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "counts": output["counts"], "unmatchedActionCodes": output["interpretation"]["unmatchedActionCodes"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
