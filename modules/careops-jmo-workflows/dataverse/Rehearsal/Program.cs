// SPDX-License-Identifier: Apache-2.0
using System.Reflection;
using System.Text.Json;
using Jmo.Dataverse;
using static Jmo.Dataverse.Values;

if (args is ["assembly", var file])
{
    Console.WriteLine(AssemblyName.GetAssemblyName(file).FullName);
    return;
}

var owner = RecordId("fixture", "intake");
var worker = RecordId("fixture", "worker");
var manager = RecordId("fixture", "manager");
var delegateId = RecordId("fixture", "delegate");
var supervisor = RecordId("fixture", "supervisor");
var digest = Hash("fictional edition");
const string submit = "jmow_SubmitIntake";
const string campaign = "jmow_ImportCampaign";
const string apply = "jmow_ApplyCaseAction";
var passed = 0;

void Check(string name, bool valid)
{
    if (!valid) throw new InvalidOperationException(name);
    passed++;
    Console.WriteLine("PASS " + name);
}

bool Denied(Action run, string reason)
{
    try { run(); }
    catch (Rejected r) { return r.Message == reason; }
    return false;
}

Ledger Base()
{
    var x = new Ledger();
    foreach (var role in new[] { "intake", "workforce", "publisher", "custodian", "allocator", "education", "registration", "hr", "reporting" })
        x.Give(owner, role);
    x.Give(manager, "manager", service: "medical");
    x.Give(delegateId, "delegate");
    x.Give(supervisor, "supervisor", team: Ledger.SupervisorTeam);
    x.Seed("policy", Key("campaign-scope", "river", "publisher", "annual", "first"),
        "actor", owner.ToString("D"), "team", Ledger.Team.ToString("D"), "state", "approved",
        "start", Ledger.Now.AddDays(-1), "end", Ledger.Now.AddDays(90));
    x.Seed("policy", Key("supervision-scope", "river", "medical", "term-one"),
        "team", Ledger.SupervisorTeam.ToString("D"), "state", "approved",
        "start", Ledger.Now.AddDays(-1), "end", Ledger.Now.AddDays(90));
    return x;
}

Guid Intake(Ledger l) => l.NewDraft("intake", owner, "facility", "river", "service", "medical",
    "term", "term-one", "contact", "fictional@example.invalid", "supervision", "requested");

Guid Batch(Ledger l, string id, int revision, bool withdraw = false, string applicant = "person-one", int count = 1,
    string service = "medical", bool additional = false)
{
    var preferences = withdraw ? Array.Empty<object>() : new object[] {
        new { id = "first-choice", service, term = "term-one", supervision = "requested" }
    };
    if (additional) preferences = preferences.Append(new { id = "second-choice", service = "surgical",
        term = "term-two", supervision = "not-requested" }).ToArray();
    var payload = JsonSerializer.Serialize(new
    {
        contract = "jmo-campaign/2", batchId = id, issuer = "publisher", campaign = "annual", facility = "river",
        round = "first", expectedCount = count, applications = new[]
        {
            new { id = "application-one", workerRef = applicant, revision,
                state = withdraw ? "withdrawn" : "active", preferences }
        }
    });
    return l.NewDraft("batch", owner, "facility", "river", "payload", payload);
}

Guid Request(Ledger l, Guid user, string action, Guid subject, params object[] rest) =>
    l.NewDraft("request", user, new object[] { "action", action, "subject", subject.ToString("D"),
        "reason", "Fictional rehearsal" }.Concat(rest).ToArray());

var local = Base();
var draft = Intake(local);
Check("only the dedicated CLI directive dispatches the existing draft commands",
    Engine.DraftUpdateCommand("jmow_intake", "submit") == null &&
    Engine.DraftUpdateCommand("jmow_intake", "submit-cli") == submit &&
    Engine.DraftUpdateCommand("jmow_batch", "submit-cli") == campaign &&
    Engine.DraftUpdateCommand("jmow_request", "submit-cli") == apply);
var existingFields = Set("jmow_contact", "fictional@example.invalid", "ownerid", owner);
object SavedField(string field) => existingFields.GetValueOrDefault(field);
Engine.RequireSavedDraftFields("jmow_intakeid", SavedField,
    Set("jmow_intakeid", draft, "jmow_submit", "submit-cli", "modifiedon", Ledger.Now,
        "jmow_contact", "fictional@example.invalid", "ownerid", owner));
Check("CLI submission requires a saved draft without simultaneous field edits",
    Denied(() => Engine.RequireSavedDraftFields("jmow_intakeid", SavedField,
        Set("jmow_contact", "changed@example.invalid")), "save-draft-before-cli-submit") &&
    Denied(() => Engine.RequireSavedDraftFields("jmow_intakeid", SavedField,
        Set("ownerid", worker)), "save-draft-before-cli-submit") &&
    Denied(() => Engine.DraftUpdateCommand("jmow_case", "submit-cli"), "unknown-command"));
Check("another actor cannot submit a saved draft", Denied(() => local.Execute(worker, submit, draft), "request-actor-mismatch"));
var ownerPolicy = new Row("policy", Guid.Empty, Set("state", "approved", "kind", "operator-owner",
    "choice", "fictional", "facility", "river", "actor", owner.ToString("D"), "team", owner.ToString("D"),
    "reference", "fictional-pilot-approval", "start", Ledger.Now, "end", Ledger.Now.AddDays(1)));
Engine.RequirePilotOwner(ownerPolicy, "river", owner, Ledger.Now);
Check("pilot ownership is limited to the approved fictional scope, actor and period",
    Denied(() => Engine.RequirePilotOwner(null, "river", owner, Ledger.Now), "approved-pilot-owner-required") &&
    Denied(() => Engine.RequirePilotOwner(ownerPolicy, "river", worker, Ledger.Now), "approved-pilot-owner-required") &&
    Denied(() => Engine.RequirePilotOwner(ownerPolicy, "elsewhere", owner, Ledger.Now), "approved-pilot-owner-required") &&
    Denied(() => Engine.RequirePilotOwner(ownerPolicy, "river", owner, Ledger.Now.AddDays(1)), "approved-pilot-owner-required"));
var parallel = Task.WhenAll(Enumerable.Range(0, 2).Select(_ => Task.Run(() => local.Execute(owner, submit, draft)))).Result;
var first = parallel[0];
Check("competing draft replays commit one application and one receipt",
    parallel[1].Record == first.Record && parallel[1].Receipt == first.Receipt && local.All("case").Length == 1 &&
    (Guid)local.All("sourcefence").Single().Fields["owner"] == Guid.Empty);
Check("capacity task goes to its separate team", (Guid)local.All("workitem").Single().Fields["owner"] == Ledger.SupervisorTeam);
local.Change(local.Get("intake", draft), Set("contact", "changed@example.invalid"));
var changed = local.Execute(owner, submit, draft);
Check("changed answers open one review and preserve original", changed.Status == "review" &&
    local.Execute(owner, submit, draft).Receipt == changed.Receipt &&
    local.All("source").Single().Text("contact") == "fictional@example.invalid" &&
    local.Get("receipt", changed.Receipt).Text("state") == "review" && changed.Receipt != first.Receipt);
var failed = Intake(local);
local.FailBeforeReceipt = true;
try { local.Execute(owner, submit, failed); throw new Exception("failure injection did not fire"); }
catch (InvalidOperationException e) when (e.Message == "fictional-transaction-failure") { }
local.FailBeforeReceipt = false;
Check("failed transaction rolls back, exact draft retries", local.All("case").Length == 1 &&
    local.Execute(owner, submit, failed).Record != first.Record && local.All("case").Length == 2);

var cutover = Base();
var formSource = RecordId("fixture", "legacy-form");
Guid Legacy(string response, string contact) => cutover.NewDraft("intake", owner, "facility", "river", "service", "medical",
    "term", "term-one", "contact", contact, "supervision", "requested", "sourceuuid", formSource.ToString("D"),
    "responseid", response, "legacyref", "fictional-form-application-17");
Check("Forms cutover fails closed without registered source authority", Denied(() => cutover.Execute(owner, submit,
    Legacy("17", "fictional@example.invalid")), "approved-forms-cutover-required") && cutover.All("case").Length == 0);
cutover.Seed("policy", Key("forms-cutover", formSource.ToString("D")), "state", "approved", "facility", "river",
    "actor", owner.ToString("D"), "edition", "map-one", "digest", digest, "reference", "fictional-old-writer-closed",
    "start", Ledger.Now.AddDays(-1), "end", Ledger.Now.AddDays(90));
var imported = cutover.Execute(owner, submit, Legacy("17", "fictional@example.invalid"));
var repeated = cutover.Execute(owner, submit, Legacy("017", "fictional@example.invalid"));
Check("the registered Forms response keeps one case across different saved drafts", imported.Record == repeated.Record &&
    repeated.Status == "replayed" && cutover.All("case").Length == 1 &&
    cutover.All("source").Single().Text("legacyref") == "fictional-form-application-17");
cutover.Execute(owner, submit, Legacy("17", "changed@example.invalid"));
cutover.Execute(owner, submit, Legacy("17", "changed@example.invalid"));
Check("legacy cutover conflicts preserve the first answers and one review", cutover.All("case").Length == 1 &&
    cutover.All("workitem").Count(row => row.Text("kind") == "changed-intake") == 1 &&
    cutover.All("source").Single().Text("contact") == "fictional@example.invalid");
cutover.Seed("policy", Key("intake-retention", "river"), "state", "approved", "start", Ledger.Now.AddDays(-1), "end", Ledger.Now.AddDays(30));
cutover.Execute(owner, apply, Request(cutover, owner, "workforce-archive", imported.Record, "sequence", 0));
Check("archive preserves source identity and prevents replay from reopening supervisor work", cutover.Execute(owner, submit,
    Legacy("17", "fictional@example.invalid")).Record == imported.Record && cutover.Get("case", imported.Record).Text("state") == "archived" &&
    cutover.All("workitem").All(row => row.Text("kind") != "supervision" || row.Text("state") != "open"));
cutover.Execute(owner, apply, Request(cutover, owner, "workforce-restore", imported.Record, "sequence", 1));
Check("authorised restore recovers the original case and one active supervisor task", cutover.Get("case", imported.Record).Text("state") == "open" &&
    cutover.All("workitem").Count(row => row.Text("kind") == "supervision" && row.Text("state") == "open") == 1);

void RegisterEvidence(Ledger ledger, Guid id) => ledger.Execute(owner, apply, Request(ledger, owner,
    "evidence-register", id, "edition", "one", "digest", digest, "evidence", "fictional/one"));

Guid Link(Ledger ledger, Guid canonicalCase, Guid localDraft, Guid otherCase = default) => Request(ledger, owner,
    "custodian-record-match", canonicalCase, "target", localDraft.ToString("D"), "issuer", "publisher",
    "campaign", "annual", "round", "first", "reference", "application-one", "edition", "one", "digest", digest,
    "evidence", "fictional/one", "related", otherCase.ToString("D"));

foreach (var localFirst in new[] { true, false })
{
    var match = Base();
    var localDraft = Intake(match);
    var batchDraft = Batch(match, "original", 1);
    if (localFirst) match.Execute(owner, submit, localDraft);
    else match.Execute(owner, campaign, batchDraft);
    var canonical = match.All("case").Single().Id;
    RegisterEvidence(match, canonical);
    match.Execute(owner, apply, Link(match, canonical, localDraft));
    if (localFirst) match.Execute(owner, campaign, batchDraft);
    else match.Execute(owner, submit, localDraft);
    Check("confirmed sources share one application " + (localFirst ? "local first" : "campaign first"),
        match.All("case").Single().Id == canonical && match.All("source").Length == 2 &&
        match.All("source").All(source => source.Text("case") == canonical.ToString("D")));
    var capacity = match.All("workitem").Where(row => row.Text("kind") == "supervision" && row.Text("state") == "open").ToArray();
    Check("one supervisor task for confirmed sources " + (localFirst ? "local first" : "campaign first"),
        capacity.Length == 1 && capacity[0].Number("count") == 2);
    match.Execute(owner, campaign, Batch(match, "matched-withdrawal", 2, true));
    Check("campaign withdrawal preserves the original local supervisor task", match.Get("workitem", capacity[0].Id).Text("state") == "open" &&
        match.Get("workitem", capacity[0].Id).Number("count") == 1);
}

var late = Base();
var lateDraft = Intake(late);
var retained = late.Execute(owner, submit, lateDraft).Record;
late.Execute(owner, campaign, Batch(late, "independent", 1));
var related = late.All("case").Single(row => row.Id != retained).Id;
RegisterEvidence(late, retained);
Check("a late match requires both exact existing cases", Denied(() => late.Execute(owner, apply,
    Link(late, retained, lateDraft, retained)), "related-case-mismatch"));
var lateResult = late.Execute(owner, apply, Link(late, retained, lateDraft, related));
var reviewId = late.All("workitem").Single(item => item.Text("kind") == "late-match").Id;
Check("late match creates a disposition and preserves both application histories", lateResult.Status == "review" &&
    late.All("case").Length == 2 && late.Get("caseevent", lateResult.Record).Text("related") == related.ToString("D"));
late.Execute(owner, apply, Request(late, owner, "custodian-acknowledge", retained, "target", reviewId.ToString("D"),
    "sequence", 0, "end", Ledger.Now.AddDays(2), "reference", "fictional-ack"));
Check("custodian acknowledges the same review without erasing its history", late.Get("workitem", reviewId).Text("state") == "open" &&
    late.All("caseevent").Any(row => row.Text("kind") == "custodian-acknowledge" && row.Text("target") == reviewId.ToString("D")));
var latePair = late.All("match").Single();
late.Execute(owner, apply, Request(late, owner, "custodian-close-match", retained, "target", latePair.Id.ToString("D"),
    "related", related.ToString("D"), "sequence", 0, "choice", "consolidate", "edition", "one", "digest", digest,
    "evidence", "fictional/one"));
Check("authorised late match closes to one active case and one supervisor task", late.All("case").Length == 2 &&
    late.Get("case", related).Text("redirect") == retained.ToString("D") &&
    late.All("source").All(row => row.Text("case") == retained.ToString("D")) &&
    late.Get("workitem", reviewId).Text("state") == "resolved" &&
    late.All("workitem").Count(row => row.Text("kind") == "supervision" && row.Text("state") == "open") == 1);

var changes = Base();
var initial = Batch(changes, "first-release", 1, additional: true);
var batch = changes.Execute(owner, campaign, initial);
Check("identical campaign release replays", changes.Execute(owner, campaign, initial).Receipt == batch.Receipt);
Check("campaign receipt traces the application identity, edition and outcome",
    changes.Get("release", batch.Record).Text("payload") == "application-one|1|active");
Check("campaign receipt exposes a case link and outcome count with individually scoped preferences",
    changes.Get("release", batch.Record).Number("acceptedcount") == 1 &&
    changes.All("campaignreceipt").Single().Text("case") == changes.All("case").Single().Id.ToString("D") &&
    changes.All("campaignchoice").Select(row => row.Text("service")).Order().SequenceEqual(new[] { "medical", "surgical" }));
Check("changed bytes under the same batch ID are held", changes.Execute(owner, campaign,
    Batch(changes, "first-release", 1, applicant: "another-person")).Status == "review");
Check("wrong manifest count is rejected", Denied(() => changes.Execute(owner, campaign,
    Batch(changes, "wrong-count", 1, count: 2)), "campaign-count-mismatch"));
changes.Execute(owner, campaign, Batch(changes, "correction", 2));
Check("campaign correction supersedes both earlier choices and leaves one current preference",
    changes.All("campaignchoice").Count(row => row.Text("state") == "superseded") == 2 &&
    changes.All("campaignchoice").Count(row => row.Text("state") == "active") == 1);
changes.Execute(owner, campaign, Batch(changes, "withdrawal", 3, true));
changes.Execute(owner, campaign, Batch(changes, "stale-release", 2));
Check("revision history and withdrawal survive stale replay",
    changes.All("case").Single().Text("state") == "withdrawn" &&
    changes.All("source").Single().Number("sequence") == 3 &&
    changes.All("workitem").All(row => row.Text("kind") != "supervision" || row.Text("state") != "open"));
Check("withdrawn source needs exact reopening authority", changes.Execute(owner, campaign,
    Batch(changes, "unapproved-reopening", 4)).Status == "review");
var withdrawn = changes.All("case").Single().Id;
var withdrawnSource = changes.All("source").Single().Id;
RegisterEvidence(changes, withdrawn);
Guid Reopen(int expected, int revision) => Request(changes, owner, "custodian-authorise-reopen", withdrawn,
    "target", withdrawnSource.ToString("D"), "sequence", expected, "revision", revision, "edition", "one",
    "digest", digest, "evidence", "fictional/one");
Check("reopening guards the exact withdrawn revision", Denied(() => changes.Execute(owner, apply, Reopen(2, 4)), "stale-record-version"));
changes.Execute(owner, apply, Reopen(3, 4));
Check("reopening awaits publication and admits only the authorised version", changes.All("case").Single().Text("state") == "withdrawn" &&
    changes.Execute(owner, campaign, Batch(changes, "wrong-version", 5)).Status == "review" &&
    changes.Execute(owner, campaign, Batch(changes, "approved-reopening", 4)).Status == "applied" &&
    changes.All("case").Single().Text("state") == "open" && changes.All("source").Single().Number("sequence") == 4);

var caseId = first.Record;
var ownTask = local.All("workitem").First(row => row.Text("kind") == "supervision" && row.Text("case") == caseId.ToString("D"));
var wrongActor = RecordId("fixture", "wrong-service");
local.Give(wrongActor, "supervisor", service: "surgical");
Check("wrong service cannot confirm capacity", Denied(() => local.Execute(wrongActor, apply,
    Request(local, wrongActor, "supervisor-confirm", caseId, "target", ownTask.Id.ToString("D"), "sequence", 0)),
    "target-or-authority-unavailable"));
local.Execute(supervisor, apply, Request(local, supervisor, "supervisor-return", caseId,
    "target", ownTask.Id.ToString("D"), "sequence", 0));
Check("capacity returns to workforce queue", local.All("workitem").Any(row => row.Text("kind") == "capacity-return"));
local.Give(worker, "worker");
Check("worker wildcard cannot access another case", Denied(() => local.Execute(worker, apply,
    Request(local, worker, "worker-correction", caseId)), "target-or-authority-unavailable"));
local.Give(worker, "worker", subject: caseId.ToString("D"));
local.Execute(worker, apply, Request(local, worker, "worker-correction", caseId));
Check("worker correction uses the same case", local.All("workitem").Any(row =>
    row.Text("kind") == "worker-correction" && row.Text("case") == caseId.ToString("D")));
RegisterEvidence(local, caseId);
local.Execute(manager, apply, Request(local, manager, "manager-recommend", caseId, "sequence", 0,
    "edition", "one", "digest", digest, "evidence", "fictional/one", "choice", "recommend"));
Check("delegate decision requires the exact evidence fingerprint", Denied(() => local.Execute(delegateId,
    apply, Request(local, delegateId, "delegate-approve", caseId, "sequence", 1, "edition", "one", "digest",
    Hash("other edition"), "evidence", "fictional/one")), "evidence-edition-mismatch"));
var approve = Request(local, delegateId, "delegate-approve", caseId, "sequence", 1,
    "edition", "one", "digest", digest, "evidence", "fictional/one");
var decline = Request(local, delegateId, "delegate-decline", caseId, "sequence", 1,
    "edition", "one", "digest", digest, "evidence", "fictional/one");
var decisionCount = 0;
Task.WaitAll(new[] { approve, decline }.Select(id => Task.Run(() => {
    try { local.Execute(delegateId, apply, id); Interlocked.Increment(ref decisionCount); }
    catch (Rejected e) when (e.Message == "stale-record-version") { }
})).ToArray());
Check("competing delegate decisions save only one next version", decisionCount == 1 && local.Get("case", caseId).Number("sequence") == 2);

var sourceChanged = Base();
sourceChanged.Execute(owner, campaign, Batch(sourceChanged, "recommendation-source", 1));
var sourceChangedId = sourceChanged.All("case").Single().Id;
RegisterEvidence(sourceChanged, sourceChangedId);
sourceChanged.Execute(manager, apply, Request(sourceChanged, manager, "manager-recommend", sourceChangedId,
    "sequence", 0, "edition", "one", "digest", digest, "evidence", "fictional/one", "choice", "recommend"));
sourceChanged.Execute(owner, campaign, Batch(sourceChanged, "revised-recommendation-source", 2));
Check("decision holds when the campaign changes after recommendation", Denied(() => sourceChanged.Execute(delegateId, apply,
    Request(sourceChanged, delegateId, "delegate-approve", sourceChangedId, "sequence", 1, "edition", "one",
        "digest", digest, "evidence", "fictional/one")), "evidence-requires-current-source-revision"));
var secondDigest = Hash("revised fictional edition");
sourceChanged.Execute(owner, apply, Request(sourceChanged, owner, "evidence-register", sourceChangedId,
    "edition", "two", "digest", secondDigest, "evidence", "fictional/two"));
sourceChanged.Execute(manager, apply, Request(sourceChanged, manager, "manager-recommend", sourceChangedId,
    "sequence", 1, "edition", "two", "digest", secondDigest, "evidence", "fictional/two", "choice", "recommend"));
sourceChanged.Execute(delegateId, apply, Request(sourceChanged, delegateId, "delegate-approve", sourceChangedId,
    "sequence", 2, "edition", "two", "digest", secondDigest, "evidence", "fictional/two"));
Check("fresh evidence and recommendation restore the decision path", sourceChanged.Get("case", sourceChangedId).Text("decision") == "approved" &&
    sourceChanged.Get("case", sourceChangedId).Text("digest") == secondDigest);

var returnedCase = Base();
var returnedId = returnedCase.Execute(owner, submit, Intake(returnedCase)).Record;
RegisterEvidence(returnedCase, returnedId);
returnedCase.Execute(manager, apply, Request(returnedCase, manager, "manager-recommend", returnedId,
    "sequence", 0, "edition", "one", "digest", digest, "evidence", "fictional/one", "choice", "recommend"));
var returnedDecision = returnedCase.Execute(delegateId, apply, Request(returnedCase, delegateId, "delegate-return", returnedId,
    "sequence", 1, "edition", "one", "digest", digest, "evidence", "fictional/one"));
returnedCase.Execute(owner, apply, Request(returnedCase, owner, "evidence-register", returnedId,
    "edition", "two", "digest", secondDigest, "evidence", "fictional/two"));
returnedCase.Execute(manager, apply, Request(returnedCase, manager, "manager-recommend", returnedId,
    "sequence", 2, "edition", "two", "digest", secondDigest, "evidence", "fictional/two", "choice", "recommend"));
returnedCase.Execute(delegateId, apply, Request(returnedCase, delegateId, "delegate-approve", returnedId,
    "sequence", 3, "edition", "two", "digest", secondDigest, "evidence", "fictional/two"));
Check("a delegate return and later approval retain both evidence editions on one case", returnedCase.All("case").Length == 1 &&
    returnedCase.Get("caseevent", returnedDecision.Record).Text("edition") == "one" &&
    returnedCase.Get("caseevent", returnedDecision.Record).Text("reason") != "" &&
    returnedCase.Get("case", returnedId).Text("decision") == "approved" && returnedCase.Get("case", returnedId).Text("edition") == "two");

#if PLACEMENTS
sourceChanged.Give(worker, "worker", subject: sourceChangedId.ToString("D"));
sourceChanged.Seed("policy", Key("worker-profile", "river", "jmo"), "state", "approved",
    "start", Ledger.Now.AddDays(-2), "end", Ledger.Now.AddDays(90));
Guid AppointmentRequest(int sequence) => Request(sourceChanged, owner, "appointment-link-worker", sourceChangedId,
    "sequence", sequence, "choice", "jmo", "edition", "two", "digest", secondDigest, "evidence", "fictional/two",
    "reference", "fictional-appointment");
Check("a decision without accepted offer cannot create a Worker", Denied(() => sourceChanged.Execute(owner, apply,
    AppointmentRequest(3)), "accepted-appointment-required"));
foreach (var (action, sequence, author) in new[] { ("offer-prepared", 3, owner), ("offer-released", 4, owner), ("offer-accepted", 5, worker) })
    sourceChanged.Execute(author, apply, Request(sourceChanged, author, action, sourceChangedId,
        "sequence", sequence, "edition", "two", "digest", secondDigest, "evidence", "fictional/two", "reference", "fictional-offer"));
var joined = sourceChanged.Execute(owner, apply, AppointmentRequest(6));
var joinedReplay = sourceChanged.Execute(owner, apply, AppointmentRequest(6));
Check("accepted appointment creates one traceable Worker pending readiness", joined.Record == joinedReplay.Record &&
    sourceChanged.All("workerlink").Single().Text("worker") == joined.Record.ToString("D") &&
    sourceChanged.Get("worker", joined.Record).Text("state") == "pending");
sourceChanged.Execute(owner, apply, Request(sourceChanged, owner, "worker-verify", joined.Record, "choice", "verified",
    "sequence", 0, "reference", "fictional-readiness", "digest", digest, "end", Ledger.Now.AddDays(60)));
Check("separate readiness evidence activates the Worker with its expiry", sourceChanged.Get("worker", joined.Record).Text("state") == "active" &&
    sourceChanged.Get("worker", joined.Record).Date("end") == Ledger.Now.AddDays(60));

var stage = Base();
var start = Ledger.Now.AddDays(1);
var end = start.AddDays(28);
Guid Worker(string key) => stage.Seed("worker", key, "state", "active", "facility", "river",
    "eligibility", "verified", "digest", digest, "sequence", 0);
var w1 = Worker("first-worker");
var w2 = Worker("second-worker");
stage.Give(worker, "worker", subject: w1.ToString("D"));
var workerTwo = RecordId("fixture", "second-worker");
stage.Give(workerTwo, "worker", subject: w2.ToString("D"));
var splitTerm = Base();
var splitWorker = splitTerm.Seed("worker", "split-term-worker", "state", "active", "facility", "river",
    "eligibility", "verified", "digest", digest, "sequence", 0);
Guid SplitSlot(string key) => splitTerm.Seed("slot", key, "facility", "river", "term", "term-one",
    "service", "medical", "eligibility", "verified", "state", "approved", "digest", digest,
    "edition", "one", "sequence", 0, "capacity", 1000, "supervision", "confirmed",
    "start", start, "end", end, "supervisor", supervisor.ToString("D"));
Guid SplitProposal(Guid target, DateTime from, int fte) => splitTerm.Execute(owner, apply,
    Request(splitTerm, owner, "placement-propose", splitWorker, "target", target.ToString("D"),
        "start", from, "end", end, "fte", fte)).Record;
Outcome ConfirmSplit(Guid assignment) => splitTerm.Execute(owner, apply,
    Request(splitTerm, owner, "placement-confirm", assignment, "sequence", 0));
var firstSplit = SplitProposal(SplitSlot("split-first"), start, 600);
var secondSplit = SplitProposal(SplitSlot("split-second"), start, 400);
var overflowSlot = SplitSlot("split-overflow");
var overflow = SplitProposal(overflowSlot, start, 100);
Check("split FTE reaches one worker's limit across two separate placements",
    ConfirmSplit(firstSplit).Status == "applied" && ConfirmSplit(secondSplit).Status == "applied" &&
    ConfirmSplit(overflow).Status == "review" &&
    splitTerm.All("assignment").Where(row => row.Text("state") == "confirmed").Sum(row => row.Number("fte")) == 1000);

var releaseDate = start.AddDays(14);
splitTerm.Execute(owner, apply, Request(splitTerm, owner, "placement-release", secondSplit,
    "sequence", 1, "start", releaseDate));
var endedSplit = splitTerm.Get("assignment", secondSplit);
Check("a mid-term cancellation preserves the earlier interval and queues roster reconciliation",
    endedSplit.Date("start") == start && endedSplit.Date("released") == releaseDate &&
    endedSplit.Text("rosterstate") == "pending-reconciliation");
var afterRelease = SplitProposal(overflowSlot, releaseDate, 400);
Check("released FTE is available from the effective date and retained in the earlier interval",
    ConfirmSplit(afterRelease).Status == "applied" && splitTerm.Get("assignment", afterRelease).Date("start") == releaseDate &&
    splitTerm.Get("assignment", secondSplit).Date("released") == releaseDate);
splitTerm.Execute(owner, apply, Request(splitTerm, owner, "placement-record-roster", secondSplit,
    "sequence", 2, "choice", "matched", "reference", "fictional-roster-reconciliation"));
Check("the cancelled split keeps its roster reconciliation receipt",
    splitTerm.Get("assignment", secondSplit).Text("rosterstate") == "matched" &&
    splitTerm.Get("assignment", secondSplit).Text("rostereference") == "fictional-roster-reconciliation");

var round = stage.Seed("round", "local-round", "facility", "river", "term", "term-one",
    "end", end, "state", "open");
var slot = stage.Seed("slot", "one-slot", "facility", "river", "term", "term-one", "service", "medical",
    "eligibility", "verified", "state", "approved", "digest", digest, "edition", "one", "round", round.ToString("D"),
    "sequence", 0, "capacity", 1000, "supervision", "confirmed", "start", start, "end", end,
    "supervisor", supervisor.ToString("D"));
var pref = Request(stage, worker, "placement-preference", w1, "target", round.ToString("D"), "choice", slot.ToString("D"));
Check("one ranked preference edition per worker and round", stage.Execute(worker, apply, pref).Record ==
    stage.Execute(worker, apply, pref).Record && stage.All("preference").Length == 1);
Guid Proposal(Guid w, int fte) => stage.Execute(owner, apply, Request(stage, owner, "placement-propose", w,
    "target", slot.ToString("D"), "start", start, "end", end, "fte", fte)).Record;
var assessmentAssignment = Proposal(w1, 600);
var contender = Proposal(w2, 600);
stage.Change(stage.Get("slot", slot), Set("edition", "two"));
Check("a proposal cannot use superseded slot approval", Denied(() => stage.Execute(owner, apply,
    Request(stage, owner, "placement-confirm", assessmentAssignment, "sequence", 0)), "slot-approval-changed"));
stage.Change(stage.Get("slot", slot), Set("edition", "one"));
var confirms = Task.WhenAll(new[] { assessmentAssignment, contender }.Select(id => Task.Run(() =>
    stage.Execute(owner, apply, RequestThreadSafe(id))))).Result;
Guid RequestThreadSafe(Guid id)
{
    lock (stage) return Request(stage, owner, "placement-confirm", id, "sequence", 0);
}
Check("competing allocation leaves one capacity reservation and one review",
    confirms.Count(row => row.Status == "applied") == 1 && confirms.Count(row => row.Status == "review") == 1 &&
    stage.All("assignment").Count(row => row.Text("state") == "confirmed") == 1);
var allocationReview = stage.All("workitem").Single(row => row.Text("kind") == "allocation-capacity");
stage.Execute(owner, apply, Request(stage, owner, "workforce-resolve", allocationReview.Id, "sequence", 0));
Check("workforce can close a rotation exception with its own reference", stage.Get("workitem", allocationReview.Id).Text("state") == "resolved" &&
    stage.Get("workitem", allocationReview.Id).Text("subject").Length == 36);
var accepted = stage.All("assignment").Single(row => row.Text("state") == "confirmed");
var receivingWorker = accepted.Text("worker") == w1.ToString("D") ? worker : workerTwo;
stage.Execute(receivingWorker, apply, Request(stage, receivingWorker, "placement-respond", accepted.Id,
    "sequence", 1, "choice", "accepted"));
Check("worker response retained", stage.Get("assignment", accepted.Id).Text("response") == "accepted");

#if ASSESSMENTS
var review = stage.Execute(owner, apply, Request(stage, owner, "assessment-open", accepted.Id,
    "choice", "mid-term", "end", start.AddDays(12))).Record;
var replacement = RecordId("fixture", "replacement");
stage.Give(replacement, "supervisor", subject: accepted.Id.ToString("D"), service: "medical");
stage.Execute(owner, apply, Request(stage, owner, "assessment-reassign", review, "sequence", 0,
    "related", replacement.ToString("D")));
Check("superseded supervisor cannot sign", Denied(() => stage.Execute(supervisor, apply,
    Request(stage, supervisor, "assessment-sign", review, "sequence", 1,
        "edition", "one", "digest", digest, "reference", "fictional-report")), "current-supervisor-required"));
stage.Execute(replacement, apply, Request(stage, replacement, "assessment-sign", review, "sequence", 1,
    "edition", "one", "digest", digest, "reference", "fictional-report"));
stage.Execute(receivingWorker, apply, Request(stage, receivingWorker, "assessment-acknowledge", review, "sequence", 2));
Check("signed assessment edition survives worker acknowledgement", stage.Get("assessment", review).Text("digest") == digest &&
    stage.Get("assessment", review).Text("state") == "acknowledged");
Check("signed assessment cannot be reassigned", Denied(() => stage.Execute(owner, apply,
    Request(stage, owner, "assessment-reassign", review, "sequence", 3, "related", supervisor.ToString("D"))),
    "signed-edition-is-immutable"));

#if REGISTRATION
stage.Give(owner, "registration-reviewer");
stage.Give(owner, "registration-signer");
stage.Give(owner, "registration-board");
var actualStart = start.AddDays(2);
stage.Time = actualStart.AddDays(1);
Guid Policy(string path, int days, string basis, string suffix = "") => stage.Seed("policy", path + suffix, "kind", "registration-form", "facility", "river",
    "service", "medical", "term", "term-one", "pathway", path, "state", "approved", "start", Ledger.Now.AddDays(-2),
    "end", Ledger.Now.AddDays(100), "reference", "fictional-" + path + suffix, "edition", "edition-one", "digest", digest, "days", days,
    "basis", basis, "choice", "provider-and-practitioner");
var imgRule = Policy("img-standard", 15, "actual-start");
Check("registration actual-start obligations wait for roster and commencement evidence", Denied(() => stage.Execute(owner, apply,
    Request(stage, owner, "registration-open", accepted.Id, "target", imgRule.ToString("D"), "choice", "img-standard")),
    "verified-commencement-required"));
stage.Execute(owner, apply, Request(stage, owner, "placement-record-roster", accepted.Id, "sequence", 2,
    "choice", "matched", "reference", "fictional-roster-receipt"));
var commencement = Request(stage, owner, "placement-record-start", accepted.Id, "sequence", 3,
    "start", actualStart, "reference", "fictional-commencement");
var commencingWorker = Guid.Parse(accepted.Text("worker"));
stage.Change(stage.Get("worker", commencingWorker), Set("eligibility", "held"));
Check("commencement checks readiness again after roster confirmation", Denied(() => stage.Execute(owner, apply, commencement),
    "current-readiness-and-supervision-required"));
stage.Change(stage.Get("worker", commencingWorker), Set("eligibility", "verified"));
stage.Execute(owner, apply, commencement);
foreach (var (path, days) in new[] { ("intern", -3), ("img-competent-authority", 40), ("img-standard", 15) })
{
    var rule = path == "img-standard" ? imgRule : Policy(path, days, path == "intern" ? "planned-preparation" : "actual-start");
    var task = stage.Execute(owner, apply, Request(stage, owner, "registration-open", accepted.Id,
        "target", rule.ToString("D"), "choice", path)).Record;
    Check(path + " dates come from the approved basis and edition", stage.Get("registration", task).Date("end") ==
        (path == "intern" ? start : actualStart).AddDays(days));
    Check(path + " receipt requires the review", Denied(() => stage.Execute(owner, apply,
        Request(stage, owner, "registration-record-receipt", task, "sequence", 0, "edition", "edition-one",
            "digest", digest, "reference", "fictional-receipt")), "reviewed-registration-task-required"));
    stage.Execute(owner, apply, Request(stage, owner, "registration-review", task, "sequence", 0,
        "edition", "edition-one", "digest", digest));
    stage.Execute(owner, apply, Request(stage, owner, "registration-record-receipt", task, "sequence", 1,
        "edition", "edition-one", "digest", digest, "reference", "fictional-provider-receipt", "evidence", "fictional-signed-form",
        "artifactdigest", secondDigest));
    Check(path + " separates the signed form from the approved template edition", stage.Get("registration", task).Text("external") ==
        "fictional-provider-receipt" && stage.Get("registration", task).Text("artifactdigest") == secondDigest);
    Check(path + " Board outcome waits for the practitioner receipt", Denied(() => stage.Execute(owner, apply,
        Request(stage, owner, "registration-board-outcome", task, "sequence", 2, "edition", "edition-one", "digest", digest)),
        "registration-submissions-not-reconciled"));
    stage.Execute(receivingWorker, apply, Request(stage, receivingWorker, "registration-practitioner-receipt", task,
        "sequence", 2, "edition", "edition-one", "digest", digest, "reference", "fictional-practitioner-receipt"));
    stage.Execute(owner, apply, Request(stage, owner, "registration-board-outcome", task, "sequence", 3,
        "edition", "edition-one", "digest", digest, "reference", "fictional-board-outcome", "choice", "conditions",
        "evidence", "fictional-conditions", "start", actualStart));
    Check(path + " retained separate provider, practitioner and Board steps", stage.Get("registration", task).Text("boardstate") == "conditions" &&
        stage.Get("registration", task).Text("practitionerref") == "fictional-practitioner-receipt" &&
        stage.Get("registration", task).Text("conditionsref") == "fictional-conditions");
}
var followUpRule = Policy("intern", -1, "planned-preparation", "-follow-up");
var unsignedTask = stage.Execute(owner, apply, Request(stage, owner, "registration-open", accepted.Id,
    "target", followUpRule.ToString("D"), "choice", "intern")).Record;
#endif

var pendingReview = stage.Execute(owner, apply, Request(stage, owner, "assessment-open", accepted.Id,
    "choice", "end-term", "end", end)).Record;
var concern = stage.Execute(owner, apply, Request(stage, owner, "assessment-concern", pendingReview, "sequence", 0));
Check("a learning concern routes to medical education with the assessment reference", concern.Status == "review" &&
    stage.Get("workitem", concern.Record).Text("nextowner") == "medical-education" &&
    stage.Get("workitem", concern.Record).Text("subject") == pendingReview.ToString("D"));

var effective = start.AddDays(14);
var affectedWorker = Guid.Parse(accepted.Text("worker"));
stage.Execute(receivingWorker, apply, Request(stage, receivingWorker, "placement-availability", affectedWorker,
    "start", effective, "end", end, "choice", "unavailable"));
var currentAssignment = stage.Get("assignment", accepted.Id);
var revised = stage.Execute(owner, apply, Request(stage, owner, "placement-revise", accepted.Id,
    "target", slot.ToString("D"), "start", effective, "end", end, "fte", 600,
    "sequence", currentAssignment.Number("sequence"))).Record;
var blocked = stage.Execute(owner, apply, Request(stage, owner, "placement-confirm", revised, "sequence", 0));
Check("declared conflicting availability holds the revised placement", blocked.Status == "review" &&
    stage.Get("workitem", blocked.Record).Text("kind") == "placement-availability" &&
    stage.Get("assignment", revised).Text("state") == "proposed");
var exceptionRule = stage.Seed("policy", "availability-policy", "kind", "availability-exception", "state", "approved",
    "facility", "river", "service", "medical", "term", "term-one", "start", Ledger.Now.AddDays(-1), "end", end);
stage.Execute(owner, apply, Request(stage, owner, "placement-authorise-exception", revised, "sequence", 0,
    "target", exceptionRule.ToString("D"), "reference", "fictional-override-authority"));
stage.Execute(owner, apply, Request(stage, owner, "placement-confirm", revised, "sequence", 1));
Check("approved revision preserves the old interval and only reserves the new effective period", stage.Get("assignment", accepted.Id).Date("released") == effective &&
    stage.Get("assignment", accepted.Id).Text("replacement") == revised.ToString("D") &&
    stage.Get("assignment", revised).Text("state") == "confirmed" && stage.Get("assignment", revised).Text("rosterstate") == "pending-reconciliation");
Check("a revised placement holds open assessments and preserves signed assessments", stage.Get("assessment", pendingReview).Text("state") == "needs-replan" &&
    stage.Get("assessment", review).Text("state") == "acknowledged" && stage.Get("assessment", review).Text("digest") == digest);
#if REGISTRATION
Check("revised placement routes unfiled registration work and preserves three filed outcomes",
    stage.Get("registration", unsignedTask).Text("state") == "needs-replan" &&
    stage.Get("registration", unsignedTask).Text("replacement") == revised.ToString("D") &&
    stage.All("registration").Count(task => task.Text("state") == "board-recorded") == 3 &&
    stage.All("workitem").Any(row => row.Text("kind") == "registration-replan" && row.Text("nextowner") == "medical-administration"));
#endif
var replan = stage.Execute(owner, apply, Request(stage, owner, "assessment-replan", pendingReview, "sequence", 1, "end", end));
Check("education recreates the due work on the revised dated assignment", stage.Get("assessment", replan.Record).Text("assignment") == revised.ToString("D") &&
    stage.Get("assessment", pendingReview).Text("related") == replan.Record.ToString("D") &&
    stage.All("workitem").Single(row => row.Text("kind") == "assessment-replan").Text("state") == "resolved");

var reportingRule = stage.Seed("policy", "reporting-policy", "kind", "term-report", "state", "approved", "facility", "river",
    "service", "medical", "term", "term-one", "team", Ledger.Team.ToString("D"), "basis", "unique-workers-and-due-reviews",
    "start", Ledger.Now.AddDays(-1), "end", end.AddDays(60), "periodstart", start, "periodend", end.AddDays(1),
    "minimum", 2, "digest", digest, "edition", "fictional-policy", "reference", "fictional-reporting-rules");
Guid Report() => stage.Execute(owner, apply, Request(stage, owner, "report-refresh", reportingRule)).Record;
var initiallySuppressed = Report();
Check("two dated versions of one worker stay below the reporting threshold", stage.Get("termreport", initiallySuppressed).Text("state") == "suppressed" &&
    stage.Get("termreport", initiallySuppressed).Text("cohort") == "");
var secondSlot = stage.Seed("slot", "second-slot", "facility", "river", "term", "term-one", "service", "medical",
    "eligibility", "verified", "state", "approved", "digest", digest, "edition", "one", "round", round.ToString("D"),
    "sequence", 0, "capacity", 1000, "supervision", "confirmed", "start", start, "end", end,
    "supervisor", supervisor.ToString("D"));
var otherWorker = w1 == affectedWorker ? w2 : w1;
var otherProposal = stage.Execute(owner, apply, Request(stage, owner, "placement-propose", otherWorker,
    "target", secondSlot.ToString("D"), "start", start, "end", end, "fte", 800)).Record;
stage.Execute(owner, apply, Request(stage, owner, "placement-confirm", otherProposal, "sequence", 0));
var published = stage.Get("termreport", Report());
Check("approved report deduplicates Worker coverage and excludes superseded review tasks", published.Id == initiallySuppressed &&
    published.Text("state") == "published" && published.Number("cohort") == 2 && published.Number("reviewcount") == 2 &&
    published.Number("signedcount") == 1);
stage.Change(stage.Get("policy", reportingRule), Set("minimum", 3));
var suppressed = stage.Get("termreport", Report());
Check("republishing clears previous counts when the cohort must be suppressed", suppressed.Text("state") == "suppressed" &&
    suppressed.Text("cohort") == "" && suppressed.Text("reviewcount") == "" && suppressed.Text("signedcount") == "");
#endif
#endif
Console.WriteLine($"Verified {passed} fictional scenarios against the packaged command source.");
