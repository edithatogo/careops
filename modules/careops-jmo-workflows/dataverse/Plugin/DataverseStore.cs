// SPDX-License-Identifier: Apache-2.0
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Microsoft.Xrm.Sdk;
using Microsoft.Xrm.Sdk.Messages;
using Microsoft.Xrm.Sdk.Query;

namespace Jmo.Dataverse
{
    internal sealed class DataverseStore : IStore
    {
        private readonly IOrganizationService caller;
        private readonly IOrganizationService writer;
        private readonly Guid actor;
        private readonly Entity draftUpdate;

        internal DataverseStore(IOrganizationService caller, IOrganizationService writer, Guid actor, Entity draftUpdate)
        {
            this.caller = caller;
            this.writer = writer;
            this.actor = actor;
            this.draftUpdate = draftUpdate;
        }

        internal static string Field(string name) => "jmow_" + name;

        public Row Draft(string table, Guid id)
        {
            var entity = caller.Retrieve(Field(table), id, new ColumnSet(true));
            Values.Require(entity.GetAttributeValue<EntityReference>("createdby")?.Id == actor
                && entity.GetAttributeValue<EntityReference>("ownerid")?.Id == actor, "request-actor-mismatch");
            if (draftUpdate != null)
                Engine.RequireSavedDraftFields(entity.LogicalName + "id", entity.GetAttributeValue<object>, draftUpdate.Attributes);
            return Read(entity);
        }

        public Row Get(string table, Guid id) =>
            Find(table, Values.Set(table + "id", id)).SingleOrDefault();

        public IReadOnlyList<Row> Find(string table, IDictionary<string, object> fields)
        {
            var query = new QueryExpression(Field(table))
            {
                ColumnSet = new ColumnSet(true),
                PageInfo = new PagingInfo { PageNumber = 1, Count = 500 }
            };
            foreach (var field in fields) query.Criteria.AddCondition(Field(field.Key), ConditionOperator.Equal, field.Value);
            query.AddOrder(Field(table + "id"), OrderType.Ascending);
            var output = new List<Row>();
            do
            {
                var page = writer.RetrieveMultiple(query);
                output.AddRange(page.Entities.Select(Read));
                if (!page.MoreRecords) return output;
                query.PageInfo.PageNumber++;
                query.PageInfo.PagingCookie = page.PagingCookie;
            } while (true);
        }

        public Row Add(string table, string key, Guid owner, bool team, IDictionary<string, object> fields)
        {
            var id = Values.RecordId(table, key);
            var entity = new Entity(Field(table), id);
            foreach (var field in fields) entity[Field(field.Key)] = field.Value;
            entity[Field("key")] = key;
            // Internal reservations use the service's default owner.
            if (owner != Guid.Empty)
                entity["ownerid"] = team ? ScopeOwner(owner, (string)fields["facility"])
                    : new EntityReference("systemuser", owner);
            writer.Create(entity);
            var saved = new Dictionary<string, object>(fields) { ["key"] = key };
            return new Row(table, id, saved);
        }

        public void Change(Row previous, IDictionary<string, object> fields)
        {
            Values.Require(!string.IsNullOrWhiteSpace(previous.Version), "missing-record-version");
            var entity = new Entity(Field(previous.Table), previous.Id) { RowVersion = previous.Version };
            foreach (var field in fields)
            {
                if (field.Key == "owner") entity["ownerid"] = ScopeOwner((Guid)field.Value, previous.Text("facility"));
                else entity[Field(field.Key)] = field.Value;
            }
            writer.Execute(new UpdateRequest
            {
                Target = entity,
                ConcurrencyBehavior = ConcurrencyBehavior.IfRowVersionMatches
            });
        }

        private EntityReference ScopeOwner(Guid owner, string facility)
        {
            if (owner != actor) return new EntityReference("team", owner);
            var key = Values.Key("operator-owner", facility, actor.ToString("D"));
            var policy = Find("policy", Values.Set("key", key)).SingleOrDefault();
            Engine.RequirePilotOwner(policy, facility, actor, DateTime.UtcNow);
            return new EntityReference("systemuser", actor);
        }

        private static Row Read(Entity entity)
        {
            var values = entity.Attributes.Where(field => field.Key.StartsWith("jmow_", StringComparison.Ordinal))
                .ToDictionary(field => field.Key.Substring(5), field => field.Value);
            var version = entity.RowVersion ?? (entity.Attributes.TryGetValue("versionnumber", out var v)
                ? Convert.ToString(v, CultureInfo.InvariantCulture) : null);
            return new Row(entity.LogicalName.Substring(5), entity.Id, values, version);
        }
    }

    public sealed class Commands : IPlugin
    {
        public void Execute(IServiceProvider services)
        {
            var context = (IPluginExecutionContext)services.GetService(typeof(IPluginExecutionContext));
            var factory = (IOrganizationServiceFactory)services.GetService(typeof(IOrganizationServiceFactory));
            try
            {
                var command = context.MessageName;
                Entity patch = null;
                Guid draft;
                if (command == "Update")
                {
                    Values.Require(context.InputParameters.TryGetValue("Target", out var target) && target is Entity,
                        "draft-update-required");
                    patch = (Entity)target;
                    command = Engine.DraftUpdateCommand(patch.LogicalName,
                        patch.GetAttributeValue<string>(DataverseStore.Field("submit")));
                    if (command == null) return;
                    Values.Require(context.Stage == 20 && patch.Id != Guid.Empty && patch.Id == context.PrimaryEntityId
                        && patch.LogicalName == context.PrimaryEntityName, "pre-operation-cli-submit-required");
                    draft = patch.Id;
                }
                else
                {
                    Values.Require(context.InputParameters.TryGetValue("DraftId", out var value) && value is Guid,
                        "draft-id-required");
                    draft = (Guid)value;
                }
                Values.Require(context.IsInTransaction && context.Mode == 0 && context.InitiatingUserId != Guid.Empty,
                    "transaction-and-actor-required");
                var store = new DataverseStore(factory.CreateOrganizationService(context.InitiatingUserId),
                    factory.CreateOrganizationService(null), context.InitiatingUserId, patch);
                var engine = new Engine(store, context.InitiatingUserId, DateTime.UtcNow);
                var result = engine.Execute(command, draft);
                if (patch != null)
                {
                    patch[DataverseStore.Field("submit")] = null;
                    return;
                }
                context.OutputParameters["Outcome"] = result.Status;
                context.OutputParameters["RecordId"] = result.Record;
                context.OutputParameters["ReceiptId"] = result.Receipt;
                context.OutputParameters["Reference"] = result.Reference;
            }
            catch (Rejected failure)
            {
                throw new InvalidPluginExecutionException(failure.Message);
            }
        }
    }
}
