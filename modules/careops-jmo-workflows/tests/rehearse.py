"""Pack the existing solution and retain the fictional replay evidence from that exact ZIP."""

import argparse
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from importlib.metadata import version
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch
from uuid import NAMESPACE_URL, uuid5

from intake.solution import ROOT, VERSION, build, digest, save
from intake.target import RESOURCES, settings_for
from tests.flow_fixture import fixtures
from tests.test_casework import EVIDENCE_DOCUMENTS, evidence_bytes


def verify_scenario(folder, name):
    path = folder / (name + ".sqlite")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        rows = list(db.execute("SELECT id,list,key,data FROM items ORDER BY id"))
    by_list = Counter(row[1] for row in rows)
    [application] = [json.loads(data) | {"id": i} for i, table, _, data in rows if table == "Applications"]
    attempts = json.loads((folder / (name + ".json")).read_bytes())
    assert all([r["applicationId"] for r in attempt] == [application["id"]] for attempt in attempts)
    assert len(attempts) >= 2
    batches = [key for _, table, key, _ in rows if table == "Batches" and key.startswith("batch/")]
    revisions = [key for _, table, key, _ in rows if table == "Batches" and "/revision/" in key]
    projections = [json.loads(data) for _, table, _, data in rows if table == "CampaignRecords"]
    campaign = None
    if projections:
        [current] = projections
        assert (
            current["ApplicationId"] == application["id"]
            and current["CanonicalKey"] == application["IntakeKey"]
        )
        assert current["CurrentReceipt"] in revisions
        preference_view = json.loads(current["CurrentPreferences"])
        campaign = {
            "sourceKey": current["IntakeKey"],
            "canonicalKey": current["CanonicalKey"],
            "currentRevision": current["CurrentRevision"],
            "state": current["CampaignState"],
            "currentReceipt": current["CurrentReceipt"],
            "preferences": preference_view,
        }
        if campaign["state"] == "withdrawn":
            assert not preference_view
        expected_terms = {
            "campaign-handoff": ["term-1", "term-2"],
            "campaign-correction": ["term-2"],
            "campaign-revisions": [],
            "confirmed-match": [],
            "campaign-first-match": ["term-1", "term-2"],
            "concurrent-match": ["term-1", "term-2"],
        }
        assert [p["term"] for p in preference_view] == expected_terms[name]
    supervision = []
    for _, table, _, data in rows:
        row = json.loads(data)
        if table in ("Preferences", "SupervisorTasks"):
            assert row["ApplicationId"] == application["id"]
        if table == "SupervisorTasks":
            assert "worker@example.invalid" not in data
            current_request = not row.get("CampaignKey") or (
                campaign
                and campaign["state"] == "active"
                and row["CampaignKey"] == campaign["sourceKey"]
                and row["CampaignRevision"] == campaign["currentRevision"]
            )
            if application["RecordState"] == "Open" and current_request:
                supervision.append(
                    {k: row[k] for k in ("CaseReference", "Service", "Term", "NextStep")}
                    | {"source": "Campaign" if row.get("CampaignKey") else "Forms"}
                )
    if name == "campaign-handoff":
        assert len(batches) == len(revisions) == 1 and by_list["Preferences"] == 2
    if name == "changed-answers":
        assert by_list["Reviews"] == 1
    if name == "confirmed-match":
        assert by_list["ConfirmedMatches"] == 1 and campaign["state"] == "withdrawn"
        assert (
            application["RecordState"] == "Open"
            and len(supervision) == 1
            and supervision[0]["source"] == "Forms"
        )
    if name == "campaign-revisions":
        assert campaign["currentRevision"] == 3 and not supervision
        assert application["StaffNote"] == "keep interview note"
    if name == "campaign-correction":
        assert [s["Term"] for s in supervision] == ["term-2"]
    return {
        "attempts": attempts,
        "counts": dict(by_list),
        "batchFiles": len(batches),
        "revisionReceipts": len(revisions),
        "applicationIds": [application["id"]],
        "applicationKey": application["IntakeKey"],
        "caseReference": application["CaseReference"],
        "caseState": application["RecordState"],
        "campaign": campaign,
        "effectiveSupervision": supervision,
        "database": path.name,
        "databaseSha256": digest(path.read_bytes()),
    }


def verify_casework(folder, name):
    """Read the saved database independently of the run adapter."""
    path = folder / f"{name}.sqlite"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        tables = {}
        for item_id, table, payload in db.execute(
            "SELECT id,list,data FROM items WHERE list IN ('Applications','Reviews','CaseEvents','CampaignRecords') ORDER BY id"
        ):
            tables.setdefault(table, []).append(json.loads(payload) | {"ID": item_id})
    applications = {item["ID"]: item["CaseReference"] for item in tables["Applications"]}
    attempts = json.loads((folder / f"{name}.json").read_bytes())
    for attempt in attempts:
        for outcome in attempt:
            assert applications[outcome["applicationId"]] == outcome["caseReference"]
    events = tables.get("CaseEvents", [])
    reviews = tables.get("Reviews", [])
    campaign = tables.get("CampaignRecords", [])
    if name == "worker-correction":
        [review] = reviews
        assert review["WorkType"] == "worker-correction" and review["WorkState"] == "open"
        assert len(applications) == 1 and review["ApplicationId"] in applications
    elif name == "supervisor-response":
        assert [e["State"] for e in events] == ["returned", "confirmed"]
        assert events[1]["PreviousEventId"] == events[0]["ID"]
        assert len(reviews) == 1 and reviews[0]["WorkType"] == "supervisor-return"
    elif name == "manager-and-delegate":
        by_id = {e["ID"]: e for e in events}
        decision = [e for e in events if e.get("Stream", "").startswith("decision/")]
        assert [(e["State"], e["EvidenceEdition"]) for e in decision] == [
            ("recommended", "pack-1"),
            ("returned", "pack-1"),
            ("recommended", "pack-2"),
            ("approved", "pack-2"),
        ]
        for previous, current in pairwise(decision):
            assert current["PreviousEventId"] == previous["ID"]
        for e in decision:
            registration = by_id[e["EvidenceReceiptId"]]
            saved = folder / "case-evidence" / (e["EvidenceEdition"] + ".json")
            assert e["EvidenceHash"] == digest(saved.read_bytes())
            assert all(
                e[k] == registration[k]
                for k in (
                    "EvidenceHash",
                    "EvidenceEdition",
                    "EvidenceRef",
                    "Service",
                    "Term",
                    "ApplicationId",
                )
            )
        assert decision[-1]["AuthorityRef"] == "fixture-delegate"
        assert decision[1]["Reason"] and reviews[0]["WorkType"] == "delegate-return"
    elif name == "late-match-disposition":
        assert len(applications) == 2 and [e["State"] for e in events] == ["acknowledged", "match-recorded"]
        assert events[1]["ApplicationId"] != events[1]["RelatedCaseId"]
        assert (
            events[1]["RelatedCaseId"] in applications
            and campaign[0]["ApplicationId"] == events[1]["RelatedCaseId"]
        )
    elif name == "reopening-authority":
        [authority] = events
        [record] = campaign
        assert authority["State"] == "reopening-authorised" and authority["RequestedRevision"] == 3
        assert (
            authority["CampaignRevision"] == record["CurrentRevision"] == 2
            and record["CampaignState"] == "withdrawn"
        )
    return {
        "database": path.name,
        "databaseSha256": digest(path.read_bytes()),
        "applicationReferences": applications,
        "attempts": attempts,
        "events": [{k: v for k, v in e.items() if k not in ("SourceSnapshot", "Title")} for e in events],
        "workQueue": [
            {
                k: r[k]
                for k in ("ID", "ApplicationId", "CaseReference", "WorkType", "WorkState", "NextStep")
                if k in r
            }
            for r in reviews
        ],
    }


RECRUITMENT_CASES = {
    "eligibility-kit": {
        "eligibility": "cleared",
        "kit": "acknowledged",
        "briefing": "delivered",
        "guidance": "delivered",
        "acknowledgement": "delivered",
    },
    "offer-onboarding": {
        "offer": "accepted",
        "checklist": "signed",
        "contract": "completed",
        "orientation": "completed",
        "access": "completed",
        "managerhandoff": "confirmed",
    },
    "panel-references": {"coi": "recused", "reference": "received"},
    "interview-questions": {"interview": "delivered", "questions": "delivered", "panelinvite": "confirmed"},
    "outcome-recovery": {"outcome": "delivered"},
    "placement-allocation": {"allocation": "accepted"},
}


def verify_recruitment(folder, name, states):
    path = folder / (name + ".sqlite")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as database:
        assert database.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        [application] = database.execute("SELECT id FROM items WHERE list='Applications'").fetchall()
        events = {
            identifier: json.loads(fields)
            for identifier, fields in database.execute(
                "SELECT id,data FROM items WHERE list='CaseEvents' ORDER BY id"
            )
        }
        selected = [r for r in events.values() if r.get("Purpose") and r.get("Stream")]
        for r in selected:
            assert r["ApplicationId"] == application[0]
            proof = events[r["EvidenceReceiptId"]]
            assert proof["State"] == "evidence-registered" and proof["ApplicationId"] == application[0]
            assert (
                proof["EvidenceHash"]
                == r["EvidenceHash"]
                == digest((folder / "case-evidence" / (r["EvidenceEdition"] + ".json")).read_bytes())
            )
            if r["Sequence"] > 1:
                prior = events[r["PreviousEventId"]]
                assert prior["Stream"] == r["Stream"] and prior["Sequence"] + 1 == r["Sequence"]
        for purpose, end in states.items():
            assert [r for r in selected if r["Purpose"] == purpose][-1]["State"] == end
        if name == "eligibility-kit":
            assert database.execute("SELECT count(*) FROM folders").fetchone() == (1,)
        if name == "panel-references":
            assert {r["WorkSlot"] for r in selected if r["State"] == "received"} == {"first", "second"}
        if name == "outcome-recovery":
            assert [r["State"] for r in selected].count("delivered") == 1
        if name == "placement-allocation":
            [reserved] = [
                r
                for r in events.values()
                if r.get("State") == "reserved" and r.get("ApplicationId") == application[0]
            ]
            assert reserved["SubjectKey"].startswith("work/")
    return {
        "database": path.name,
        "databaseSha256": digest(path.read_bytes()),
        "applicationId": application[0],
        "verifiedEvents": len(selected),
        "finalStates": states,
    }


def rehearse(output, pac):
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Choose a new directory to preserve {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".jmo-rehearsal-") as tmp:
        stage = Path(tmp) / "release"
        package = build(stage, pac)
        folder = stage / "fictional"
        folder.mkdir()
        files = folder / "case-evidence"
        files.mkdir()
        for edition in EVIDENCE_DOCUMENTS:
            (files / (edition + ".json")).write_bytes(evidence_bytes(edition))
        template = json.loads((stage / "deployment-settings.template.json").read_bytes())
        for label, profile in fixtures().items():
            target = {
                "site": profile["site"],
                "profile": {k: v for k, v in profile.items() if k not in ("site", "batch")},
                "resources": {
                    name: str(uuid5(NAMESPACE_URL, profile["site"] + "/" + name)) for name in RESOURCES
                },
            }
            settings, registration = settings_for(target, template)
            save(
                folder / f"target-{label}.json",
                {"target": target, "deploymentSettings": settings, "sourceBindingRow": registration},
            )
        with patch.dict(os.environ, JMO_TEST_ZIP=str(package), JMO_REHEARSAL_EVIDENCE=str(folder)):
            suite = unittest.defaultTestLoader.loadTestsFromNames(
                ("tests.test_intake", "tests.test_casework", "tests.test_recruitment")
            )
            with (folder / "tests.txt").open("w") as log:
                result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
        if not result.wasSuccessful() or result.testsRun < 1 or result.skipped:
            raise RuntimeError((folder / "tests.txt").read_text())
        cases = {
            name: verify_scenario(folder, name)
            for name in (
                "forms-replay",
                "changed-answers",
                "concurrent",
                "campaign-handoff",
                "campaign-correction",
                "campaign-revisions",
                "confirmed-match",
                "campaign-first-match",
                "concurrent-match",
            )
        }
        staff_cases = {
            name: verify_casework(folder, name)
            for name in (
                "worker-correction",
                "supervisor-response",
                "manager-and-delegate",
                "late-match-disposition",
                "reopening-authority",
            )
        }
        pac_help = subprocess.run([pac, "help"], text=True, capture_output=True, check=True).stdout
        pac_version = (
            next(line for line in pac_help.splitlines() if line.startswith("Version:"))
            .split(":", 1)[1]
            .strip()
        )
        code = (
            sorted((ROOT / "intake").glob("*.py"))
            + sorted((ROOT / "tests").glob("*.py"))
            + [ROOT / "tests/fictional.json", ROOT / "tests/requirements.txt"]
        )
        save(
            folder / "readback.json",
            {
                "kind": "Fictional local execution of the saved Power Automate definitions",
                "at": datetime.now(UTC).isoformat(),
                "solution": "JMORecruitmentBootstrap",
                "version": VERSION,
                "package": package.name,
                "packageSha256": digest(package.read_bytes()),
                "runtime": {
                    "python": platform.python_version(),
                    "sqlite": sqlite3.sqlite_version,
                    "pac": pac_version,
                    "fastjsonschema": version("fastjsonschema"),
                },
                "tests": {
                    "passed": result.testsRun,
                    "failed": len(result.failures),
                    "errors": len(result.errors),
                    "skipped": len(result.skipped),
                },
                "scenarios": cases,
                "casework": staff_cases,
                "recruitment": {
                    name: verify_recruitment(folder, name, states)
                    for name, states in RECRUITMENT_CASES.items()
                },
                "sourceSha256": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in code},
                "method": "Run the intake, case and recruitment definitions from the PAC ZIP with local connector fixtures. Open each SQLite snapshot read-only to verify item IDs, counts and relationships.",
                "tenantRun": False,
                "humanUsabilityMeasured": False,
            },
        )
        stage.rename(output)
    return output / "fictional/readback.json"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New directory that holds the local package and fictional evidence.",
    )
    parser.add_argument("--pac", default=shutil.which("pac") or str(Path.home() / ".dotnet/tools/pac"))
    args = parser.parse_args()
    print(rehearse(args.output, args.pac))
