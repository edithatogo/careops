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
        private static readonly Dictionary<string, string> Roles = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            ["worker-correction"] = "worker", ["worker-withdrawal-request"] = "worker",
            ["supervisor-confirm"] = "supervisor", ["supervisor-return"] = "supervisor",
            ["workforce-open"] = "workforce", ["workforce-close"] = "workforce",
            ["workforce-archive"] = "workforce", ["workforce-restore"] = "workforce",
            ["evidence-register"] = "workforce",
            ["custodian-record-match"] = "custodian", ["custodian-close-match"] = "custodian",
            ["custodian-authorise-reopen"] = "custodian",
            ["manager-recommend"] = "manager", ["delegate-approve"] = "delegate",
            ["delegate-decline"] = "delegate", ["delegate-return"] = "delegate",
            ["offer-prepared"] = "workforce", ["offer-released"] = "workforce",
            ["offer-accepted"] = "worker", ["offer-declined"] = "worker",
            ["application-kit-recorded"] = "workforce", ["interview-recorded"] = "panel",
            ["panel-conflict-recorded"] = "panel", ["reference-recorded"] = "workforce",
            ["interview-outcome-recorded"] = "workforce", ["director-check-recorded"] = "director",
            ["contract-recorded"] = "hr", ["orientation-recorded"] = "education", ["access-recorded"] = "systems",
            ["appointment-link-worker"] = "hr"
        };

        private Outcome Apply(Row draft)
        {
            var action = Token(draft.Text("action"), "action");
            var reason = Required(draft.Text("reason").Trim(), 1000, "reason");
            if (action == "custodian-acknowledge") return AcknowledgeCampaign(draft, reason);
            if (action == "report-refresh") return RefreshReport(draft, reason);
            if (action == "workforce-resolve")
            {
                var review = Fetch("workitem", Id(draft.Text("subject"), "work-item"));
                var reviewScope = Scope.Of(review);
                var reviewGrant = Authorize("workforce", reviewScope, review.Text("subject"));
                Require(review.Text("case") == "", "case-review-requires-case-action");
                return ResolveReview(draft, review, reviewScope, reviewGrant, action, reason);
            }
#if PLACEMENTS
            if (action.StartsWith("placement-", StringComparison.Ordinal)) return Placement(action, draft, reason);
            if (action == "worker-verify") return VerifyWorker(draft, reason);
#endif
#if ASSESSMENTS
            if (action.StartsWith("assessment-", StringComparison.Ordinal)) return Assessment(action, draft, reason);
#endif
#if REGISTRATION
            if (action.StartsWith("registration-", StringComparison.Ordinal)) return Registration(action, draft, reason);
#endif
            Require(Roles.TryGetValue(action, out var role), "unknown-case-action");
            var item = Fetch("case", Id(draft.Text("subject"), "case"));
            Require(item.Text("state") != "linked", "use-retained-application");
            var scope = Scope.Of(item);
            var subject = item.Id.ToString("D");
            var target = item;
            if (action == "supervisor-confirm" || action == "supervisor-return" || action == "workforce-close")
            {
                target = Fetch("workitem", Id(draft.Text("target"), "work-item"));
                Require(target.Text("case") == subject && target.Text("facility") == scope.Facility, "target-case-mismatch");
                scope = Scope.Of(target);
            }
            var grant = Authorize(role, scope, subject);
            var team = Id(grant.Text("team"), "team");
            var caseTeam = Id(item.Text("team"), "case-team");
            switch (action)
            {
                case "worker-correction":
                case "worker-withdrawal-request":
                case "workforce-open":
                    return Result(Review(item.Id, scope, caseTeam, action, draft.Id.ToString("D"), reason), "review");
                case "supervisor-confirm":
                case "supervisor-return":
                    Expect(target, draft);
                    Require(CaseOpen(item) && target.Text("kind") == "supervision" &&
                        (target.Text("state") == "open" || target.Text("state") == "returned"), "capacity-task-inactive");
                    var route = One("policy", Key("supervision-scope", scope.Facility, scope.Service, scope.Term));
                    Require(Current(route) && route.Text("team") == target.Text("team") &&
                        route.Text("team") == grant.Text("team"), "current-supervisor-team-required");
                    var returned = action == "supervisor-return";
                    store.Change(target, Set("state", returned ? "returned" : "confirmed",
                        "sequence", target.Number("sequence") + 1, "reason", reason));
                    if (returned)
                        Review(item.Id, scope, caseTeam, "capacity-return", draft.Id.ToString("D"), reason);
                    return Result(Event(draft, target, scope, grant, action, reason));
                case "workforce-close":
                    return ResolveReview(draft, target, scope, grant, action, reason);
                case "workforce-archive":
                case "workforce-restore":
                    return RetainCase(draft, item, scope, grant, action, reason);
                case "evidence-register":
                    var edition = Token(draft.Text("edition"), "evidence-edition");
                    var digest = Fingerprint(draft.Text("digest"));
                    var reference = Required(draft.Text("evidence"), 200, "evidence-reference");
                    var evidenceKey = Key(subject, edition);
                    var prior = One("evidence", evidenceKey);
                    if (prior != null && (prior.Text("digest") != digest || prior.Text("reference") != reference))
                        return Result(Review(item.Id, scope, caseTeam, "conflicting-evidence", Key(evidenceKey, digest),
                            "An existing evidence edition has different content"), "review");
                    return Result(prior ?? Add("evidence", evidenceKey, scope, caseTeam,
                        Set("title", edition, "case", subject, "edition", edition, "digest", digest,
                            "reference", reference, "actor", actor.ToString("D"), "occurred", now,
                            "sourcerevision", item.Number("sourcerevision"))));
                case "custodian-record-match":
                    return ConfirmMatch(draft, item, scope, grant, reason);
                case "custodian-close-match":
                    return CloseMatch(draft, item, scope, grant, reason);
                case "custodian-authorise-reopen":
                    var source = Fetch("source", Id(draft.Text("target"), "campaign-source"));
                    Require(source.Text("case") == subject && source.Text("kind") == "campaign" &&
                        source.Text("state") == "withdrawn", "campaign-withdrawal-required");
                    if (source.Text("issuer") != "") CampaignCustodian(source, Scope.Of(source));
                    Expect(source, draft);
                    var revision = draft.Number("revision");
                    Require(revision > source.Number("sequence"), "higher-campaign-revision-required");
                    Evidence(draft, item);
                    var reopen = Key("reopen", source.Text("key"), source.Number("sequence").ToString(CultureInfo.InvariantCulture),
                        revision.ToString(CultureInfo.InvariantCulture));
                    return Result(One("caseevent", reopen) ?? Add("caseevent", reopen, scope, team,
                        Set("title", "Authorised campaign reopening", "kind", action, "target", source.Id.ToString("D"),
                            "actor", actor.ToString("D"), "authorityref", grant.Text("authorityref"), "reason", reason,
                            "edition", draft.Text("edition"), "digest", draft.Text("digest"), "evidence", draft.Text("evidence"),
                            "occurred", now, "sequence", revision)));
                case "manager-recommend":
                case "delegate-approve":
                case "delegate-decline":
                case "delegate-return":
                    return Decision(action, draft, item, scope, grant, reason);
#if PLACEMENTS
                case "appointment-link-worker":
                    return LinkWorker(draft, item, scope, grant, reason);
#endif
                default:
                    return RecruitmentReceipt(action, draft, item, scope, grant, reason);
            }
        }

        private Outcome ResolveReview(Row draft, Row review, Scope scope, Row grant, string action, string reason)
        {
            Expect(review, draft);
            Require(review.Text("kind") != "supervision" && review.Text("state") == "open", "review-not-open");
            Require(review.Text("kind") != "late-match", "custodian-late-match-closeout-required");
            if (review.Text("kind") == "campaign-reconciliation" || review.Text("kind") == "changed-batch")
                Require(review.Text("reference") != "", "acknowledged-campaign-exception-required");
            store.Change(review, Set("state", "resolved", "sequence", review.Number("sequence") + 1, "resolution", reason, "nextowner", ""));
            return Result(Event(draft, review, scope, grant, action, reason));
        }

        private Outcome RetainCase(Row draft, Row item, Scope scope, Row grant, string action, string reason)
        {
            Expect(item, draft);
            var policy = One("policy", Key("intake-retention", scope.Facility));
            Require(Current(policy), "approved-intake-retention-required");
            var archive = action == "workforce-archive";
            var state = item.Text("state");
            Require(archive ? state == "open" || state == "withdrawn" : state == "archived", "archive-or-restore-state-mismatch");
            var beforeArchive = archive ? state : item.Text("archivestate");
            Require(beforeArchive == "open" || beforeArchive == "withdrawn", "archive-history-required");
            store.Change(item, Set("state", archive ? "archived" : beforeArchive, "archivestate", beforeArchive,
                "sequence", item.Number("sequence") + 1));
            ReconcileCapacity(item, !archive && beforeArchive == "open");
            Event(draft, item, scope, grant, action, reason);
            return Result(item);
        }

        private Outcome ConfirmMatch(Row draft, Row item, Scope scope, Row grant, string reason)
        {
            CampaignCustodian(draft, scope);
            Evidence(draft, item, currentSource: true);
            var intake = Fetch("intake", Id(draft.Text("target"), "local-submission"));
            Require(intake.Text("facility") == scope.Facility, "match-facility-mismatch");
            var capturedKey = DraftReceipt("jmow_SubmitIntake", intake.Id)?.Text("sourcekey");
            var left = string.IsNullOrEmpty(capturedKey) ? LocalSourceKey(intake) : Fingerprint(capturedKey);
            var right = Key("campaign", draft.Text("issuer"), draft.Text("campaign"), scope.Facility,
                draft.Text("round"), Token(draft.Text("reference"), "campaign-id"));
            var team = Id(grant.Text("team"), "team");
            var firstFence = string.CompareOrdinal(left, right) < 0 ? left : right;
            Fence(firstFence, scope);
            Fence(firstFence == left ? right : left, scope);
            var local = One("source", left);
            var campaign = One("source", right);
            var first = item.Id.ToString("D");
            Require(local?.Text("case") == first || campaign?.Text("case") == first, "matching-case-required");
            var key = Key("match", left, right);
            var match = One("match", key);
            foreach (var pair in store.Find("match", Set("facility", scope.Facility, "leftkey", left, "state", "confirmed")))
                Require(pair.Text("rightkey") == right, "conflicting-local-match");
            foreach (var pair in store.Find("match", Set("facility", scope.Facility, "rightkey", right, "state", "confirmed")))
                Require(pair.Text("leftkey") == left, "conflicting-campaign-match");
            if (local != null && campaign != null && local.Text("case") != campaign.Text("case"))
            {
                var other = local.Text("case") == first ? campaign.Text("case") : local.Text("case");
                Require(Id(draft.Text("related"), "related-case").ToString("D") == other, "related-case-mismatch");
                if (match != null) return Result(match, match.Text("state") == "separate" ? "applied" : "review");
                var review = Review(item.Id, scope, Id(item.Text("team"), "case-team"), "late-match", key,
                    "Both admitted cases require reconciliation", nextOwner: "campaign-custodian");
                RegisterCampaignReview(review, new CampaignBatch { Issuer = draft.Text("issuer"), Campaign = draft.Text("campaign"), Round = draft.Text("round") });
                Add("match", key, scope, team, Set("title", "Late identity pair", "state", "review", "sequence", 0,
                    "leftkey", left, "rightkey", right, "case", first, "related", other, "target", review.Id.ToString("D"),
                    "issuer", draft.Text("issuer"), "campaign", draft.Text("campaign"), "round", draft.Text("round"),
                    "leftrevision", local.Number("sequence"), "rightrevision", campaign.Number("sequence"),
                    "authorityref", grant.Text("authorityref"), "edition", draft.Text("edition"), "digest", draft.Text("digest")));
                return Result(Add("caseevent", Key("late-match-disposition", draft.Id.ToString("D")), scope, team,
                    Set("title", "Late match disposition", "kind", "late-match", "target", item.Id.ToString("D"),
                        "related", other, "actor", actor.ToString("D"), "authorityref", grant.Text("authorityref"),
                        "edition", draft.Text("edition"), "digest", draft.Text("digest"), "evidence", draft.Text("evidence"),
                        "reason", reason, "occurred", now, "reference", review.Id.ToString("D"))), "review");
            }
            if (match == null)
            {
                match = Add("match", key, scope, team, Set("title", "Confirmed identity pair", "leftkey", left,
                    "rightkey", right, "state", "confirmed", "authorityref", grant.Text("authorityref"),
                    "digest", draft.Text("digest"), "edition", draft.Text("edition")));
                Event(draft, match, scope, grant, "custodian-record-match", reason);
            }
            return Result(match);
        }

        private Row CampaignCustodian(Row source, Scope scope)
        {
            var issuer = Token(source.Text("issuer"), "issuer");
            var campaign = Token(source.Text("campaign"), "campaign");
            var round = Token(source.Text("round"), "round");
            Require(Current(One("policy", Key("campaign-scope", scope.Facility, issuer, campaign, round))),
                "unregistered-campaign-scope");
            return Authorize("custodian", scope, Key(issuer, campaign, round));
        }

        private Outcome AcknowledgeCampaign(Row draft, string reason)
        {
            var exception = Fetch("workitem", Id(draft.Text("target"), "review"));
            Require(exception.Text("case") == draft.Text("subject") && exception.Text("state") == "open" &&
                (exception.Text("kind") == "campaign-reconciliation" || exception.Text("kind") == "late-match" ||
                exception.Text("kind") == "changed-batch"), "campaign-review-not-open");
            var scope = Scope.Of(exception);
            var grant = CampaignCustodian(exception, scope);
            Expect(exception, draft);
            var due = Date(draft, "end");
            Require(due > now, "future-review-date-required");
            store.Change(exception, Set("sequence", exception.Number("sequence") + 1, "end", due,
                "nextowner", "campaign-custodian", "reference", Required(draft.Text("reference"), 200, "acknowledgement-reference")));
            return Result(Event(draft, exception, scope, grant, "custodian-acknowledge", reason));
        }

        private Outcome CloseMatch(Row draft, Row retained, Scope scope, Row grant, string reason)
        {
            var match = Fetch("match", Id(draft.Text("target"), "identity-pair"));
            Expect(match, draft);
            Require(match.Text("state") == "review" && match.Text("case") == retained.Id.ToString("D") &&
                match.Text("related") == draft.Text("related"), "exact-late-match-required");
            CampaignCustodian(match, scope);
            Evidence(draft, retained, currentSource: true);
            var review = Fetch("workitem", Id(match.Text("target"), "identity-review"));
            Require(review.Text("state") == "open" && review.Text("reference") != "", "acknowledged-match-required");
            var other = Fetch("case", Id(match.Text("related"), "related-case"));
            var otherScope = Scope.Of(other);
            Require(otherScope.Facility == scope.Facility, "match-facility-mismatch");
            Authorize("custodian", otherScope, other.Id.ToString("D"));
            var resolution = draft.Text("choice");
            Require(resolution == "consolidate" || resolution == "keep-separate", "match-disposition-required");
            if (resolution == "consolidate")
            {
                var ordered = new[] { match.Text("leftkey"), match.Text("rightkey") };
                Array.Sort(ordered, StringComparer.Ordinal);
                foreach (var sourceKey in ordered) Fence(sourceKey, scope);
                var left = One("source", match.Text("leftkey"));
                var right = One("source", match.Text("rightkey"));
                Require(left != null && right != null && left.Text("state") == "active" && right.Text("state") == "active" &&
                    left.Number("sequence") == match.Number("leftrevision") && right.Number("sequence") == match.Number("rightrevision"),
                    "source-edition-changed");
                var moved = left.Text("case") == other.Id.ToString("D") ? left : right;
                var held = moved.Id == left.Id ? right : left;
                Require(moved.Text("case") == other.Id.ToString("D") && held.Text("case") == retained.Id.ToString("D"),
                    "source-case-changed");
                Require(CaseOpen(retained) && CaseOpen(other) && other.Text("decision") == "pending" && other.Text("offer") == "" &&
                    store.Find("source", Set("case", other.Id.ToString("D"))).Count == 1 &&
                    !store.Find("workitem", Set("case", other.Id.ToString("D"), "state", "open")).Any(row => row.Text("kind") != "supervision"),
                    "related-case-needs-manual-reconciliation");
                var newOwner = Id(retained.Text("team"), "retained-case-team");
                store.Change(moved, Set("case", retained.Id.ToString("D"), "owner", newOwner));
                foreach (var preference in store.Find("campaignchoice", Set("sourcekey", moved.Text("key"), "state", "active")))
                    store.Change(preference, Set("case", retained.Id.ToString("D"), "owner", newOwner));
                store.Change(other, Set("state", "linked", "redirect", retained.Id.ToString("D"),
                    "sequence", other.Number("sequence") + 1, "sourcerevision", other.Number("sourcerevision") + 1));
                store.Change(retained, Set("sourcerevision", retained.Number("sourcerevision") + 1));
                ReconcileCapacity(other);
                ReconcileCapacity(retained);
            }
            store.Change(match, Set("state", resolution == "consolidate" ? "confirmed" : "separate",
                "sequence", match.Number("sequence") + 1, "resolution", reason));
            store.Change(review, Set("state", "resolved", "sequence", review.Number("sequence") + 1, "resolution", reason, "nextowner", ""));
            Event(draft, match, scope, grant, "custodian-close-match", reason);
            return Result(retained);
        }

        private Outcome Decision(string action, Row draft, Row item, Scope scope, Row grant, string reason)
        {
            Require(CaseOpen(item), "case-inactive");
            Expect(item, draft);
            Evidence(draft, item, currentSource: true);
            var decision = item.Text("decision");
            var version = item.Number("sequence") + 1;
            var changes = Set("sequence", version);
            var recommendationIsCurrent = item.Number("recommendationsourcerevision") == item.Number("sourcerevision");
            if (action == "manager-recommend")
            {
                Require(decision == "pending" || decision == "returned" || (decision == "recommended" && !recommendationIsCurrent),
                    "case-not-ready-for-recommendation");
                var recommendation = draft.Text("choice");
                Require(recommendation == "recommend" || recommendation == "do-not-recommend", "recommendation-required");
                changes["decision"] = "recommended";
                changes["recommendation"] = recommendation;
                changes["recommendationsourcerevision"] = item.Number("sourcerevision");
                changes["edition"] = draft.Text("edition");
                changes["digest"] = draft.Text("digest");
                changes["evidence"] = draft.Text("evidence");
            }
            else
            {
                Require(decision == "recommended" && recommendationIsCurrent && item.Text("edition") == draft.Text("edition") &&
                    item.Text("digest") == draft.Text("digest") && item.Text("evidence") == draft.Text("evidence"),
                    "current-recommendation-required");
                if (action == "delegate-approve")
                    Require(item.Text("recommendation") == "recommend", "positive-recommendation-required");
                changes["decision"] = action == "delegate-approve" ? "approved" :
                    action == "delegate-decline" ? "declined" : "returned";
                if (action == "delegate-return")
                    Review(item.Id, scope, Id(item.Text("team"), "case-team"), action, draft.Id.ToString("D"), reason);
            }
            store.Change(item, changes);
            return Result(Event(draft, item, scope, grant, action, reason));
        }

        private Outcome RecruitmentReceipt(string action, Row draft, Row item, Scope scope, Row grant, string reason)
        {
            Require(CaseOpen(item), "case-inactive");
            Expect(item, draft);
            Evidence(draft, item, currentSource: true);
            var offer = item.Text("offer");
            var change = Set("sequence", item.Number("sequence") + 1);
            switch (action)
            {
                case "offer-prepared":
                    Require(item.Text("decision") == "approved" && offer == "", "approved-decision-required");
                    RequireCurrentOfferEvidence(draft, item);
                    change["offer"] = "prepared";
                    break;
                case "offer-released":
                    Require(offer == "prepared", "prepared-offer-required");
                    RequireCurrentOfferEvidence(draft, item);
                    change["offer"] = "released";
                    break;
                case "offer-accepted":
                case "offer-declined":
                    Require(offer == "released", "released-offer-required");
                    change["offer"] = action == "offer-accepted" ? "accepted" : "declined";
                    break;
                case "contract-recorded":
                case "orientation-recorded":
                case "access-recorded":
                    Require(offer == "accepted", "accepted-offer-required");
                    break;
                case "interview-outcome-recorded":
                    Require(item.Text("decision") == "approved" || item.Text("decision") == "declined",
                        "delegate-decision-required");
                    break;
            }
            if (action != "offer-prepared")
                Required(draft.Text("reference"), 200, "authority-receipt-reference");
            store.Change(item, change);
            var receipt = Event(draft, item, scope, grant, action, reason);
            return Result(receipt);
        }

        private static void RequireCurrentOfferEvidence(Row draft, Row item)
        {
            Require(item.Number("recommendationsourcerevision") == item.Number("sourcerevision") &&
                item.Text("edition") == draft.Text("edition") && item.Text("digest") == draft.Text("digest") &&
                item.Text("evidence") == draft.Text("evidence"), "current-delegate-evidence-required");
        }
    }
}
