// SPDX-License-Identifier: Apache-2.0
using Jmo.Dataverse;
using static Jmo.Dataverse.Values;

internal sealed class Ledger : IStore
{
    private Dictionary<(string Table, Guid Id), Row> rows = new();
    private readonly Dictionary<Guid, Guid> authors = new();
    private Guid caller;
    internal static readonly DateTime Now = new(2031, 1, 1, 0, 0, 0, DateTimeKind.Utc);
    internal static readonly Guid Team = RecordId("fixture", "workforce");
    internal static readonly Guid SupervisorTeam = RecordId("fixture", "supervision");
    internal bool FailBeforeReceipt;
    internal DateTime Time = Now;

    internal Guid Seed(string table, string key, params object[] fields) => Add(table, key, Team, true, Set(fields)).Id;

    internal Guid NewDraft(string table, Guid user, params object[] fields)
    {
        var id = Seed(table, Guid.NewGuid().ToString("D"), fields);
        authors[id] = user;
        return id;
    }

    internal void Give(Guid actor, string role, string subject = "*", string service = "*", string facility = "river", Guid? team = null)
    {
        Seed("authority", Guid.NewGuid().ToString("D"), "actor", actor.ToString("D"), "role", role,
            "facility", facility, "service", service, "term", "*", "subject", subject,
            "state", "approved", "authorityref", "fictional-authority", "start", Now.AddDays(-20),
            "end", Now.AddDays(365), "team", (team ?? Team).ToString("D"));
    }

    internal Outcome Execute(Guid actor, string command, Guid id)
    {
        lock (this)
        {
            var before = new Dictionary<(string, Guid), Row>(rows);
            caller = actor;
            try { return new Engine(this, caller, Time).Execute(command, id); }
            catch
            {
                rows = before;
                throw;
            }
        }
    }

    public Row Draft(string table, Guid id)
    {
        Require(authors.TryGetValue(id, out var user) && user == caller, "request-actor-mismatch");
        return Get(table, id) ?? throw new Rejected("draft-unavailable");
    }

    public Row Get(string table, Guid id) => rows.GetValueOrDefault((table, id));

    public IReadOnlyList<Row> Find(string table, IDictionary<string, object> fields) =>
        rows.Values.Where(row => row.Table == table && fields.All(x =>
            row.Fields.TryGetValue(x.Key, out var found) && Equals(found, x.Value))).ToArray();

    public Row Add(string table, string key, Guid owner, bool team, IDictionary<string, object> fields)
    {
        if (table == "receipt" && FailBeforeReceipt) throw new InvalidOperationException("fictional-transaction-failure");
        var values = new Dictionary<string, object>(fields) { ["key"] = key, ["owner"] = owner, ["teamowner"] = team };
        var row = new Row(table, RecordId(table, key), values, "1");
        rows.Add((table, row.Id), row);
        return row;
    }

    public void Change(Row previous, IDictionary<string, object> fields)
    {
        Require(rows[(previous.Table, previous.Id)].Version == previous.Version, "concurrent-write");
        var updated = new Dictionary<string, object>(previous.Fields);
        foreach (var pair in fields) updated[pair.Key] = pair.Value;
        rows[(previous.Table, previous.Id)] = new Row(previous.Table, previous.Id, updated,
            (int.Parse(previous.Version) + 1).ToString());
    }

    internal Row[] All(string table) => Find(table, Set()).ToArray();
}
