"""SharePoint campaign receipt, approved identity and revision publication."""

from .contracts import BATCH, FORMS_PENDING, PREFERENCE, WORKER_NEXT
from .flows import (
    ALL,
    api,
    append,
    branch,
    checked_json,
    common,
    complete,
    compose,
    etag_available,
    first_row,
    list_params,
    lookup,
    loop,
    merge_item,
    param,
    problem,
    read_item,
    row_id,
    step,
    stop,
    supervisor_actions,
    unique_write,
)
from .target import INTAKE_RESOURCES
from .text_validation import record_formats

RECORD = "items('Each_application')"
REVISION = f"{RECORD}?['revision']"
STATE = f"coalesce({RECORD}?['state'],'active')"
CAMPAIGN_KEY = "@outputs('Campaign_key')"
CANONICAL_KEY = "@outputs('Canonical_key')"
REFERENCE = "@outputs('Application_reference')"
PIN = first_row("outputs('Rows_campaign_route')")
APPLICATION = "variables('CampaignApplication')"
REVISION_KEY = "@outputs('Revision_key')"
ROUTE_SNAPSHOT = "@string(outputs('Route_source'))"


def receipts(row, disposition):
    return append(
        "Results",
        {
            "applicationId": f"@{row}?['ApplicationId']",
            "sourceKey": CAMPAIGN_KEY,
            "canonicalKey": CANONICAL_KEY,
            "caseReference": REFERENCE,
            "campaignRevision": f"@{row}?['CurrentRevision']",
            "campaignState": f"@{row}?['CampaignState']",
            "disposition": disposition,
        },
    )


def may_advance(row):
    previous, state = f"{row}?['CurrentRevision']", f"{row}?['CampaignState']"
    return (
        f"and(greater({REVISION},{previous}),"
        f"or(and(equals({previous},0),equals({REVISION},1),equals({STATE},'active')),"
        f"and(greater({previous},0),or(not(equals({state},'withdrawn')),equals({STATE},'withdrawn')))))"
    )


def record_application(value):
    return step("SetVariable", inputs={"name": "CampaignApplication", "value": value})


def stage_preferences(after):
    entry = "items('Each_preference')"
    task_entry = "items('Each_campaign_task')"
    wanted = "outputs('Work_preferences')"
    id_suffix = f"if(equals({REVISION},1),'',concat('/r/',string({REVISION})))"
    metadata = {"CampaignKey": CAMPAIGN_KEY, "CampaignRevision": f"@{REVISION}"}

    def preference_key(pref):
        return f"@concat({CAMPAIGN_KEY[1:]},'/pref/',{pref}?['id'],{id_suffix})"

    preference = unique_write(
        "preference",
        "Preferences",
        preference_key(entry),
        f"@string({entry})",
        {
            "ApplicationId": f"@{APPLICATION}?['ID']",
            "Service": f"@{entry}?['service']",
            "Term": f"@{entry}?['term']",
            **metadata,
        },
        {},
        json_snapshot=True,
    )
    tasks = supervisor_actions(
        "preference_task",
        preference_key(task_entry),
        APPLICATION,
        f"@{task_entry}?['service']",
        f"@{task_entry}?['term']",
        metadata,
    )
    return {
        "Work_preferences": compose(
            f"@if(and({may_advance(PIN)},equals({APPLICATION}?['RecordState'],'Open'),equals({STATE},'active')),"
            f"{RECORD}?['preferences'],json('[]'))",
            after,
        ),
        "Each_preference": loop(wanted, preference, "Work_preferences"),
        "Service_supervision": step(
            "Query",
            "Each_preference",
            inputs={
                "from": f"@{wanted}",
                "where": "@and(equals(item()?['service'],body('Profile')?['service']),equals(item()?['supervision'],'requested'))",
            },
        ),
        "Each_campaign_task": loop(
            "if(equals(length(variables('Issues')),outputs('Issues_before_revision')),body('Service_supervision'),json('[]'))",
            tasks,
            "Service_supervision",
        ),
    }


def publish_revision(after):
    """Commit only after stage readback and fence concurrent publishers on the same row."""
    item_id = row_id("campaign_route")
    latest = "body('Get_publish_version')?['d']"
    final = "body('Read_published_version')?['d']"
    confirmed = "equals(length(variables('Issues')),outputs('Issues_before_revision'))"
    guard = (
        f"and(equals({latest}?['IntakeKey'],{CAMPAIGN_KEY[1:]}),"
        f"equals({latest}?['CanonicalKey'],{CANONICAL_KEY[1:]}),"
        f"equals(json({latest}?['SourceSnapshot']),outputs('Route_source')),"
        f"equals(coalesce({latest}?['ApplicationId'],{APPLICATION}?['ID']),{APPLICATION}?['ID']))"
    )
    saved_preferences = (
        f"or(equals({PIN}?['CurrentRevision'],{REVISION}),"
        f"equals(json(coalesce({final}?['CurrentPreferences'],'[]')),outputs('Work_preferences')))"
    )
    changed_fields = {
        "ApplicationId": f"@{APPLICATION}?['ID']",
        "CurrentRevision": f"@{REVISION}",
        "CurrentReceipt": REVISION_KEY,
        "CampaignState": f"@{STATE}",
        "CurrentPreferences": "@string(outputs('Work_preferences'))",
    }
    request = merge_item("CampaignRecords", item_id, latest, changed_fields, "campaign")
    request["Handle_merge_reply"] = compose("Read the saved revision.", {"Merge_campaign": ALL})
    ready = f"and({confirmed},not(equals({APPLICATION}?['ID'],null)))"
    publish_steps = {
        "Get_publish_version": read_item("CampaignRecords", item_id, None),
        "Try_advance_revision": branch(
            f"and({guard},{may_advance(latest)},{etag_available(latest)})",
            request,
            after="Get_publish_version",
        ),
        "Read_published_version": read_item("CampaignRecords", item_id, "Try_advance_revision"),
        "Confirm_publication": branch(
            f"and(equals({final}?['IntakeKey'],{CAMPAIGN_KEY[1:]}),"
            f"equals({final}?['CanonicalKey'],{CANONICAL_KEY[1:]}),"
            f"equals({final}?['ApplicationId'],{APPLICATION}?['ID']),"
            f"or(greater({final}?['CurrentRevision'],{REVISION}),"
            f"and(equals({final}?['CurrentRevision'],{REVISION}),"
            f"equals({final}?['CurrentReceipt'],{REVISION_KEY[1:]}),"
            f"equals({final}?['CampaignState'],{STATE}),{saved_preferences})))",
            {
                "Return_current_revision": receipts(
                    final, f"@if(greater({final}?['CurrentRevision'],{REVISION}),'Stale','Current')"
                )
            },
            {
                "Pending_publication": problem(
                    "Campaign revision unconfirmed. Reconcile or replay the same file.", REVISION_KEY
                )
            },
            "Read_published_version",
        ),
    }
    return branch(ready, publish_steps, after=after)


def prepare_revision():
    source_value = f"@if(outputs('Is_linked'),'{FORMS_PENDING}',{RECORD}?['workerRef'])"
    item = first_row("outputs('Rows_campaign_app')")
    application = unique_write(
        "campaign_app",
        "Applications",
        CANONICAL_KEY,
        source_value,
        {"RecordState": "Open", "CaseReference": REFERENCE, "WorkerNextStep": WORKER_NEXT},
        {"Remember_application": record_application("@first(outputs('Rows_campaign_app'))")},
        compare_snapshot=False,
        checks=(
            f"equals({item}?['CaseReference'],{REFERENCE[1:]})",
            f"or(outputs('Is_linked'),equals({item}?['SourceSnapshot'],{RECORD}?['workerRef']))",
            f"equals(coalesce({PIN}?['ApplicationId'],{item}?['ID']),{item}?['ID'])",
        ),
        create_when=f"equals({PIN}?['ApplicationId'],null)",
    )
    immutable_revision = {
        "route": "@outputs('Route_source')",
        "revision": f"@{REVISION}",
        "state": f"@{STATE}",
        "preferences": f"@{RECORD}?['preferences']",
    }
    receipt = unique_write(
        "revision",
        "Batches",
        REVISION_KEY,
        "@string(outputs('Revision_source'))",
        {},
        application,
        after="Revision_source",
        json_snapshot=True,
    )
    sequence = {
        "Reset_application": record_application({}),
        "Issues_before_revision": compose("@length(variables('Issues'))", "Reset_application"),
        "Revision_source": compose(immutable_revision, "Issues_before_revision"),
        **receipt,
        **stage_preferences("Resolve_revision"),
        "Publish_revision": publish_revision("Each_campaign_task"),
    }
    # A newer authorised snapshot can replace the current set. Withdrawal is terminal here.
    return branch(
        f"or(equals({REVISION},{PIN}?['CurrentRevision']),{may_advance(PIN)})",
        sequence,
        {
            "Read_stale_revision": branch(
                f"less({REVISION},{PIN}?['CurrentRevision'])",
                {"Return_stale_revision": receipts(PIN, "Stale")},
                {
                    "Blocked_revision": problem(
                        "Missing initial release or withdrawn campaign record", CAMPAIGN_KEY
                    )
                },
            )
        },
    )


def held_identity():
    review_key = "@concat('match/',outputs('Campaign_key'))"
    review = unique_write(
        "identity_review",
        "Reviews",
        review_key,
        CAMPAIGN_KEY,
        {"NextStep": "Workforce steward to resolve the campaign and Forms identities before intake."},
        {},
    )
    review["Hold_identity"] = problem(
        "Unconfirmed match, changed route or separate case already admitted",
        CAMPAIGN_KEY,
        "Resolve_identity_review",
    )
    return review


def application_actions():
    """Resolve the campaign source to a shared Forms key only for a provisioned pair."""
    claim = f"{RECORD}?['match']"
    response = f"string(coalesce({claim}?['responseId'],''))"
    confirmation = first_row("body('Read_confirmation')?['value']")
    old_route = first_row("body('Read_route')?['value']")
    route = "outputs('Route_source')"
    approved_pair = (
        "and(equals(length(body('Read_confirmation')?['value']),1),"
        f"equals({confirmation}?['IntakeKey'],{CAMPAIGN_KEY[1:]}),"
        f"equals({confirmation}?['CanonicalKey'],{CANONICAL_KEY[1:]}),"
        f"equals(json(coalesce({confirmation}?['SourceSnapshot'],'{{}}')),{route}),"
        "empty(body('Read_standalone_case')?['value']))"
    )
    pair_consistent = f"if(outputs('Is_linked'),{approved_pair},empty(body('Read_confirmation')?['value']))"
    route_consistent = (
        "or(empty(body('Read_route')?['value']),"
        f"and(equals(length(body('Read_route')?['value']),1),equals({old_route}?['CanonicalKey'],{CANONICAL_KEY[1:]}),"
        f"equals(json(coalesce({old_route}?['SourceSnapshot'],'{{}}')),{route})))"
    )
    eligible_source = (
        f"or(and(equals({REVISION},1),equals({STATE},'active')),not(empty(body('Read_route')?['value'])))"
    )
    reserve = unique_write(
        "campaign_route",
        "CampaignRecords",
        CAMPAIGN_KEY,
        ROUTE_SNAPSHOT,
        {"CanonicalKey": CANONICAL_KEY, "CurrentRevision": 0, "CampaignState": "pending"},
        {"Check_revision": prepare_revision()},
        json_snapshot=True,
        checks=(f"equals({PIN}?['CanonicalKey'],{CANONICAL_KEY[1:]})",),
    )
    return {
        "Campaign_key": compose(
            f"@concat('campaign/',body('Profile')?['issuer'],'/',body('Profile')?['campaign'],'/',{RECORD}?['id'])"
        ),
        "Is_linked": compose(f"@not(empty({claim}))", "Campaign_key"),
        "Canonical_key": compose(
            f"@if(outputs('Is_linked'),concat('forms/',body('Profile')?['namespace'],'/',{response}),{CAMPAIGN_KEY[1:]})",
            "Is_linked",
        ),
        "Application_reference": compose(
            f"@if(outputs('Is_linked'),concat('JMO-',body('Profile')?['referencePrefix'],'-',{response}),"
            f"concat('JMO-C-',body('Profile')?['campaign'],'-',{RECORD}?['id']))",
            "Canonical_key",
        ),
        "Route_source": compose(
            {
                "canonicalKey": CANONICAL_KEY,
                "workerRef": f"@{RECORD}?['workerRef']",
                "approval": f"@coalesce({claim}?['approval'],'')",
                "facility": "@body('Profile')?['facility']",
                "round": "@body('Profile')?['round']",
            },
            "Application_reference",
        ),
        "Revision_key": compose(
            f"@concat({CAMPAIGN_KEY[1:]},'/revision/',string({REVISION}))", "Route_source"
        ),
        "Read_confirmation": lookup("ConfirmedMatches", CAMPAIGN_KEY, "Revision_key"),
        "Read_standalone_case": lookup("Applications", CAMPAIGN_KEY, "Read_confirmation"),
        "Read_route": lookup("CampaignRecords", CAMPAIGN_KEY, "Read_standalone_case"),
        "Check_known_revision": branch(
            eligible_source,
            {},
            {
                "Unknown_campaign_revision": problem(
                    "Receive the first active release before a revision", CAMPAIGN_KEY
                )
            },
            "Read_route",
        ),
        "Confirm_identity": branch(
            f"and({pair_consistent},{route_consistent})",
            {},
            held_identity(),
            "Check_known_revision",
        ),
        "Start_revision": branch(
            f"and({pair_consistent},{route_consistent},{eligible_source})",
            reserve,
            after="Confirm_identity",
        ),
    }


def campaign():
    tables = [
        "CampaignLibrary",
        "Applications",
        "Batches",
        "Preferences",
        "SupervisorTasks",
        "ConfirmedMatches",
        "CampaignRecords",
        "Reviews",
    ]
    actions = common(tables)
    actions["Init_campaign_application"] = step(
        "InitializeVariable",
        "Init_results",
        inputs={"variables": [{"name": "CampaignApplication", "type": "object", "value": {}}]},
    )
    actions["Init_readback"]["runAfter"] = {"Init_campaign_application": ["Succeeded"]}
    trigger = api("GetOnNewFileItems", list_params("CampaignLibrary"))
    trigger.pop("runAfter")
    trigger.update(
        recurrence={"frequency": "Minute", "interval": 1}, splitOn="@triggerOutputs()?['body/value']"
    )
    batch_key = "@concat('batch/',body('Batch')?['issuer'],'/',body('Batch')?['campaign'],'/',body('Batch')?['facility'],'/',body('Batch')?['batchId'])"
    batch_actions = unique_write(
        "batch", "Batches", batch_key, "@body('Read_file')?['$content']", {}, {}, after="Admit_batch"
    )
    # Validate identifiers across the entire batch before its first list write.
    application_schema = {
        "anyOf": [contract["properties"]["applications"]["items"] for contract in BATCH["anyOf"]]
    }
    application = "items('Validate_preferences')"
    check_prefs = {
        "Check_application_text": branch(
            record_formats(application, application_schema),
            {},
            {"Bad_application_text": problem("Invalid campaign application identifier")},
        ),
        "Preference_ids": step(
            "Select",
            "Check_application_text",
            inputs={
                "from": "@items('Validate_preferences')?['preferences']",
                "select": {"id": "@item()?['id']"},
            },
        ),
    }
    check_prefs["Unique_preferences"] = branch(
        "equals(length(body('Preference_ids')),length(union(body('Preference_ids'),body('Preference_ids'))))",
        {},
        {"Bad_preference_ids": problem("Repeated preference ID")},
        "Preference_ids",
    )
    check_prefs["Check_preference_fields"] = loop(
        application + "?['preferences']",
        {
            "Check_preference_text": branch(
                record_formats("item()", PREFERENCE),
                {},
                {"Bad_preference_text": problem("Invalid campaign preference identifier")},
            )
        },
        "Unique_preferences",
    )
    scoped = {
        "Application_ids": step(
            "Select", inputs={"from": "@body('Batch')?['applications']", "select": {"id": "@item()?['id']"}}
        ),
        "Validate_preferences": loop("body('Batch')?['applications']", check_prefs, "Application_ids"),
    }
    criteria = [
        "empty(variables('Issues'))",
        "equals(length(body('Application_ids')),length(union(body('Application_ids'),body('Application_ids'))))",
        "equals(body('Batch')?['expectedCount'],length(body('Application_ids')))",
    ]
    criteria += [
        f"equals(body('Batch')?['{k}'],body('Profile')?['{k}'])"
        for k in ["issuer", "campaign", "facility", "round"]
    ]
    scoped["Admit_batch"] = branch(
        "and(" + ",".join(criteria) + ")",
        {},
        {"Reject_scope": stop("CampaignScopeOrCountInvalid")},
        "Validate_preferences",
    )
    file_id = "@triggerBody()?['{Identifier}']"
    file_ops = {
        "Read_file": api(
            "GetFileContent",
            {"dataset": "@" + param("Site"), "id": file_id, "inferContentType": False},
            "Run_campaign",
        ),
        "File_properties": api(
            "GetFileItem",
            {
                "dataset": "@" + param("Site"),
                "table": "@" + param("CampaignLibrary"),
                "id": "@triggerBody()?['ID']",
            },
            "Read_file",
        ),
    }
    valid_file = "and(equals(body('File_properties')?['{Identifier}'],triggerBody()?['{Identifier}']),equals(body('File_properties')?['{VersionNumber}'],'1.0'),equals(triggerBody()?['{VersionNumber}'],'1.0'),equals(toLower(coalesce(body('File_properties')?['Editor']?['Email'],'')),toLower(body('Profile')?['publisher'])),not(empty(body('Read_file')?['$content'])),lessOrEquals(length(coalesce(body('Read_file')?['$content'],'')),32000))"
    allowed = "and(empty(variables('Issues')),equals(toLower(coalesce(triggerBody()?['Author']?['Email'],'')),toLower(body('Profile')?['publisher'])))"
    actions["Run_campaign"] = branch(
        allowed, {}, {"Reject_sender": stop("CampaignPublisherOrBindingInvalid")}, "Approved_binding"
    )
    actions.update(file_ops)
    actions["Check_file_version"] = branch(
        valid_file, {}, {"Reject_file": stop("FileVersionOrSizeInvalid")}, "File_properties"
    )
    actions.update(
        checked_json(
            "Batch", "@json(base64ToString(body('Read_file')?['$content']))", BATCH, "Check_file_version"
        )
    )
    scoped["Application_ids"]["runAfter"] = {"Check_Batch_text": ["Succeeded"]}
    actions.update(scoped)
    batch_actions["Poll_failed_batch"] = stop("BatchReadbackTimeout")
    batch_actions["Poll_failed_batch"]["runAfter"] = {"Poll_batch": ["Failed", "TimedOut"]}
    actions.update(batch_actions)
    actions["Confirm_batch"] = branch(
        "empty(variables('Issues'))",
        {},
        {"Reject_receipt": stop("BatchReceiptUnconfirmed")},
        "Resolve_batch",
    )
    actions["Each_application"] = loop(
        "body('Batch')?['applications']", application_actions(), "Confirm_batch"
    )
    complete(actions, "Each_application")
    return trigger, actions, ["IntakeProfile", "Site", *INTAKE_RESOURCES]
