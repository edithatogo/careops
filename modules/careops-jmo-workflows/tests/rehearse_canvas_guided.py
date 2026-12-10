"""Evaluate saved staff Canvas formulas with PAC's offline Power Fx interpreter."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from canvas import screening_form as form
from canvas import workforce
from canvas.forms import quoted
from clinician_onboarding.contracts import CHECKS

from .test_clinician_onboarding import SharePointFixture, definition


def rule_map(app):
    result = {}

    def collect(control):
        rules = control.get("Rules", [])
        result[control["Name"]] = {
            rule["Property"]: rule.get("InvariantScript", "") for rule in rules
        }
        for child in control.get("Children", []):
            collect(child)

    with ZipFile(app) as archive:
        for name in archive.namelist():
            normalized = name.replace("\\", "/")
            if normalized.startswith("Controls/") and normalized[9:-5].isdigit():
                collect(json.loads(archive.read(name))["TopParent"])
    return result


def context(state, expression):
    return (
        "With({"
        + ", ".join(f"{name}: {formula}" for name, formula in state.items())
        + "}, "
        + expression
        + ")"
    )


def input_field(value):
    return "{Text:" + quoted(value) + "}"


def examples(rules):
    expressions = {}
    expected = {}

    def add(key, expression, want):
        expressions[key] = expression
        expected[key] = want

    evidence = rules["EvidenceNext"]["OnSelect"]
    for formula in (form.pdf_input_rows(), form.pdf_issue(), form.FILE_TABLE):
        assert formula in evidence
    for name, control, formula in (
        ("review", "SaveReview", form.finding_issue()),
        ("google", "GoogleNext", form.google_issue()),
    ):
        assert formula in rules[control]["OnSelect"], name
    for kind in CHECKS:
        assert form.payload(kind) in rules["SaveReview"]["OnSelect"]
    assert form.payload("ahpra", start=True) in rules["SaveStart"]["OnSelect"]

    def pdf_case(key, kind, entries, want, *, capture="CAP-003", return_rows=False):
        fields = {
            "CaptureReference": input_field(capture),
            "ScreeningKind": quoted(kind),
        }
        for i in range(1, 6):
            item, version = entries.get(i, ("", ""))
            fields[f"Pdf{i}Id"] = input_field(item)
            fields[f"Pdf{i}Version"] = input_field(version)
        result = (
            f"JSON({form.FILE_TABLE}, JSONFormat.Compact)"
            if return_rows
            else form.pdf_issue()
        )
        add(
            key,
            context(fields, context({"filled": form.pdf_input_rows()}, result)),
            want,
        )

    pdf_case(
        "invalid_capture",
        "ahpra",
        {},
        "Enter a capture reference using letters, numbers or hyphens.",
        capture="a/b",
    )
    invalid = "Enter a positive item ID and a saved version such as 1.0 for each PDF."
    pdf_case("unpaired_version", "ahpra", {1: ("", "1.0")}, invalid)
    pdf_case("malformed_version", "google", {2: ("23", "1")}, invalid)
    pdf_case(
        "duplicate_id",
        "google",
        {1: ("21", "1.0"), 5: ("21", "2.0")},
        "Each saved PDF needs a different item ID.",
    )
    pdf_case(
        "oversized_id", "ahpra", {1: ("2147483648", "1.0")}, "One item ID is too large."
    )
    inputs = {i: (str(i), "1.0") for i in range(1, 6)}
    pdf_case("valid_ahpra", "ahpra", inputs, "")
    pdf_case("valid_google", "google", inputs, "")
    pdf_case(
        "only_first_ahpra_pdf",
        "ahpra",
        inputs,
        [{"page": 1, "itemId": 1, "version": "1.0"}],
        return_rows=True,
    )
    pdf_case(
        "five_file_refs",
        "google",
        inputs,
        [{"page": i, "itemId": i, "version": "1.0"} for i in inputs],
        return_rows=True,
    )

    def review_state(kind, pages, state="five-pages", reason=""):
        files = (
            "Table("
            + ",".join(f'{{page:{n},itemId:{n},version:"1.0"}}' for n in pages)
            + ")"
        )
        if not pages:
            files = 'Filter(Table({page:1,itemId:1,version:"1.0"}), false)'
        return {
            "ScreeningRole": '"demo-medical-role"',
            "ScreeningClaims": "1",
            "ScreeningEdition": "1",
            "ScreeningKind": quoted(kind),
            "CaptureReference": input_field("DEMO-" + kind),
            "ReviewPdfs": files,
            "ReviewOutcome": quoted(CHECKS[kind]["clear"]),
            "ReviewAllPages": "true",
            "ReviewReason": input_field("Fictional review"),
            "SearchQuery": input_field("Fictional applicant"),
            "SearchLocale": input_field("Australia"),
            "CaptureState": quoted(state),
            "Shortfall": input_field(reason),
            **{form.flag(name): "true" for name, _ in form.AHPRA},
        }

    for kind, pages in (("ahpra", [1]), ("google", list(range(1, 6)))):
        state = review_state(kind, pages)
        add("finding_" + kind, context(state, form.finding_issue()), "")
        add("payload_" + kind, context(state, form.payload(kind)), "payload")
        add(
            "start_" + kind,
            context(state, form.payload(kind, start=True)),
            {"roleRef": "demo-medical-role", "claimsEdition": 1, "evidenceEdition": 1},
        )
    for key, changes, msg in (
        (
            "incomplete_identity",
            {"ReviewIdentityMatched": "false"},
            "Verification needs one reviewed PDF and all six confirmations.",
        ),
        (
            "copy_refused",
            {"ReviewCopyAuthority": "false"},
            "Remove the PDF or confirm copy authority.",
        ),
        (
            "not_all_read",
            {"ReviewAllPages": "false"},
            "Verification needs one reviewed PDF and all six confirmations.",
        ),
    ):
        add(
            key,
            context(review_state("ahpra", [1]) | changes, form.finding_issue()),
            msg,
        )
    for key, pages, state, short, msg in (
        ("natural_end", [1, 2], "natural-end", "No further results.", ""),
        (
            "gapped_end",
            [1, 3],
            "natural-end",
            "No further results.",
            "Natural end requires consecutive pages from page 1, ending before page 5.",
        ),
        (
            "empty_end",
            [],
            "natural-end",
            "No results.",
            "Natural end requires consecutive pages from page 1, ending before page 5.",
        ),
        ("zero_partial", [], "blocked-or-partial", "Service unavailable.", ""),
        (
            "five_missing",
            [1, 2, 3, 4],
            "five-pages",
            "",
            "Five pages requires five saved PDFs and an empty shortfall reason.",
        ),
        (
            "missing_reason",
            [1],
            "natural-end",
            "",
            "Record why fewer pages were available or capture was obstructed.",
        ),
    ):
        add(
            key,
            context(review_state("google", pages, state, short), form.google_issue()),
            msg,
        )
    add(
        "short_clear",
        context(
            review_state("google", [1], "natural-end", "No further results."),
            form.finding_issue(),
        ),
        "A clear Google result needs all five reviewed PDFs.",
    )
    assert form.CASE_CHANGED in rules["SaveReview"]["OnSelect"]
    assert form.REQUEST_MISMATCH in rules["VerifySubmitted"]["OnSelect"]
    current = '{ID:3, RecordState:"Open", OnboardingRoleRef:"role", OnboardingClaimsEdition:1, OnboardingAhpraEdition:2, OnboardingGoogleEdition:1}'
    edition_state = {
        "currentCase": current,
        "ScreeningKind": '"google"',
        "ScreeningRole": '"role"',
        "ScreeningClaims": "1",
        "ScreeningEdition": "1",
    }
    for key, changes, want in (
        ("same_google_edition", {}, False),
        ("replaced_ahpra_edition", {"ScreeningKind": '"ahpra"'}, True),
        ("new_claims", {"ScreeningClaims": "2"}, True),
        ("changed_role", {"ScreeningRole": '"different"'}, True),
    ):
        add(key, context(edition_state | changes, form.CASE_CHANGED), want)

    def request(item, case, action, payload):
        return (
            "{ID:"
            + str(item)
            + ",Title:"
            + quoted(case)
            + ",ActionCode:"
            + quoted(action)
            + ",ScreeningPayload:"
            + quoted(payload)
            + "}"
        )

    pending = request(12, "JMO-A", "onboarding-ahpra-review", "Aa")
    for key, saved, want in (
        ("verified_unconfirmed_request", pending, False),
        (
            "same_length_changed_payload",
            request(12, "JMO-A", "onboarding-ahpra-review", "aA"),
            True,
        ),
        ("different_case", request(12, "JMO-B", "onboarding-ahpra-review", "Aa"), True),
        (
            "different_action",
            request(12, "JMO-A", "onboarding-google-review", "Aa"),
            True,
        ),
    ):
        add(
            key,
            context(
                {"saved": saved, "PendingScreenRequest": pending}, form.REQUEST_MISMATCH
            ),
            want,
        )
    row_label = rules["AssignedGalleryRow"]["Text"]
    for key, created, age in (
        ("case_created_today", "DateAdd(Now(), -1, TimeUnit.Hours)", "Age 0 days"),
        (
            "case_created_less_than_24_hours_ago",
            "DateAdd(Now(), -1430, TimeUnit.Minutes)",
            "Age 0 days",
        ),
        (
            "case_created_one_day_ago",
            "DateAdd(Now(), -25, TimeUnit.Hours)",
            "Age 1 day",
        ),
        (
            "case_created_eight_days_ago",
            "DateAdd(Now(), -205, TimeUnit.Hours)",
            "Age 8 days",
        ),
        ("case_creation_unknown", "If(false, Now(), Blank())", "Age unavailable"),
        (
            "case_creation_in_future",
            "DateAdd(Now(), 1, TimeUnit.Hours)",
            "Age unavailable",
        ),
    ):
        item = (
            '{CaseReference:"JMO-AGE",Service:"river",WorkPriority:"Routine",'
            'WorkDueDate:If(false,Now(),Blank()),WorkerNextStep:"Check the receipts.",Created:'
            + created
            + "}"
        )
        add(
            key,
            context({"ThisItem": item}, row_label),
            "JMO-AGE • river\nRoutine • No due date • " + age + "\nCheck the receipts.",
        )
    assigned = rules["AssignedGallery"]["Items"]
    exceptions = rules["ExceptionsGallery"]["Items"]
    cases = """ForAll(Sequence(2305) As n, {ID:n.Value, CaseReference:"JMO-" & Text(n.Value,"0000"),
        AssignedOfficerEmail:If(n.Value >= 2301,"custodian@example.invalid","other@example.invalid"),
        RecordState:If(n.Value=2305,"Archived","Open"), Service:If(Mod(n.Value,2)=0,"river","coast")})"""
    queue = {
        "PilotCases": cases,
        "QueueActorAvailable": "true",
        "QueueActor": '"custodian@example.invalid"',
        "QueueAllPrefixes": "true",
        "QueueAllServices": "true",
        "QueuePrefix": '""',
        "QueueService": '""',
    }

    def ids(expression):
        return f'Concat({expression}, Text(ID,"0"), ",")'

    add("assigned_beyond_2000", context(queue, ids(assigned)), "2301,2302,2303,2304")
    add(
        "assigned_filtered",
        context(
            queue
            | {
                "QueueAllPrefixes": "false",
                "QueueAllServices": "false",
                "QueuePrefix": '"JMO-230"',
                "QueueService": '"river"',
            },
            ids(assigned),
        ),
        "2302,2304",
    )
    add(
        "no_actor_no_queue",
        context(queue | {"QueueActorAvailable": "false"}, ids(assigned)),
        "",
    )
    reviews = """ForAll(Sequence(2305) As n, {ID:n.Value, CaseReference:If(n.Value>=2301,"JMO-A","JMO-B"),
        WorkState:If(Mod(n.Value,2)=0,"closed","open")})"""
    add(
        "all_case_exceptions_beyond_2000",
        context(
            {"PilotReviews": reviews, "WorkforceCase": '{ID:2,CaseReference:"JMO-A"}'},
            ids(exceptions),
        ),
        "2301,2303,2305",
    )
    # A receipt only opens the exact canonical case derived from the staging key.
    confirm = workforce.intake_receipt_matches("PilotCases")
    assert confirm in rules["CheckReceipt"]["OnSelect"]
    reference = workforce.EXAMPLE_CASE
    apps = f'Table({{ID:2,CaseReference:"{reference}"}}, {{ID:3,CaseReference:"JMO-OTHER"}})'
    for name, request_id, application_id, case_reference, want in (
        ("receipt_matches_saved_application", 1, 2, reference, True),
        ("receipt_wrong_request", 7, 2, reference, False),
        ("receipt_wrong_application", 1, 3, reference, False),
        ("receipt_wrong_reference", 1, 3, "JMO-OTHER", False),
        ("receipt_application_removed", 1, 4, reference, False),
    ):
        add(
            name,
            context(
                {
                    "PilotCases": apps,
                    "expectedReference": quoted(reference),
                    "requestId": "1",
                    "receipt": (
                        f"{{RequestId:{request_id}, ApplicationId:{application_id}, "
                        f"CaseReference:{quoted(case_reference)}}}"
                    ),
                },
                confirm,
            ),
            want,
        )
    return expressions, expected


def run(app, assemblies, fx_version):
    rules = rule_map(app)
    expressions, expected = examples(rules)
    with tempfile.TemporaryDirectory() as scratch:
        work = Path(scratch)
        shutil.copytree(Path(__file__).with_name("canvas_powerfx"), work / "engine")
        engine = work / "engine"
        env = os.environ | {
            "DOTNET_CLI_HOME": str(work / "dotnet"),
            "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
            "DOTNET_GENERATE_ASPNET_CERTIFICATE": "false",
            "DOTNET_NOLOGO": "true",
        }
        subprocess.run(
            [
                "dotnet",
                "build",
                str(engine / "Offline.csproj"),
                f"-p:PacAssemblyDir={assemblies}",
                "--nologo",
                "--verbosity",
                "quiet",
            ],
            check=True,
            env=env,
        )
        expression_file = work / "expressions.json"
        expression_file.write_text(json.dumps(expressions))
        command = [
            "dotnet",
            "exec",
            "--fx-version",
            fx_version,
            str(engine / "bin/Debug/net11.0/Offline.dll"),
            str(expression_file),
            str(assemblies),
        ]
        output = json.loads(subprocess.check_output(command, env=env))
        assert expected.keys() == output.keys()
        for key, want in expected.items():
            if want == "payload":
                kind = key.removeprefix("payload_")
                body = json.loads(output[key])
                assert set(body) == {
                    "roleRef",
                    "claimsEdition",
                    "evidenceEdition",
                    "review",
                }
                assert set(body["review"]) == set(CHECKS[kind]["schema"]["properties"])
                fixture_dir = work / kind
                fixture_dir.mkdir()
                fixture = SharePointFixture(fixture_dir)
                fixture.captures(kind)
                flow = definition(kind)
                fixture.execute(flow, fixture.request(kind, "start"))
                request = fixture.request(kind, "review", body["review"])
                assert json.loads(request["ScreeningPayload"]) == body
                fixture.execute(flow, request)
                fixture.execute(flow, request)
                receipts = [
                    r for r in fixture.rows("receipts") if r["EventType"] == "review"
                ]
                assert (
                    len(receipts) == 1
                    and receipts[0]["Outcome"] == CHECKS[kind]["clear"]
                ), (key, fixture.rows("reviews"))
            else:
                value = (
                    json.loads(output[key])
                    if isinstance(want, (dict, list))
                    else output[key]
                )
                assert value == want, (key, value, want)
    return {
        "appSha256": hashlib.sha256(app.read_bytes()).hexdigest(),
        "powerFxInterpreterSha256": hashlib.sha256(
            (assemblies / "Microsoft.PowerFx.Interpreter.dll").read_bytes()
        ).hexdigest(),
        "runtime": fx_version,
        "passed": list(expected),
        "replayedScreeningReceipts": 2,
        "scope": "Offline Power Fx interpreter and workflow fixture. Native paging, grants and connected saves require rehearsal.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    parser.add_argument("pac_assemblies", type=Path)
    parser.add_argument("--fx-version", required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    receipt = run(args.app, args.pac_assemblies.resolve(), args.fx_version)
    with args.receipt.open("x") as output:
        json.dump(receipt, output, indent=2)
    print(
        f"{len(receipt['passed'])} saved-formula examples passed; two immutable review receipts after replay."
    )
