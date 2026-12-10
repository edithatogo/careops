// SPDX-License-Identifier: Apache-2.0
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using static Jmo.Dataverse.Values;

namespace Jmo.Dataverse
{
    internal sealed partial class Engine
    {
#if PLACEMENTS
        private Outcome Placement(string action, Row draft, string reason)
        {
            if (action == "placement-availability") return RecordAvailability(draft, reason);
            if (action == "placement-preference")
            {
                var worker = Fetch("worker", Id(draft.Text("subject"), "worker"));
                var round = Fetch("round", Id(draft.Text("target"), "round"));
                var scope = Scope.Of(round);
                Require(worker.Text("facility") == scope.Facility && worker.Text("state") == "active" &&
                    round.Text("state") == "open" && now < Date(round, "end"), "round-unavailable");
                var grant = Authorize("worker", scope, worker.Id.ToString("D"));
                var ranks = Required(draft.Text("choice"), 800, "ranked-slots").Split(',')
                    .Select(text => Id(text.Trim(), "ranked-slot")).ToArray();
                Require(ranks.Length <= 10 && ranks.Distinct().Count() == ranks.Length, "invalid-preference-ranking");
                foreach (var id in ranks)
                {
                    var slot = Fetch("slot", id);
                    Require(slot.Text("round") == round.Id.ToString("D") &&
                        slot.Text("facility") == scope.Facility && slot.Text("state") == "approved",
                        "slot-outside-round");
                }
                var key = Key("preference", worker.Id.ToString("D"), round.Id.ToString("D"));
                var current = One("preference", key);
                var choice = string.Join(",", ranks.Select(id => id.ToString("D")));
                if (current == null)
                    current = Add("preference", key, scope, Id(grant.Text("team"), "team"),
                        Set("title", "Ranked rotation preferences", "worker", worker.Id.ToString("D"),
                            "round", round.Id.ToString("D"), "choice", choice, "sequence", 1, "state", "current"));
                else
                {
                    Expect(current, draft);
                    store.Change(current, Set("choice", choice, "sequence", current.Number("sequence") + 1));
                }
                Event(draft, current, scope, grant, action, reason);
                return Result(current);
            }

            if (action == "placement-propose" || action == "placement-revise")
            {
                var previous = action == "placement-revise" ? Fetch("assignment", Id(draft.Text("subject"), "assignment")) : null;
                var worker = Fetch("worker", Id(previous?.Text("worker") ?? draft.Text("subject"), "worker"));
                var slot = Fetch("slot", Id(draft.Text("target"), "slot"));
                var scope = Scope.Of(slot);
                var grant = Authorize("workforce", scope, worker.Id.ToString("D"));
                var proposal = AssignmentFields(draft, worker, slot);
                if (previous != null)
                {
                    Authorize("workforce", Scope.Of(previous), previous.Text("worker"));
                    Expect(previous, draft);
                    ValidateReplacement(previous, Date(draft, "start"));
                    proposal["previousassignment"] = previous.Id.ToString("D");
                    proposal["revision"] = previous.Number("revision") + 1;
                    proposal["previoussequence"] = previous.Number("sequence");
                }
                proposal["state"] = "proposed";
                proposal["sequence"] = 0;
                proposal["title"] = "Rotation assignment";
                proposal["team"] = grant.Text("team");
                var row = Add("assignment", Key("proposal", draft.Id.ToString("D")), scope,
                    Id(grant.Text("team"), "team"), proposal);
                Event(draft, row, scope, grant, action, reason);
                return Result(row);
            }

            var assignment = Fetch("assignment", Id(draft.Text("subject"), "assignment"));
            var placement = Scope.Of(assignment);
            var role = action == "placement-respond" ? "worker" : action == "placement-record-roster" ||
                action == "placement-record-start" ? "workforce" : "allocator";
            var authority = Authorize(role, placement, assignment.Text("worker"));
            Expect(assignment, draft);
            if (action == "placement-authorise-exception") return AuthoriseAvailability(draft, assignment, placement, authority, reason);
            var actualSlot = Fetch("slot", Id(assignment.Text("slot"), "slot"));
            var actualWorker = Fetch("worker", Id(assignment.Text("worker"), "worker"));
            var changes = Set("sequence", assignment.Number("sequence") + 1);
            switch (action)
            {
                case "placement-confirm":
                    Require(assignment.Text("state") == "proposed", "open-proposal-required");
                    var currentApproval = AssignmentFields(assignment, actualWorker, actualSlot);
                    Require(assignment.Text("edition") == (string)currentApproval["edition"] &&
                        assignment.Text("digest") == (string)currentApproval["digest"] &&
                        assignment.Text("supervisor") == (string)currentApproval["supervisor"], "slot-approval-changed");
                    var start = Date(assignment, "start");
                    var end = Date(assignment, "end");
                    var fte = assignment.Number("fte");
                    var previous = assignment.Text("previousassignment") == "" ? null :
                        Fetch("assignment", Id(assignment.Text("previousassignment"), "previous-assignment"));
                    if (previous != null)
                    {
                        Authorize("allocator", Scope.Of(previous), assignment.Text("worker"));
                        Require(previous.Text("worker") == assignment.Text("worker") &&
                            previous.Number("sequence") == assignment.Number("previoussequence"), "previous-assignment-changed");
                        ValidateReplacement(previous, start);
                    }
                    var conflict = AvailabilityConflict(assignment);
                    if (conflict != "" && (assignment.Text("exceptiondigest") != conflict ||
                        !AvailabilityPolicy(store.Get("policy", Id(assignment.Text("exceptionpolicy"), "availability-policy")), placement)))
                        return Result(Review(Guid.Empty, placement, Id(assignment.Text("team"), "workforce-team"),
                            "placement-availability", Key(assignment.Id.ToString("D"), conflict),
                            "The worker declared an overlapping unavailable period", assignment.Id), "review");
                    var inSlot = store.Find("assignment", Set("slot", actualSlot.Id.ToString("D"), "state", "confirmed"));
                    var forWorker = store.Find("assignment", Set("worker", actualWorker.Id.ToString("D"), "state", "confirmed"));
                    if (!Fits(inSlot.Where(row => row.Id != previous?.Id), start, end, fte, actualSlot.Number("capacity")) ||
                        !Fits(forWorker.Where(row => row.Id != previous?.Id), start, end, fte, 1000))
                    {
                        return Result(Review(Guid.Empty, placement, Id(authority.Text("team"), "team"),
                            "allocation-capacity", assignment.Id.ToString("D"), "Capacity or worker FTE already reserved", assignment.Id), "review");
                    }
                    var slots = new List<Row> { actualSlot };
                    if (previous != null && previous.Text("slot") != actualSlot.Id.ToString("D"))
                        slots.Add(Fetch("slot", Id(previous.Text("slot"), "previous-slot")));
                    SerialiseCapacity(actualWorker, slots);
                    if (previous != null)
                    {
                        var prior = Set("released", start, "replacement", assignment.Id.ToString("D"),
                            "rosterstate", "pending-reconciliation", "sequence", previous.Number("sequence") + 1);
                        if (start == Date(previous, "start")) prior["state"] = "superseded";
                        store.Change(previous, prior);
                        ReplanAssessments(previous, assignment);
                        ReplanRegistration(previous, assignment);
                    }
                    changes["state"] = "confirmed";
                    changes["response"] = "awaiting-worker";
                    changes["rosterstate"] = "pending-reconciliation";
                    break;
                case "placement-respond":
                    Require(assignment.Text("state") == "confirmed" && assignment.Text("response") == "awaiting-worker",
                        "assignment-response-not-due");
                    var response = draft.Text("choice");
                    Require(response == "accepted" || response == "declined", "invalid-placement-response");
                    changes["response"] = response;
                    if (response == "declined")
                        Review(Guid.Empty, placement, Id(assignment.Text("team"), "assignment-team"), "placement-declined",
                            assignment.Id.ToString("D"), "Reconcile with the roster before releasing capacity", assignment.Id);
                    break;
                case "placement-release":
                    Require(assignment.Text("state") == "confirmed" && assignment.Text("replacement") == "", "confirmed-assignment-required");
                    var effective = Date(draft, "start");
                    Require(effective >= Date(assignment, "start") && effective < EffectiveEnd(assignment) &&
                        (assignment.Date("commenced") == null || effective > Date(assignment, "commenced")),
                        "release-date-outside-assignment");
                    changes["released"] = effective;
                    changes["rosterstate"] = "pending-reconciliation";
                    if (effective == Date(assignment, "start"))
                        changes["state"] = "released";
                    SerialiseCapacity(actualWorker, new[] { actualSlot });
                    ReplanAssessments(assignment, null);
                    ReplanRegistration(assignment, null);
                    break;
                case "placement-record-roster":
                    Require(assignment.Text("rosterstate") == "pending-reconciliation" || assignment.Text("rosterstate") == "exception",
                        "roster-reconciliation-not-due");
                    var disposition = draft.Text("choice");
                    Require(disposition == "matched" || disposition == "exception", "roster-disposition-required");
                    changes["rosterstate"] = disposition;
                    changes["rostereference"] = Required(draft.Text("reference"), 200, "roster-receipt-reference");
                    if (disposition == "exception") Review(Guid.Empty, placement, Id(assignment.Text("team"), "workforce-team"),
                        "roster-reconciliation", assignment.Id.ToString("D"), reason, assignment.Id);
                    break;
                case "placement-record-start":
                    var actual = Date(draft, "start");
                    Require(assignment.Text("state") == "confirmed" && assignment.Text("response") == "accepted" &&
                        assignment.Text("rosterstate") == "matched" && assignment.Date("commenced") == null &&
                        actual >= Date(assignment, "start") && actual < EffectiveEnd(assignment) && actual <= now,
                        "verified-commencement-required");
                    Require(actualWorker.Text("state") == "active" && actualWorker.Text("eligibility") == "verified" &&
                        (actualWorker.Date("end") == null || actualWorker.Date("end") >= actual) &&
                        actualSlot.Text("supervision") == "confirmed" && actualSlot.Text("state") == "approved" &&
                        actualSlot.Text("edition") == assignment.Text("edition") && actualSlot.Text("digest") == assignment.Text("digest"),
                        "current-readiness-and-supervision-required");
                    SerialiseCapacity(actualWorker, new[] { actualSlot });
                    changes["commenced"] = actual;
                    changes["commenceref"] = Required(draft.Text("reference"), 200, "commencement-evidence-reference");
                    break;
                default:
                    throw new Rejected("unknown-placement-action");
            }
            store.Change(assignment, changes);
            Event(draft, assignment, placement, authority, action, reason);
            return Result(assignment);
        }

        private static void ValidateReplacement(Row previous, DateTime effective)
        {
            Require(previous.Text("state") == "confirmed" && previous.Text("replacement") == "" &&
                effective >= Date(previous, "start") && effective < EffectiveEnd(previous) &&
                (previous.Date("commenced") == null || effective > Date(previous, "commenced")),
                "previous-assignment-not-open-for-revision");
        }

        private void SerialiseCapacity(Row worker, IEnumerable<Row> slots)
        {
            store.Change(worker, Set("sequence", worker.Number("sequence") + 1));
            foreach (var slot in slots.OrderBy(row => row.Id))
                store.Change(slot, Set("sequence", slot.Number("sequence") + 1));
        }

        private static IDictionary<string, object> AssignmentFields(Row draft, Row worker, Row slot)
        {
            Require(worker.Text("facility") == slot.Text("facility") && worker.Text("state") == "active" &&
                worker.Text("eligibility") == "verified", "worker-outside-placement-scope");
            Require(slot.Text("state") == "approved" && slot.Text("supervision") == "confirmed" &&
                slot.Text("eligibility") == "verified", "slot-approval-required");
            var start = Date(draft, "start");
            var end = Date(draft, "end");
            var fte = draft.Number("fte");
            Require(start >= Date(slot, "start") && start < end && end <= Date(slot, "end") &&
                fte > 0 && fte <= 1000 && fte <= slot.Number("capacity"), "invalid-placement-dates-or-fte");
            Require(worker.Date("end") == null || Date(worker, "end") >= end, "worker-evidence-expires-before-placement-end");
            Fingerprint(worker.Text("digest"));
            Fingerprint(slot.Text("digest"));
            return Set("worker", worker.Id.ToString("D"), "slot", slot.Id.ToString("D"), "start", start, "end", end,
                "fte", fte, "supervisor", slot.Text("supervisor"), "edition", slot.Text("edition"), "digest", slot.Text("digest"));
        }

        private static DateTime EffectiveEnd(Row row)
        {
            var end = Date(row, "end");
            return row.Date("released") is DateTime release && release < end ? release : end;
        }

        private static bool Fits(IEnumerable<Row> rows, DateTime start, DateTime end, int fte, int capacity)
        {
            var relevant = rows.Where(row => Date(row, "start") < end && EffectiveEnd(row) > start).ToArray();
            var points = relevant.Select(row => Date(row, "start"))
                .Where(point => point >= start && point < end).Concat(new[] { start });
            return points.All(point => relevant.Where(row => Date(row, "start") <= point && point < EffectiveEnd(row))
                .Sum(row => row.Number("fte")) + fte <= capacity);
        }
#endif
#if ASSESSMENTS
        private void ReplanAssessments(Row previous, Row replacement)
        {
            foreach (var task in store.Find("assessment", Set("assignment", previous.Id.ToString("D"))))
            {
                if (task.Text("state") != "due" && task.Text("state") != "self-recorded") continue;
                store.Change(task, Set("state", replacement == null ? "cancelled" : "needs-replan",
                    "replacement", replacement?.Id.ToString("D") ?? "", "sequence", task.Number("sequence") + 1));
                Review(Guid.Empty, Scope.Of(task), Id(previous.Text("team"), "workforce-team"),
                    "assessment-replan", task.Id.ToString("D"), "A dated assignment changed. Reconcile its open assessment.",
                    task.Id, "medical-education");
            }
        }

        private Outcome Assessment(string action, Row draft, string reason)
        {
            if (action == "assessment-open" || action == "assessment-replan")
            {
                var earlier = action == "assessment-replan" ? Fetch("assessment", Id(draft.Text("subject"), "assessment")) : null;
                var assignment = Fetch("assignment", Id(earlier?.Text("replacement") ?? draft.Text("subject"), "assignment"));
                var scope = Scope.Of(assignment);
                var grant = Authorize("education", scope, assignment.Id.ToString("D"));
                Require(assignment.Text("state") == "confirmed" && assignment.Text("replacement") == "", "confirmed-assignment-required");
                var stage = earlier?.Text("kind") ?? draft.Text("choice");
                if (earlier != null)
                {
                    Authorize("education", Scope.Of(earlier), earlier.Text("assignment"));
                    Expect(earlier, draft);
                    Require(earlier.Text("state") == "needs-replan" && earlier.Text("worker") == assignment.Text("worker"),
                        "replanning-required");
                }
                Require(stage == "mid-term" || stage == "end-term" || stage == "performance", "invalid-assessment-kind");
                var due = Date(draft, "end");
                Require(due >= Date(assignment, "start"), "invalid-assessment-due-date");
                var key = Key("assessment", assignment.Id.ToString("D"), stage);
                var review = One("assessment", key) ?? Add("assessment", key, scope, Id(grant.Text("team"), "team"),
                    Set("title", stage + " review", "kind", stage, "assignment", assignment.Id.ToString("D"),
                        "worker", assignment.Text("worker"), "supervisor", assignment.Text("supervisor"),
                        "end", due, "state", "due", "sequence", 0));
                Require(review.Date("end") == due, "existing-assessment-has-different-due-date");
                if (earlier != null)
                {
                    store.Change(earlier, Set("state", "replanned", "related", review.Id.ToString("D"),
                        "sequence", earlier.Number("sequence") + 1));
                    var exception = One("workitem", Key("review", "assessment-replan", earlier.Id.ToString("D")));
                    if (exception?.Text("state") == "open")
                        store.Change(exception, Set("state", "resolved", "resolution", reason, "nextowner", "",
                            "sequence", exception.Number("sequence") + 1));
                }
                Event(draft, review, scope, grant, action, reason);
                return Result(review);
            }

            var task = Fetch("assessment", Id(draft.Text("subject"), "assessment"));
            var assigned = Fetch("assignment", Id(task.Text("assignment"), "assignment"));
            var reviewScope = Scope.Of(task);
            var permission = action == "assessment-self" || action == "assessment-acknowledge" || action == "assessment-correction"
                ? "worker" : action == "assessment-reassign" || action == "assessment-concern" ? "education" : "supervisor";
            var allowed = Authorize(permission, reviewScope,
                permission == "worker" ? task.Text("worker") : task.Text("assignment"));
            Expect(task, draft);
            var state = task.Text("state");
            var changes = Set("sequence", task.Number("sequence") + 1);
            switch (action)
            {
                case "assessment-self":
                    Require(state == "due" || state == "self-recorded", "assessment-closed");
                    changes["selfreference"] = Required(draft.Text("reference"), 200, "self-assessment-reference");
                    changes["state"] = "self-recorded";
                    break;
                case "assessment-sign":
                    Require(task.Text("supervisor") == actor.ToString("D") && (state == "due" || state == "self-recorded"),
                        "current-supervisor-required");
                    changes["edition"] = Token(draft.Text("edition"), "assessment-edition");
                    changes["digest"] = Fingerprint(draft.Text("digest"));
                    changes["reference"] = Required(draft.Text("reference"), 200, "assessment-reference");
                    changes["signer"] = actor.ToString("D");
                    changes["state"] = "signed";
                    changes["occurred"] = now;
                    break;
                case "assessment-acknowledge":
                    Require(state == "signed", "signed-assessment-required");
                    changes["state"] = "acknowledged";
                    break;
                case "assessment-correction":
                case "assessment-concern":
                    if (action == "assessment-correction")
                        Require(state == "signed" || state == "acknowledged", "signed-assessment-required");
                    var education = One("policy", Key("assessment-routing", reviewScope.Facility, reviewScope.Service, reviewScope.Term));
                    var queueTeam = Current(education) ? Id(education.Text("team"), "education-team") : Id(assigned.Text("team"), "workforce-team");
                    return Result(Review(Guid.Empty, reviewScope, queueTeam, action,
                        Key(task.Id.ToString("D"), reason), reason, task.Id, "medical-education"), "review");
                case "assessment-reassign":
                    Require(state == "due" || state == "self-recorded", "signed-edition-is-immutable");
                    Require(assigned.Text("state") == "confirmed", "confirmed-assignment-required");
                    var supervisor = Id(draft.Text("related"), "replacement-supervisor");
                    Require(store.Find("authority", Set("actor", supervisor.ToString("D"), "role", "supervisor",
                        "state", "approved", "facility", reviewScope.Facility)).Any(row =>
                            row.Text("subject") == task.Text("assignment") && Covers(row.Text("service"), reviewScope.Service)
                            && Covers(row.Text("term"), reviewScope.Term) && row.Date("start") <= now && now < row.Date("end")),
                        "replacement-supervisor-authority-required");
                    changes["supervisor"] = supervisor.ToString("D");
                    break;
                default:
                    throw new Rejected("unknown-assessment-action");
            }
            store.Change(task, changes);
            Event(draft, task, reviewScope, allowed, action, reason);
            return Result(task);
        }
#endif
#if REGISTRATION
        private void ReplanRegistration(Row previous, Row replacement)
        {
            foreach (var task in store.Find("registration", Set("assignment", previous.Id.ToString("D"))))
            {
                if (task.Text("state") != "draft" && task.Text("state") != "reviewed") continue;
                store.Change(task, Set("state", "needs-replan", "replacement", replacement?.Id.ToString("D") ?? "",
                    "sequence", task.Number("sequence") + 1));
                Review(Guid.Empty, Scope.Of(task), Id(previous.Text("team"), "workforce-team"),
                    "registration-replan", task.Id.ToString("D"), "A dated assignment changed. Verify its registration obligation.",
                    task.Id, "medical-administration");
            }
        }

        private Outcome Registration(string action, Row draft, string reason)
        {
            if (action == "registration-open")
            {
                var assignment = Fetch("assignment", Id(draft.Text("subject"), "assignment"));
                var scope = Scope.Of(assignment);
                var gate = Authorize("registration", scope, assignment.Text("worker"));
                Require(assignment.Text("state") == "confirmed" && assignment.Text("replacement") == "", "confirmed-assignment-required");
                var path = Token(draft.Text("choice"), "registration-pathway");
                Require(path == "intern" || path == "img-competent-authority" || path == "img-standard",
                    "verified-registration-pathway-required");
                var rule = Fetch("policy", Id(draft.Text("target"), "form-policy"));
                Require(Current(rule) && rule.Text("kind") == "registration-form" && rule.Text("facility") == scope.Facility &&
                    Covers(rule.Text("service"), scope.Service) && Covers(rule.Text("term"), scope.Term) &&
                    rule.Text("pathway") == path, "current-form-policy-required");
                var form = Required(rule.Text("reference"), 200, "form-identifier");
                var edition = Token(rule.Text("edition"), "form-edition");
                var offset = rule.Number("days");
                Require(offset >= -3650 && offset <= 3650, "invalid-verified-due-offset");
                var basis = rule.Text("basis");
                Require(basis == "actual-start" || (basis == "planned-preparation" && offset <= 0), "approved-obligation-basis-required");
                var start = basis == "actual-start" ? assignment.Date("commenced") : assignment.Date("start");
                Require(start.HasValue, "verified-commencement-required");
                var due = start.Value.AddDays(offset);
                var steps = rule.Text("choice");
                Require(steps == "provider" || steps == "provider-and-practitioner", "approved-obligation-steps-required");
                var key = Key("registration", assignment.Text("worker"), assignment.Id.ToString("D"), path, form, edition);
                var task = One("registration", key) ?? Add("registration", key, scope, Id(gate.Text("team"), "team"),
                    Set("title", form, "kind", "form-preparation", "pathway", path, "worker", assignment.Text("worker"),
                        "assignment", assignment.Id.ToString("D"), "edition", edition, "digest", Fingerprint(rule.Text("digest")),
                        "reference", form, "end", due, "state", "draft", "sequence", 0, "policy", rule.Id.ToString("D"),
                        "basis", basis, "choice", steps, "start", start.Value,
                        "payload", string.Join("\n", "Facility " + scope.Facility, "Service " + scope.Service,
                            "Term " + scope.Term, "Obligation basis " + basis, "Start " + Iso(start.Value), "FTE " +
                            assignment.Number("fte").ToString(CultureInfo.InvariantCulture))));
                return Result(task);
            }

            var item = Fetch("registration", Id(draft.Text("subject"), "registration-task"));
            var policy = Fetch("policy", Id(item.Text("policy"), "form-policy"));
            var registrationScope = Scope.Of(item);
            var role = action == "registration-review" ? "registration-reviewer" : action == "registration-practitioner-receipt" ? "worker" :
                action == "registration-board-outcome" ? "registration-board" : "registration-signer";
            var authority = Authorize(role, registrationScope, item.Text("worker"));
            Expect(item, draft);
            var preSubmission = action == "registration-review" || action == "registration-record-receipt";
            Require((!preSubmission || Current(policy)) && policy.Text("facility") == registrationScope.Facility &&
                Covers(policy.Text("service"), registrationScope.Service) && Covers(policy.Text("term"), registrationScope.Term) &&
                policy.Text("edition") == item.Text("edition") && policy.Text("basis") == item.Text("basis") &&
                policy.Text("choice") == item.Text("choice") && item.Date("start")?.AddDays(policy.Number("days")) == item.Date("end") &&
                policy.Text("digest") == item.Text("digest") && draft.Text("edition") == item.Text("edition") &&
                draft.Text("digest") == item.Text("digest"), "current-form-edition-required");
            var linkedAssignment = Fetch("assignment", Id(item.Text("assignment"), "assignment"));
            Require(!preSubmission || (linkedAssignment.Text("state") == "confirmed" && linkedAssignment.Text("replacement") == ""),
                "current-registration-assignment-required");
            var next = Set("sequence", item.Number("sequence") + 1);
            switch (action)
            {
                case "registration-review":
                    Require(item.Text("state") == "draft", "draft-registration-task-required");
                    next["state"] = "reviewed";
                    next["reviewer"] = actor.ToString("D");
                    break;
                case "registration-record-receipt":
                    Require(item.Text("state") == "reviewed", "reviewed-registration-task-required");
                    next["state"] = "provider-recorded";
                    next["external"] = Required(draft.Text("reference"), 200, "provider-receipt-reference");
                    next["artifactref"] = Required(draft.Text("evidence"), 200, "signed-artifact-reference");
                    next["artifactdigest"] = Fingerprint(draft.Text("artifactdigest"));
                    next["signer"] = actor.ToString("D");
                    next["occurred"] = now;
                    break;
                case "registration-practitioner-receipt":
                    Require(item.Text("state") == "provider-recorded" && item.Text("choice") == "provider-and-practitioner",
                        "practitioner-step-not-due");
                    next["state"] = "practitioner-recorded";
                    next["practitionerref"] = Required(draft.Text("reference"), 200, "practitioner-receipt-reference");
                    next["practitioner"] = actor.ToString("D");
                    break;
                case "registration-board-outcome":
                    Require(item.Text("state") == (item.Text("choice") == "provider" ? "provider-recorded" : "practitioner-recorded"),
                        "registration-submissions-not-reconciled");
                    var outcome = draft.Text("choice");
                    Require(outcome == "approved" || outcome == "conditions" || outcome == "declined", "verified-board-outcome-required");
                    next["state"] = "board-recorded";
                    next["boardstate"] = outcome;
                    next["boardref"] = Required(draft.Text("reference"), 200, "board-evidence-reference");
                    next["boardeffective"] = Date(draft, "start");
                    next["boardactor"] = actor.ToString("D");
                    if (outcome == "conditions") next["conditionsref"] = Required(draft.Text("evidence"), 200, "effective-conditions-reference");
                    break;
                default:
                    throw new Rejected("unknown-registration-action");
            }
            store.Change(item, next);
            Event(draft, item, registrationScope, authority, action, reason);
            return Result(item);
        }
#endif
    }
}
