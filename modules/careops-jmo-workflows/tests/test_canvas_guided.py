"""Check the delegated worklist, the restricted reads and guided request boundary."""

import unittest
from copy import deepcopy

from canvas import case_views, screening_form
from canvas.build import columns_for
from canvas.workforce import READ_SOURCES, screens
from clinician_onboarding.contracts import CHECKS


class StaffViewsTests(unittest.TestCase):
    def test_server_paged_queue_and_all_open_exceptions(self):
        app = screens(True)
        queue = app["AssignedCases"]["AssignedGallery"][1]["Items"]
        self.assertTrue(queue.startswith("SortByColumns(Filter(PilotCases,"))
        for predicate in (
            "QueueActorAvailable",
            "AssignedOfficerEmail = QueueActor",
            'RecordState = "Open"',
            "Service = QueueService",
            "StartsWith(CaseReference, QueuePrefix)",
        ):
            self.assertIn(predicate, queue)
        probes = app["AssignedCases"]["ApplyFilters"][1]["OnSelect"]
        self.assertIn('Set(ListRead, "failed")', probes)
        self.assertIn(case_views.queue_query("PilotCases", probe=True), probes)
        exceptions = app["CaseExceptions"]["ExceptionsGallery"][1]["Items"]
        self.assertIn(
            "WorkforceCase.ID > 0 && CaseReference = WorkforceCase.CaseReference",
            exceptions,
        )
        self.assertIn('WorkState = "open"', exceptions)
        for formula in (queue, exceptions):
            for truncation in (
                "FirstN(",
                "LastN(",
                "ClearCollect(",
                "CountRows(",
                "LookUp(",
                "Lower(",
            ):
                self.assertNotIn(truncation, formula)
        self.assertIn(
            "SelectedException, ThisItem",
            app["CaseExceptions"]["ExceptionsGallery"][2]["ExceptionsGalleryOpen"][1][
                "OnSelect"
            ],
        )

    def test_queue_entry_and_refresh_reacquire_the_current_identity(self):
        for connected in (True, False):
            with self.subTest(connected=connected):
                app = screens(connected)
                formulas = (app["MyWork"]["MyAssignedCases"][1]["OnSelect"],
                            app["AssignedCases"]["ApplyFilters"][1]["OnSelect"])
                for formula in formulas:
                    assignment = case_views.refresh_queue_actor(connected)
                    self.assertIn(assignment, formula)
                    self.assertLess(formula.index(assignment), formula.index("If(!IsBlank(QueueActor)"))
                    self.assertIn('Set(ListRead, "unavailable")', formula)
                    self.assertEqual("User().Email" in assignment, connected)
                    self.assertEqual(case_views.STAFF_ACTOR in assignment, not connected)

    def test_queue_entry_clears_old_results_before_navigation(self):
        for connected in (True, False):
            with self.subTest(connected=connected):
                entry = screens(connected)["MyWork"]["MyAssignedCases"][1]["OnSelect"]
                self.assertLess(
                    entry.index('Set(ListRead, "loading")'),
                    entry.index("Navigate(AssignedCases"),
                )

    def test_application_receipt_must_verify_the_saved_case_and_current_input(self):
        for connected in (True, False):
            with self.subTest(connected=connected):
                prefix = "Pilot" if connected else "Fictional"
                controls = screens(connected)["IntakeReadback"]
                lookup = controls["CheckReceipt"][1]["OnSelect"]
                self.assertIn(
                    f"{prefix}Cases, ID = receipt.ApplicationId && CaseReference = expectedReference",
                    lookup,
                )
                self.assertIn("receipt.RequestId = requestId", lookup)
                self.assertIn("receipt.CaseReference = expectedReference", lookup)
                self.assertIn('"JMO-CANVAS-" & Right(lookupKey, 36)', lookup)
                self.assertIn("Set(VerifiedIntakeReceipt, Blank())", lookup)
                open_case = controls["OpenAccepted"][1]
                current_key = "VerifiedIntakeReceipt.IntakeKey = TrimEnds(SavedDraftKey.Text)"
                self.assertIn(current_key, open_case["DisplayMode"])
                self.assertIn(current_key, open_case["OnSelect"])
                self.assertNotIn("SourceSnapshot", lookup)

    def test_staff_intake_receipt_requires_a_plain_snapshot_outside_the_app_projection(self):
        from canvas.intake_flow import RECEIPT_COLUMNS

        fields = {key: {"TypeAsString": kind, "Required": False}
                  for key, kind in {"IntakeKey": "Text", **RECEIPT_COLUMNS}.items()}
        fields["IntakeKey"].update(Indexed=True, Required=True, EnforceUniqueValues=True)
        snapshot = fields["SourceSnapshot"]
        self.assertEqual(snapshot["TypeAsString"], "Note")
        snapshot.update(ReadOnlyField=False, RichText=False, AppendOnly=False)
        columns, _ = columns_for("CanvasIntakeReceipts", {"fields": fields}, workforce=True)
        self.assertNotIn("SourceSnapshot", columns)
        for invalid in (None, {"TypeAsString": "Note"}, {**snapshot, "TypeAsString": "Text"},
                        {**snapshot, "RichText": True}, {**snapshot, "AppendOnly": True},
                        {**snapshot, "ReadOnlyField": True}):
            changed = dict(fields)
            if invalid is None:
                del changed["SourceSnapshot"]
            else:
                changed["SourceSnapshot"] = invalid
            with self.subTest(snapshot=invalid), self.assertRaisesRegex(ValueError, "SourceSnapshot"):
                columns_for("CanvasIntakeReceipts", {"fields": changed}, workforce=True)

        for flag in ("Indexed", "Required", "EnforceUniqueValues"):
            for value in (False, None, "True"):
                invalid = deepcopy(fields)
                invalid["IntakeKey"][flag] = value
                with self.subTest(flag=flag, value=value), self.assertRaisesRegex(ValueError, "IntakeKey"):
                    columns_for("CanvasIntakeReceipts", {"fields": invalid}, workforce=True)

    def test_bound_list_columns_are_read_only_and_missing_indexes_fail(self):
        for resource in ("Applications", "Reviews"):
            fields = {
                key: {
                    "Indexed": key in case_views.INDEXED[resource],
                    "Required": False,
                    "TypeAsString": (
                        case_views.ASSIGNMENT_COLUMNS | case_views.SYSTEM_CASE_COLUMNS
                    ).get(key, "Text"),
                }
                for key in READ_SOURCES[resource][1]
            }
            cols, _ = columns_for(resource, {"fields": fields}, workforce=True)
            self.assertTrue(
                all(field["x-ms-permission"] == "read-only" for field in cols.values())
            )
            for key in case_views.INDEXED[resource]:
                bad = deepcopy(fields)
                bad[key]["Indexed"] = False
                with self.assertRaisesRegex(ValueError, "indexed"):
                    columns_for(resource, {"fields": bad}, workforce=True)
        self.assertEqual(cols["WorkType"]["type"], "string")

    def test_age_uses_a_readonly_sharepoint_system_timestamp(self):
        app = screens(True)
        row = app["AssignedCases"]["AssignedGallery"][2]["AssignedGalleryRow"][1][
            "Text"
        ]
        self.assertIn(
            "DateDiff(ThisItem.Created, asAt, TimeUnit.Milliseconds) / 86400000", row
        )
        self.assertIn("Age unavailable", row)
        self.assertNotIn("Modified", row)
        self.assertNotIn("Created", case_views.ASSIGNMENT_COLUMNS)
        self.assertEqual(case_views.SYSTEM_CASE_COLUMNS["Created"], "DateTime")

    def test_cases_cannot_be_mutated_from_a_review_and_editions_are_reread(self):
        app = screens(True)
        for kind, definition in CHECKS.items():
            action = app["ScreeningEntry"]["Choose" + kind.title() + "Review"][1][
                "OnSelect"
            ]
            self.assertIn(
                "Set(ScreeningEdition, WorkforceCase." + definition["edition"] + ")",
                action,
            )
            self.assertIn("Navigate(ReviewEvidence", action)
            self.assertIn("Clear(ReviewPdfs)", action)
        action = app["ReviewFinding"]["SaveReview"][1]["OnSelect"]
        self.assertIn("IfError(Refresh(PilotCases),", action)
        for clause in (
            "currentCase.OnboardingRoleRef <> ScreeningRole",
            "currentCase.OnboardingClaimsEdition <> ScreeningClaims",
            "currentCase.OnboardingAhpraEdition",
            "currentCase.OnboardingGoogleEdition",
        ):
            self.assertIn(clause, action)
        for dataset in ("PilotCases", "PilotReviews", "PilotScreeningReceipts"):
            self.assertNotIn(f"Patch({dataset}", action)
        self.assertIn("Patch(PilotRequests, Defaults(PilotRequests), request)", action)
        self.assertIn("Set(ScreeningUncertain, true)", action)
        self.assertNotIn(
            "Set(ScreeningUncertain, false)",
            app["CaseDetails"]["ScreeningRequest"][1]["OnSelect"],
        )
        self.assertNotIn("PreparedReview", str(app))
        for kind in CHECKS:
            self.assertIn(screening_form.payload(kind), action)
