// SPDX-License-Identifier: Apache-2.0
using System;
using System.Globalization;
using System.Linq;
using static Jmo.Dataverse.Values;

namespace Jmo.Dataverse
{
    internal sealed partial class Engine
    {
        private Outcome LinkWorker(Row draft, Row item, Scope scope, Row grant, string reason)
        {
            Require(CaseOpen(item) && item.Text("decision") == "approved" && item.Text("offer") == "accepted",
                "accepted-appointment-required");
            var key = Key("worker-appointment", item.Id.ToString("D"));
            var linked = One("workerlink", key);
            var requestedWorker = draft.Text("related");
            if (linked != null)
            {
                Require(requestedWorker == "" || requestedWorker == linked.Text("worker"), "appointment-already-linked");
                return Result(Fetch("worker", Id(linked.Text("worker"), "worker")), "replayed");
            }

            Expect(item, draft);
            Evidence(draft, item, currentSource: true);
            var reference = Required(draft.Text("reference"), 200, "appointment-reference");
            var profile = Token(draft.Text("choice"), "worker-profile");
            var policy = One("policy", Key("worker-profile", scope.Facility, profile));
            Require(Current(policy), "current-worker-profile-required");
            var owner = Id(item.Text("team"), "workforce-team");
            Row worker;
            if (requestedWorker == "")
            {
                worker = Add("worker", Key("worker-from-appointment", key), scope, owner, Set("title", "Worker for " + item.Text("title"),
                    "case", item.Id.ToString("D"), "profile", profile, "state", "pending", "eligibility", "pending", "sequence", 0));
            }
            else
            {
                worker = Fetch("worker", Id(requestedWorker, "worker"));
                Authorize("hr", Scope.Of(worker), worker.Id.ToString("D"));
                Require(worker.Text("facility") == scope.Facility && worker.Text("state") == "active" &&
                    worker.Text("profile") == profile, "worker-outside-appointment-scope");
            }
            Add("workerlink", key, scope, owner, Set("title", "Accepted appointment", "case", item.Id.ToString("D"),
                "worker", worker.Id.ToString("D"), "reference", reference, "edition", draft.Text("edition"),
                "digest", draft.Text("digest"), "authorityref", grant.Text("authorityref"), "actor", actor.ToString("D"), "occurred", now));
            store.Change(item, Set("worker", worker.Id.ToString("D"), "sequence", item.Number("sequence") + 1));
            Event(draft, item, scope, grant, "appointment-link-worker", reason);
            return Result(worker);
        }

        private Outcome VerifyWorker(Row draft, string reason)
        {
            var worker = Fetch("worker", Id(draft.Text("subject"), "worker"));
            var scope = Scope.Of(worker);
            var grant = Authorize("education", scope, worker.Id.ToString("D"));
            Expect(worker, draft);
            Require(worker.Text("state") == "pending" || worker.Text("state") == "active" || worker.Text("state") == "held",
                "worker-not-eligible-for-review");
            var decision = draft.Text("choice");
            Require(decision == "verified" || decision == "held", "worker-readiness-decision-required");
            var expiry = Date(draft, "end");
            Require(expiry > now, "current-worker-evidence-required");
            store.Change(worker, Set("state", decision == "verified" ? "active" : "held", "eligibility", decision,
                "digest", Fingerprint(draft.Text("digest")), "reference", Required(draft.Text("reference"), 200, "readiness-evidence"),
                "end", expiry, "sequence", worker.Number("sequence") + 1));
            Event(draft, worker, scope, grant, "worker-verify", reason);
            return Result(worker);
        }

        private Outcome RecordAvailability(Row draft, string reason)
        {
            var worker = Fetch("worker", Id(draft.Text("subject"), "worker"));
            var scope = Scope.Of(worker);
            var grant = Authorize("worker", scope, worker.Id.ToString("D"));
            Require(worker.Text("state") == "active", "active-worker-required");
            var start = Date(draft, "start");
            var end = Date(draft, "end");
            Require(start < end, "invalid-availability-dates");
            var choice = draft.Text("choice");
            Require(choice == "unavailable" || choice == "available", "availability-choice-required");
            var key = Key("availability", worker.Id.ToString("D"), Iso(start), Iso(end));
            var existing = One("availability", key);
            if (existing != null && existing.Text("state") == choice) return Result(existing, "replayed");
            if (existing == null)
            {
                existing = Add("availability", key, scope, Id(grant.Text("team"), "availability-team"),
                    Set("title", "Declared availability", "worker", worker.Id.ToString("D"), "state", choice,
                        "start", start, "end", end, "sequence", 1));
            }
            else
            {
                Expect(existing, draft);
                store.Change(existing, Set("state", choice, "sequence", existing.Number("sequence") + 1));
            }
            store.Change(worker, Set("sequence", worker.Number("sequence") + 1));
            Event(draft, existing, scope, grant, "placement-availability", reason);
            return Result(existing);
        }

        private string AvailabilityConflict(Row assignment)
        {
            var from = Date(assignment, "start");
            var until = Date(assignment, "end");
            var conflicts = store.Find("availability", Set("worker", assignment.Text("worker"), "state", "unavailable"))
                .Where(row => Date(row, "start") < until && from < Date(row, "end"))
                .Select(row => Key(row.Id.ToString("D"), row.Number("sequence").ToString(CultureInfo.InvariantCulture)))
                .OrderBy(key => key, StringComparer.Ordinal).ToArray();
            return conflicts.Length == 0 ? "" : Key(conflicts);
        }

        private bool AvailabilityPolicy(Row policy, Scope scope) => Current(policy) &&
            policy.Text("kind") == "availability-exception" && policy.Text("facility") == scope.Facility &&
            Covers(policy.Text("service"), scope.Service) && Covers(policy.Text("term"), scope.Term);

        private Outcome AuthoriseAvailability(Row draft, Row assignment, Scope scope, Row grant, string reason)
        {
            Require(assignment.Text("state") == "proposed", "open-proposal-required");
            var policy = Fetch("policy", Id(draft.Text("target"), "exception-policy"));
            Require(AvailabilityPolicy(policy, scope), "current-availability-exception-policy-required");
            var conflict = AvailabilityConflict(assignment);
            Require(conflict != "", "availability-conflict-required");
            store.Change(assignment, Set("exceptionpolicy", policy.Id.ToString("D"), "exceptiondigest", conflict,
                "exceptionref", Required(draft.Text("reference"), 200, "approval-reference"), "sequence", assignment.Number("sequence") + 1));
            Event(draft, assignment, scope, grant, "placement-authorise-exception", reason);
            return Result(assignment);
        }
    }
}
