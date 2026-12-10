// SPDX-License-Identifier: Apache-2.0
using System;
using System.Collections.Generic;
using System.Linq;
using static Jmo.Dataverse.Values;

namespace Jmo.Dataverse
{
    internal sealed partial class Engine
    {
        private Outcome RefreshReport(Row draft, string reason)
        {
            var policy = Fetch("policy", Id(draft.Text("subject"), "reporting-policy"));
            var scope = Scope.Of(policy);
            var grant = Authorize("reporting", scope, policy.Id.ToString("D"));
            Require(Current(policy) && policy.Text("kind") == "term-report" && scope.Service != "" && scope.Term != "",
                "approved-term-report-policy-required");
            Require(policy.Text("basis") == "unique-workers-and-due-reviews", "approved-denominator-required");
            var start = Date(policy, "periodstart");
            var end = Date(policy, "periodend");
            Require(start < end && policy.Number("minimum") >= 2, "approved-reporting-window-and-threshold-required");
            var edition = Token(policy.Text("edition"), "reporting-edition");
            var digest = Fingerprint(policy.Text("digest"));
            var team = Id(policy.Text("team"), "report-reader-team");
            var key = Key("term-report", scope.Facility, scope.Service, scope.Term, Iso(start), Iso(end));
            Fence(key, scope);
            var scoped = Set("facility", scope.Facility, "service", scope.Service, "term", scope.Term);
            var assignments = store.Find("assignment", scoped).Where(row => row.Text("state") == "confirmed" &&
                Date(row, "start") < end && start < EffectiveEnd(row)).ToArray();
            var workers = assignments.Select(row => row.Text("worker")).Distinct().Count();
            var suppressed = workers < policy.Number("minimum");
            var values = Set("state", suppressed ? "suppressed" : "published", "periodstart", start, "periodend", end,
                "occurred", now, "edition", edition, "digest", digest, "basis", policy.Text("basis"), "team", team.ToString("D"),
                "reference", Required(policy.Text("reference"), 200, "reporting-policy-reference"));

            // Clear previously published measures when a revised cohort falls below the approved threshold.
            values["cohort"] = null;
            values["reviewcount"] = null;
            values["signedcount"] = null;
            values["overduecount"] = null;
            if (!suppressed)
            {
                var ids = new HashSet<string>(assignments.Select(row => row.Id.ToString("D")), StringComparer.Ordinal);
                var reviews = store.Find("assessment", scoped).Where(row => ids.Contains(row.Text("assignment")) &&
                    row.Date("end") >= start && row.Date("end") < end && (row.Text("state") == "due" ||
                    row.Text("state") == "self-recorded" || row.Text("state") == "signed" || row.Text("state") == "acknowledged")).ToArray();
                values["cohort"] = workers;
                values["reviewcount"] = reviews.Length;
                values["signedcount"] = reviews.Count(row => row.Text("state") == "signed" || row.Text("state") == "acknowledged");
                values["overduecount"] = reviews.Count(row => row.Date("end") < now &&
                    (row.Text("state") == "due" || row.Text("state") == "self-recorded"));
            }
            var report = One("termreport", key);
            if (report == null)
            {
                values["title"] = "Rotation and assessment summary";
                values["sequence"] = 1;
                report = Add("termreport", key, scope, team, values);
            }
            else
            {
                values["sequence"] = report.Number("sequence") + 1;
                if (report.Text("team") != team.ToString("D")) values["owner"] = team;
                store.Change(report, values);
            }
            Event(draft, report, scope, grant, "report-refresh", reason);
            return Result(report);
        }
    }
}
