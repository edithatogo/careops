// SPDX-License-Identifier: Apache-2.0
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Runtime.Serialization;
using static Jmo.Dataverse.Values;

namespace Jmo.Dataverse
{
    [DataContract]
    internal sealed class CampaignBatch
    {
        [DataMember(Name = "contract", IsRequired = true)] internal string Contract { get; set; }
        [DataMember(Name = "batchId", IsRequired = true)] internal string BatchId { get; set; }
        [DataMember(Name = "issuer", IsRequired = true)] internal string Issuer { get; set; }
        [DataMember(Name = "campaign", IsRequired = true)] internal string Campaign { get; set; }
        [DataMember(Name = "facility", IsRequired = true)] internal string Facility { get; set; }
        [DataMember(Name = "round", IsRequired = true)] internal string Round { get; set; }
        [DataMember(Name = "expectedCount", IsRequired = true)] internal int Count { get; set; }
        [DataMember(Name = "applications", IsRequired = true)] internal CampaignEntry[] Entries { get; set; }
    }

    [DataContract]
    internal sealed class CampaignEntry
    {
        [DataMember(Name = "id", IsRequired = true)] internal string Id { get; set; }
        [DataMember(Name = "workerRef", IsRequired = true)] internal string WorkerRef { get; set; }
        [DataMember(Name = "revision", IsRequired = true)] internal int Revision { get; set; }
        [DataMember(Name = "state")] internal string State { get; set; }
        [DataMember(Name = "preferences", IsRequired = true)] internal CampaignPreference[] Preferences { get; set; }
    }

    [DataContract]
    internal sealed class CampaignPreference
    {
        [DataMember(Name = "id", IsRequired = true)] internal string Id { get; set; }
        [DataMember(Name = "service", IsRequired = true)] internal string Service { get; set; }
        [DataMember(Name = "term", IsRequired = true)] internal string Term { get; set; }
        [DataMember(Name = "supervision", IsRequired = true)] internal string Supervision { get; set; }
    }

    internal sealed partial class Engine
    {
        private static string LocalKey(string facility, Guid id) => Key("local", facility, id.ToString("D"));
        private static string SourceKey(CampaignBatch b, string id) => Key("campaign", b.Issuer, b.Campaign, b.Facility, b.Round, id);

        private static string LocalSourceKey(Row draft)
        {
            var source = draft.Text("sourceuuid");
            var response = draft.Text("responseid");
            if (source == "" && response == "")
            {
                Require(draft.Text("legacyref") == "", "registered-forms-source-required");
                return LocalKey(Token(draft.Text("facility"), "facility"), draft.Id);
            }
            var uuid = Id(source, "forms-source");
            Require(int.TryParse(response, NumberStyles.None, CultureInfo.InvariantCulture, out var number) && number > 0,
                "positive-forms-response-required");
            return Key("forms", uuid.ToString("D"), number.ToString(CultureInfo.InvariantCulture));
        }

        private Row CanonicalCase(Guid id)
        {
            var item = Fetch("case", id);
            if (item.Text("state") != "linked") return item;
            var retained = Fetch("case", Id(item.Text("redirect"), "retained-case"));
            Require(retained.Text("facility") == item.Text("facility") && retained.Text("state") != "linked",
                "retained-case-unavailable");
            return retained;
        }

        private static string Supervision(string value)
        {
            Require(value == "requested" || value == "not-requested", "invalid-supervision");
            return value;
        }

        private Row CaseFor(string source, Scope scope, Guid team)
        {
            var existing = One("source", source);
            if (existing != null)
            {
                var found = CanonicalCase(Id(existing.Text("case"), "case"));
                Require(found.Text("facility") == scope.Facility, "case-facility-mismatch");
                return found;
            }

            var pairs = store.Find("match", Set("facility", scope.Facility, "leftkey", source, "state", "confirmed"))
                .Concat(store.Find("match", Set("facility", scope.Facility, "rightkey", source, "state", "confirmed")))
                .ToArray();
            Require(pairs.Length <= 1, "ambiguous-confirmed-match");
            var canonical = source;
            if (pairs.Length == 1)
            {
                var match = pairs[0];
                var left = Fingerprint(match.Text("leftkey"));
                var right = Fingerprint(match.Text("rightkey"));
                Require(left != right, "invalid-confirmed-match");
                var other = One("source", left == source ? right : left);
                if (other != null)
                {
                    var found = CanonicalCase(Id(other.Text("case"), "case"));
                    Require(found.Text("facility") == scope.Facility, "case-facility-mismatch");
                    return found;
                }
                canonical = Key("confirmed-match", string.CompareOrdinal(left, right) < 0 ? left : right,
                    string.CompareOrdinal(left, right) < 0 ? right : left);
            }

            var foundCase = One("case", canonical);
            return foundCase ?? Add("case", canonical, scope, team, Set("title", "JMO-" + canonical.Substring(0, 15).ToUpperInvariant(),
                "state", "open", "sequence", 0, "decision", "pending", "team", team.ToString("D")));
        }

        private Outcome Submit(Row draft, string source)
        {
            var scope = Scope.Of(draft);
            Token(scope.Service, "service");
            Token(scope.Term, "term");
            var grant = Authorize("intake", scope, "");
            var team = Id(grant.Text("team"), "team");
            var contact = Required(draft.Text("contact").Trim(), 254, "contact");
            var super = Supervision(draft.Text("supervision"));
            if (draft.Text("sourceuuid") != "")
            {
                var uuid = Id(draft.Text("sourceuuid"), "forms-source").ToString("D");
                var cutover = One("policy", Key("forms-cutover", uuid));
                Require(Current(cutover) && cutover.Text("facility") == scope.Facility &&
                    cutover.Text("actor") == actor.ToString("D"), "approved-forms-cutover-required");
                Required(cutover.Text("reference"), 200, "previous-writer-closure-receipt");
                Token(cutover.Text("edition"), "forms-map-edition");
                Fingerprint(cutover.Text("digest"));
                Required(draft.Text("legacyref"), 200, "legacy-application-reference");
            }
            Fence(source, scope);
            var existing = One("source", source);
            var caseRow = CaseFor(source, scope, team);
            if (existing != null)
            {
                if (existing.Text("contact") == contact && existing.Text("supervision") == super &&
                    existing.Text("service") == scope.Service && existing.Text("term") == scope.Term &&
                    existing.Text("legacyref") == draft.Text("legacyref")) return Result(caseRow, "replayed");
                Review(caseRow.Id, scope, Id(caseRow.Text("team"), "case-team"), "changed-intake", source,
                    "Submission changed after admission");
                return Result(caseRow, "review");
            }
            Require(caseRow.Text("state") != "archived", "archived-application-restore-required");
            Add("source", source, scope, Id(caseRow.Text("team"), "case-team"),
                Set("title", "Local submission", "kind", "local", "case", caseRow.Id.ToString("D"),
                    "state", "active", "contact", contact, "supervision", super, "sequence", 1,
                    "external", draft.Id.ToString("D"), "legacyref", draft.Text("legacyref"),
                    "sourceuuid", draft.Text("sourceuuid"), "responseid", draft.Text("responseid")));
            var existingCase = Fetch("case", caseRow.Id);
            store.Change(existingCase, Set("state", "open", "sourcerevision", existingCase.Number("sourcerevision") + 1));
            ReconcileCapacity(existingCase);
            return Result(caseRow);
        }

        private sealed class Demand
        {
            internal Demand(Scope scope, string source) { Scope = scope; Source = source; }
            internal Scope Scope { get; }
            internal string Source { get; }
        }

        private IEnumerable<Demand> SupervisionDemand(Row source)
        {
            if (source.Text("kind") == "local")
            {
                if (source.Text("supervision") == "requested") yield return new Demand(Scope.Of(source), source.Text("key"));
                yield break;
            }
            var choices = store.Find("campaignchoice", Set("sourcekey", source.Text("key"), "state", "active"));
            if (choices.Count > 0)
            {
                foreach (var choice in choices.Where(row => row.Text("supervision") == "requested"))
                    yield return new Demand(Scope.Of(choice), choice.Text("key"));
                yield break;
            }
            // Published 0.10 candidates kept the same allowlisted preferences in the source snapshot.
            foreach (var parts in source.Text("payload").Split('\n').Select(line => line.Split('|')))
                if (parts.Length == 4 && parts[3] == "requested")
                    yield return new Demand(new Scope(source.Text("facility"), parts[1], parts[2]), Key(source.Text("key"), parts[0]));
        }

        private static bool CapacityActive(Row task) => task.Text("state") == "open" ||
            task.Text("state") == "confirmed" || task.Text("state") == "returned";

        private void ReconcileCapacity(Row item, bool publish = true)
        {
            var caseId = item.Id.ToString("D");
            var team = Id(item.Text("team"), "case-team");
            var tasks = store.Find("workitem", Set("case", caseId, "kind", "supervision"));
            var active = new HashSet<string>(StringComparer.Ordinal);
            var sources = publish ? store.Find("source", Set("case", caseId, "state", "active")) : Array.Empty<Row>();
            foreach (var demands in sources.SelectMany(SupervisionDemand).GroupBy(demand =>
                Key("capacity-group", caseId, demand.Scope.Service, demand.Scope.Term)))
            {
                var scope = demands.First().Scope;
                var route = One("policy", Key("supervision-scope", scope.Facility, scope.Service, scope.Term));
                if (!Current(route))
                {
                    Review(item.Id, scope, team, "capacity-routing", demands.Key, "A current supervision worklist owner is required");
                    continue;
                }
                var owner = Id(route.Text("team"), "supervisor-team");
                var provenances = demands.Select(demand => demand.Source).Distinct().OrderBy(value => value, StringComparer.Ordinal).ToArray();
                var comparison = Key(provenances);
                var existing = tasks.SingleOrDefault(task => task.Text("key") == demands.Key);
                active.Add(demands.Key);
                if (existing == null)
                {
                    Add("workitem", demands.Key, scope, owner, Set("title", "Confirm supervision capacity", "kind", "supervision",
                        "case", caseId, "team", owner.ToString("D"), "state", "open", "sequence", 0,
                        "count", provenances.Length, "digest", comparison, "nextowner", "supervisor", "occurred", now));
                }
                else if (existing.Text("digest") != comparison || !CapacityActive(existing) || existing.Text("team") != owner.ToString("D"))
                {
                    var sameOwner = existing.Text("team") == owner.ToString("D");
                    var fields = Set("state", sameOwner && CapacityActive(existing) ? existing.Text("state") : "open",
                        "sequence", existing.Number("sequence") + 1, "count", provenances.Length, "digest", comparison,
                        "team", owner.ToString("D"));
                    if (!sameOwner) fields["owner"] = owner;
                    store.Change(existing, fields);
                }
            }
            foreach (var task in tasks.Where(task => CapacityActive(task) && !active.Contains(task.Text("key"))))
                store.Change(task, Set("state", sources.Count == 0 ? "withdrawn" : "superseded",
                    "count", 0, "sequence", task.Number("sequence") + 1));
        }

        private static void Check(CampaignBatch batch)
        {
            Require(batch.Contract == "jmo-initial/1" || batch.Contract == "jmo-campaign/2", "unknown-campaign-contract");
            Token(batch.Issuer, "issuer");
            Token(batch.Campaign, "campaign");
            Token(batch.Round, "round");
            Token(batch.BatchId, "batch-id");
            Require(batch.Entries != null && batch.Count >= 1 && batch.Count <= 20 &&
                batch.Entries.Length == batch.Count, "campaign-count-mismatch");
            var seen = new HashSet<string>(StringComparer.Ordinal);
            foreach (var entry in batch.Entries)
            {
                Require(entry != null && seen.Add(Token(entry.Id, "application-id")), "duplicate-campaign-application");
                Token(entry.WorkerRef, "worker-reference");
                if (batch.Contract == "jmo-initial/1")
                {
                    Require(entry.Revision == 1 && (entry.State == null || entry.State == "active"), "invalid-initial-release");
                    entry.State = "active";
                }
                Require(entry.Revision > 0 && (entry.State == "active" || entry.State == "withdrawn"),
                    "invalid-campaign-revision");
                Require(entry.Preferences != null && (entry.State == "withdrawn" ? entry.Preferences.Length == 0
                    : entry.Preferences.Length >= 1 && entry.Preferences.Length <= 5), "invalid-campaign-preference-count");
                var preferences = new HashSet<string>(StringComparer.Ordinal);
                foreach (var choice in entry.Preferences)
                {
                    Require(choice != null && preferences.Add(Token(choice.Id, "preference-id")), "duplicate-preference");
                    Token(choice.Service, "service");
                    Token(choice.Term, "term");
                    Supervision(choice.Supervision);
                }
            }
        }

        private Outcome Import(Row draft)
        {
            var payload = Required(draft.Text("payload"), 65536, "campaign-payload");
            var batch = Json<CampaignBatch>(payload);
            Require(batch != null && batch.Facility == draft.Text("facility"), "batch-facility-mismatch");
            Check(batch);
            var scope = new Scope(batch.Facility);
            var registration = One("policy", Key("campaign-scope", batch.Facility, batch.Issuer, batch.Campaign, batch.Round));
            Require(Current(registration), "unregistered-campaign-scope");
            var grant = Authorize("publisher", scope, Key(batch.Issuer, batch.Campaign, batch.Round));
            Require(registration.Text("actor") == actor.ToString("D"), "publisher-mismatch");
            var team = Id(grant.Text("team"), "team");
            var caseTeam = Id(registration.Text("team"), "campaign-reconciliation-team");
            var key = Key("batch", batch.Issuer, batch.Campaign, batch.Facility, batch.Round, batch.BatchId);
            Fence(key, scope);
            var previous = One("release", key);
            if (previous != null)
            {
                if (previous.Text("digest") == Hash(payload)) return Result(previous, previous.Text("state"));
                var changed = Review(Guid.Empty, scope, caseTeam, "changed-batch", key,
                    "Existing batch ID has a different fingerprint", previous.Id, "campaign-custodian");
                RegisterCampaignReview(changed, batch);
                return Result(previous, "review");
            }
            var receipts = new List<string>();
            var summary = new Dictionary<string, int>(StringComparer.Ordinal)
            {
                ["accepted"] = 0, ["replayed"] = 0, ["stale"] = 0, ["held"] = 0, ["withdrawn"] = 0
            };
            var releaseId = RecordId("release", key).ToString("D");
            foreach (var entry in batch.Entries)
            {
                var result = Admit(batch, entry, caseTeam, grant.Text("authorityref"));
                summary[result.State]++;
                receipts.Add(string.Join("|", entry.Id, entry.Revision.ToString(CultureInfo.InvariantCulture),
                    result.State == "accepted" ? "active" : result.State));
                Add("campaignreceipt", Key("batch-row", key, entry.Id), scope, team, Set("title", entry.Id,
                    "release", releaseId, "external", entry.Id, "revision", entry.Revision, "state", result.State,
                    "case", result.Application?.Id.ToString("D") ?? "", "reference", result.Application?.Text("title") ?? "",
                    "related", result.Exception?.Id.ToString("D") ?? "", "nextowner", result.Exception == null ? "" : "campaign-custodian",
                    "occurred", now));
            }
            var held = summary["held"] > 0;
            var row = Add("release", key, scope, team, Set("title", batch.BatchId, "digest", Hash(payload),
                "state", held ? "review" : "applied", "campaign", batch.Campaign, "round", batch.Round,
                "issuer", batch.Issuer, "count", batch.Count, "payload", string.Join("\n", receipts),
                "acceptedcount", summary["accepted"], "replayedcount", summary["replayed"], "stalecount", summary["stale"],
                "heldcount", summary["held"], "withdrawncount", summary["withdrawn"],
                "nextowner", held ? "campaign-custodian" : "", "occurred", now));
            return Result(row, held ? "review" : "applied");
        }

        private sealed class Admission
        {
            internal Admission(string state, Row application, Row exception = null)
            { State = state; Application = application; Exception = exception; }
            internal string State { get; }
            internal Row Application { get; }
            internal Row Exception { get; }
        }

        private void RegisterCampaignReview(Row review, CampaignBatch batch)
        {
            if (review.Version == null) review = Fetch("workitem", review.Id);
            if (review.Text("issuer") != "") return;
            store.Change(review, Set("issuer", batch.Issuer, "campaign", batch.Campaign, "round", batch.Round));
        }

        private Admission Admit(CampaignBatch batch, CampaignEntry entry, Guid team, string authority)
        {
            var scope = new Scope(batch.Facility, entry.Preferences.FirstOrDefault()?.Service ?? "",
                entry.Preferences.FirstOrDefault()?.Term ?? "");
            var key = SourceKey(batch, entry.Id);
            Fence(key, scope);
            var previous = One("source", key);
            var seq = entry.Revision.ToString(CultureInfo.InvariantCulture);
            var digest = Key(entry.WorkerRef, entry.State, seq, Key(entry.Preferences
                .Select(p => Key(p.Id, p.Service, p.Term, p.Supervision)).ToArray()));
            var revisionKey = Key("revision", key, seq);
            var observed = One("caseevent", revisionKey);
            var previousCase = previous == null ? null : CanonicalCase(Id(previous.Text("case"), "case"));
            if (previous != null && entry.Revision < previous.Number("sequence")) return new Admission("stale", previousCase);
            if (observed != null && observed.Text("digest") == digest) return new Admission("replayed", previousCase);
            if (previous == null && entry.State == "withdrawn")
            {
                var unknown = Review(Guid.Empty, scope, team, "campaign-reconciliation", revisionKey,
                    "Withdrawal has no admitted source", nextOwner: "campaign-custodian");
                RegisterCampaignReview(unknown, batch);
                return new Admission("held", null, unknown);
            }
            var item = CaseFor(key, scope, team);
            if (item.Text("state") == "archived")
            {
                var review = Review(item.Id, scope, team, "campaign-reconciliation", revisionKey,
                    "Archived application requires a retention disposition", nextOwner: "campaign-custodian");
                RegisterCampaignReview(review, batch);
                return new Admission("held", item, review);
            }
            var reopening = previous == null ? null : One("caseevent", Key("reopen", key,
                previous.Number("sequence").ToString(CultureInfo.InvariantCulture), seq));
            if (observed != null || (previous?.Text("state") == "withdrawn" && entry.State == "active" && reopening == null)
                || (previous != null && previous.Text("reference") != entry.WorkerRef))
            {
                var review = Review(item.Id, scope, team, "campaign-reconciliation", revisionKey,
                    "Conflicting source revision, worker reference or reopening", nextOwner: "campaign-custodian");
                RegisterCampaignReview(review, batch);
                return new Admission("held", item, review);
            }
            var fields = Set("state", entry.State, "sequence", entry.Revision, "digest", digest,
                "payload", string.Join("\n", entry.Preferences.Select(p => string.Join("|", p.Id, p.Service, p.Term, p.Supervision))));
            if (previous == null)
            {
                fields["title"] = "Campaign application";
                fields["kind"] = "campaign";
                fields["case"] = item.Id.ToString("D");
                fields["external"] = entry.Id;
                fields["reference"] = entry.WorkerRef;
                fields["campaign"] = batch.Campaign;
                fields["round"] = batch.Round;
                fields["issuer"] = batch.Issuer;
                Add("source", key, scope, team, fields);
            }
            else store.Change(previous, fields);
            Add("caseevent", revisionKey, scope, team, Set("title", "Campaign revision " + seq,
                "kind", "campaign-revision", "target", item.Id.ToString("D"), "state", entry.State,
                "digest", digest, "sequence", entry.Revision, "occurred", now, "reference", entry.Id,
                "payload", fields["payload"], "actor", actor.ToString("D"), "authorityref", authority));
            foreach (var preference in store.Find("campaignchoice", Set("sourcekey", key, "state", "active")))
                store.Change(preference, Set("state", entry.State == "withdrawn" ? "withdrawn" : "superseded"));
            foreach (var choice in entry.Preferences)
                Add("campaignchoice", Key("campaign-choice", key, choice.Id, seq), new Scope(batch.Facility, choice.Service, choice.Term),
                    Id(item.Text("team"), "case-team"), Set("title", choice.Id, "external", choice.Id, "case", item.Id.ToString("D"),
                        "sourcekey", key, "supervision", choice.Supervision, "revision", entry.Revision, "state", "active"));
            var currentCase = Fetch("case", item.Id);
            var currentChanges = Set("sourcerevision", currentCase.Number("sourcerevision") + 1);
            if (currentCase.Text("decision") == "approved" || currentCase.Text("decision") == "declined")
                Review(item.Id, Scope.Of(currentCase), Id(currentCase.Text("team"), "case-team"),
                    "changed-source-after-decision", revisionKey, "Reconcile this source revision with the recorded decision");
            if (entry.State == "withdrawn" && store.Find("source", Set("case", item.Id.ToString("D"), "state", "active")).Count == 0)
                currentChanges["state"] = "withdrawn";
            else if (entry.State == "active" && !CaseOpen(currentCase))
            {
                currentChanges["state"] = "open";
                if (currentCase.Text("service") == "")
                {
                    currentChanges["service"] = scope.Service;
                    currentChanges["term"] = scope.Term;
                }
            }
            store.Change(currentCase, currentChanges);
            ReconcileCapacity(currentCase);
            return new Admission(entry.State == "withdrawn" ? "withdrawn" : "accepted", item);
        }
    }
}
