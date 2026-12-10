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
        private readonly IStore store;
        private readonly Guid actor;
        private readonly DateTime now;

        internal Engine(IStore store, Guid actor, DateTime now)
        {
            this.store = store;
            this.actor = actor;
            this.now = now;
        }

        private sealed class Scope
        {
            internal Scope(string facility, string service = "", string term = "")
            {
                Facility = Token(facility, "facility");
                Service = service == "" ? "" : Token(service, "service");
                Term = term == "" ? "" : Token(term, "term");
            }

            internal string Facility { get; }
            internal string Service { get; }
            internal string Term { get; }
            internal static Scope Of(Row row) => new Scope(row.Text("facility"), row.Text("service"), row.Text("term"));
        }

        private Row One(string table, string key) => store.Find(table, Set("key", key)).SingleOrDefault();

        private Row Fetch(string table, Guid id)
        {
            var row = store.Get(table, id);
            Require(row != null, "target-or-authority-unavailable");
            return row;
        }

        private static bool Covers(string grant, string value) => grant == "*" || grant == value;

        private bool Current(Row policy) => Current(policy, now);

        private static bool Current(Row policy, DateTime at) => policy?.Text("state") == "approved" &&
            policy.Date("start") <= at && at < policy.Date("end");

        internal static void RequirePilotOwner(Row policy, string facility, Guid actor, DateTime at)
        {
            var principal = actor.ToString("D");
            Require(Current(policy, at) && policy.Text("kind") == "operator-owner"
                && policy.Text("choice") == "fictional" && policy.Text("facility") == facility
                && policy.Text("actor") == principal && policy.Text("team") == principal
                && !string.IsNullOrWhiteSpace(policy.Text("reference")), "approved-pilot-owner-required");
        }

        private Row Authorize(string role, Scope scope, string subject)
        {
            var available = store.Find("authority", Set("actor", actor.ToString("D"), "role", role,
                "facility", scope.Facility, "state", "approved"));
            var matches = available.Where(grant =>
                Covers(grant.Text("service"), scope.Service) && Covers(grant.Text("term"), scope.Term) &&
                (role == "worker" ? grant.Text("subject") == subject : Covers(grant.Text("subject"), subject)) &&
                Current(grant))
                .ToArray();
            Require(matches.Length == 1, "target-or-authority-unavailable");
            Required(matches[0].Text("authorityref"), 200, "authority-reference");
            return matches[0];
        }

        private Row Add(string table, string key, Scope scope, Guid owner, IDictionary<string, object> fields)
        {
            fields["facility"] = scope.Facility;
            fields["service"] = scope.Service;
            fields["term"] = scope.Term;
            return store.Add(table, key, owner, true, fields);
        }

        private void Fence(string source, Scope scope)
        {
            var key = Key("source-fence", source);
            var fence = One("sourcefence", key);
            if (fence == null)
                Add("sourcefence", key, scope, Guid.Empty, Set("title", "Source revision reservation", "sequence", 1));
            else
                store.Change(fence, Set("sequence", fence.Number("sequence") + 1));
        }

        private Row Review(Guid caseId, Scope scope, Guid team, string kind, string identity, string reason,
            Guid? subject = null, string nextOwner = "workforce")
        {
            var key = Key("review", kind, identity);
            return One("workitem", key) ?? Add("workitem", key, scope, team, Set("title", kind, "kind", kind,
                "state", "open", "case", caseId == Guid.Empty ? "" : caseId.ToString("D"),
                "subject", subject?.ToString("D") ?? "", "reason", reason, "nextowner", nextOwner,
                "occurred", now, "sequence", 0));
        }

        private Row Event(Row draft, Row target, Scope scope, Row grant, string action, string reason)
        {
            return Add("caseevent", Key("event", draft.Id.ToString("D"), action), scope, Id(grant.Text("team"), "team"),
                Set("title", action, "kind", action, "target", target.Id.ToString("D"),
                    "actor", actor.ToString("D"), "authorityref", grant.Text("authorityref"),
                    "reason", reason, "edition", draft.Text("edition"), "digest", draft.Text("digest"),
                    "evidence", draft.Text("evidence"), "reference", draft.Text("reference"),
                    "choice", draft.Text("choice"), "occurred", now, "sequence", draft.Number("sequence") + 1));
        }

        private Row DraftReceipt(string command, Guid draft) => One("receipt", Key(command, draft.ToString("D")));

        private Outcome Receipted(Row draft, string command, string digest, Func<Outcome> act, string sourceKey = "")
        {
            var key = Key(command, draft.Id.ToString("D"));
            var previous = One("receipt", key);
            if (previous != null)
            {
                Require(previous.Text("actor") == actor.ToString("D"), "request-actor-mismatch");
                var record = Id(previous.Text("target"), "record");
                var reference = previous.Text("reference");
                if (command == "jmow_SubmitIntake")
                {
                    var sourceCase = CanonicalCase(record);
                    record = sourceCase.Id;
                    reference = sourceCase.Text("title");
                    if (previous.Text("digest") == digest)
                        return new Outcome(previous.Text("state") == "applied" ? "replayed" : previous.Text("state"),
                            record, previous.Id, reference);
                    var scope = Scope.Of(sourceCase);
                    var grant = Authorize("intake", scope, "");
                    var existingKey = previous.Text("sourcekey");
                    Review(record, scope, Id(grant.Text("team"), "team"), "changed-intake", existingKey == ""
                        ? LocalKey(scope.Facility, draft.Id) : existingKey, "Submission changed after admission");
                    var changedReceiptKey = Key(key, "changed-intake");
                    var reviewReceipt = One("receipt", changedReceiptKey) ?? store.Add("receipt", changedReceiptKey,
                        actor, false, Set("title", "JMO intake review receipt", "target", record.ToString("D"),
                            "state", "review", "digest", digest, "reference", reference,
                            "actor", actor.ToString("D"), "occurred", now));
                    return new Outcome("review", record, reviewReceipt.Id, reference);
                }

                Require(previous.Text("digest") == digest, "changed-command-use-new-draft");
                return new Outcome(previous.Text("state") == "applied" ? "replayed" : previous.Text("state"),
                    record, previous.Id, reference);
            }
            var result = act();
            var receipt = store.Add("receipt", key, actor, false, Set("title", "JMO request receipt",
                "target", result.Record.ToString("D"), "state", result.Status, "digest", digest,
                "reference", result.Reference, "sourcekey", sourceKey, "actor", actor.ToString("D"), "occurred", now));
            return new Outcome(result.Status, result.Record, receipt.Id, result.Reference);
        }

        private static Outcome Result(Row row, string status = "applied") =>
            new Outcome(status, row.Id, Guid.Empty, row.Text("title"));

        private static string DraftFingerprint(Row row)
        {
            return Key(row.Fields.Where(field => field.Key != "title" && field.Key != "submit")
                .OrderBy(field => field.Key, StringComparer.Ordinal)
                .SelectMany(field => new[] { field.Key, field.Value is DateTime date ? Iso(date) :
                    Convert.ToString(field.Value, CultureInfo.InvariantCulture) }).ToArray());
        }

        internal static string DraftUpdateCommand(string table, string directive)
        {
            if (directive != "submit-cli") return null;
            switch (table)
            {
                case "jmow_intake": return "jmow_SubmitIntake";
                case "jmow_batch": return "jmow_ImportCampaign";
                case "jmow_request": return "jmow_ApplyCaseAction";
                default: throw new Rejected("unknown-command");
            }
        }

        internal static void RequireSavedDraftFields(string primaryKey, Func<string, object> saved,
            IEnumerable<KeyValuePair<string, object>> update)
        {
            foreach (var field in update)
            {
                if (field.Key == primaryKey || field.Key == "jmow_submit" || field.Key == "modifiedon"
                    || field.Key == "modifiedby" || field.Key == "modifiedonbehalfby") continue;
                Require(Equals(saved(field.Key), field.Value), "save-draft-before-cli-submit");
            }
        }

        internal Outcome Execute(string command, Guid id)
        {
            if (command == "jmow_SubmitIntake")
            {
                var draft = store.Draft("intake", id);
                var sourceKey = LocalSourceKey(draft);
                var snapshot = Key(draft.Text("facility"), draft.Text("service"), draft.Text("term"),
                    draft.Text("contact"), draft.Text("supervision"));
                if (draft.Text("sourceuuid") != "") snapshot = Key(snapshot, sourceKey, draft.Text("legacyref"));
                return Receipted(draft, command, snapshot, () => Submit(draft, sourceKey), sourceKey);
            }
            if (command == "jmow_ImportCampaign")
            {
                var draft = store.Draft("batch", id);
                return Receipted(draft, command, Hash(draft.Text("payload")), () => Import(draft));
            }
            Require(command == "jmow_ApplyCaseAction", "unknown-command");
            var request = store.Draft("request", id);
            return Receipted(request, command, DraftFingerprint(request), () => Apply(request));
        }

        private static void Expect(Row row, Row command)
        {
            Require(command.Fields.ContainsKey("sequence") && row.Number("sequence") == command.Number("sequence"),
                "stale-record-version");
        }

        private static bool CaseOpen(Row item) => item.Text("state") == "open";

        private void MatchScope(Row row, Scope scope, string subject)
        {
            Require(row.Text("facility") == scope.Facility && row.Text("service") == scope.Service &&
                row.Text("term") == scope.Term && row.Text("case") == subject, "target-scope-mismatch");
        }

        private Row Evidence(Row draft, Row item, bool currentSource = false)
        {
            var edition = Token(draft.Text("edition"), "evidence-edition");
            var evidence = One("evidence", Key(item.Id.ToString("D"), edition));
            Require(evidence != null && evidence.Text("digest") == Fingerprint(draft.Text("digest"))
                && evidence.Text("reference") == draft.Text("evidence"), "evidence-edition-mismatch");
            Require(!currentSource || evidence.Number("sourcerevision") == item.Number("sourcerevision"),
                "evidence-requires-current-source-revision");
            return evidence;
        }
    }
}
