"""Render PAC source for the isolated Dataverse candidate, using the existing publisher."""

from pathlib import Path
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring

import workflow_support
from workflow_support import LANGUAGE, bracket, elements, identifier, localized, node
from workflow_support import save_xml as save

from .schema import (
    APP,
    COMMANDS,
    DATES,
    DRAFT_ROLES,
    FIELD_PROFILES,
    HEX,
    MEMOS,
    NUMBERS,
    RESOURCE,
    ROLE_PHASE,
    STAFF_READ,
    label,
    logical,
    physical,
    secured_fields,
    selected,
    stage,
)

NAMESPACE = workflow_support.NAMESPACE
ASSEMBLY = "Jmo.Dataverse"
PLUGIN = "Jmo.Dataverse.Commands"
SOLUTION = "JMORecruitmentBootstrap"
PUBLISHER = "JMO_Workflows"

CONTROL_IDS = {
    "nvarchar": "{4273EDBD-AC1D-40d3-9FB2-095C621B552D}",
    "ntext": "{E0DECE4B-6FC8-4a8f-A065-082708572369}",
    "int": "{C6D124CA-7EDA-4a60-AEA9-7FB8D318B68F}",
    "datetime": "{5B773807-9FB2-42db-97C3-7A91EFF8ADFF}",
}
PARTS = (
    "Entities",
    "Roles",
    "Workflows",
    "FieldSecurityProfiles",
    "Templates",
    "EntityMaps",
    "EntityRelationships",
    "OrganizationSettings",
    "optionsets",
    "CustomControls",
    "SolutionPluginAssemblies",
    "SdkMessageProcessingSteps",
    "WebResources",
    "AppModuleSiteMaps",
    "AppModules",
    "EntityDataProviders",
)


def registered_steps(version):
    if stage(version) < stage("0.12.0.1"):
        return ()
    return tuple(sorted(Path(__file__).with_name("registered_steps").glob("*.xml")))


def datatype(field):
    if field in NUMBERS:
        return "int"
    if field in DATES:
        return "datetime"
    return "ntext" if field in MEMOS else "nvarchar"


def attribute(parent, name, version, *, key=False, system=False, secure=False):
    logical_name = logical(name)
    kind = "primarykey" if system else datatype(name)
    a = node(parent, "attribute", PhysicalName=physical(name[:-2]) + "Id" if system else physical(name))
    mask = (
        "ValidForAdvancedFind|RequiredForGrid"
        if system
        else "ValidForAdvancedFind|ValidForForm|ValidForGrid"
    )
    if name == "title":
        mask = "PrimaryName|" + mask + "|RequiredForForm"
    elements(
        a,
        {
            "Type": kind,
            "Name": logical_name,
            "LogicalName": logical_name,
            "RequiredLevel": "systemrequired"
            if system
            else "required"
            if name == "title" or key
            else "none",
            "DisplayMask": mask,
            "ImeMode": "auto",
            "ValidForUpdateApi": "0" if system else "1",
            "ValidForReadApi": "1",
            "ValidForCreateApi": "1",
            "IsCustomField": "0" if system else "1",
            "IsAuditEnabled": "0" if system else "1",
            "IsSecured": "1" if secure else "0",
            "IntroducedVersion": version,
            "IsCustomizable": "1",
            "IsRenameable": "1",
            "CanModifySearchSettings": "1",
            "CanModifyRequirementLevelSettings": "0" if system else "1",
            "CanModifyAdditionalSettings": "1",
            "SourceType": "0",
            "IsSearchable": "0" if system else "1",
            "IsFilterable": "1",
            "IsRetrievable": "1",
        },
    )
    if kind in {"nvarchar", "ntext"}:
        size = (
            64
            if name in HEX
            else 850
            if name == "choice"
            else 65536
            if name == "payload"
            else (1000 if name in MEMOS else 254)
        )
        elements(a, {"Format": "text", "MaxLength": size, "Length": size * 2})
    elif kind == "int":
        elements(a, {"MinValue": -3650 if name == "days" else 0, "MaxValue": 2147483647})
    elif kind == "datetime":
        elements(a, {"Format": "datetime", "CanChangeDateTimeBehavior": 0, "Behavior": 1})
    localized(a, "Record ID" if system else label(name), "displaynames", "displayname")


def entity_file(directory, spec, introduced, with_charts):
    root = Element("Entity")
    localized_entity = node(
        root, "Name", physical(spec.name), LocalizedName=spec.title, OriginalName=spec.title
    )
    assert localized_entity.text
    info = node(node(root, "EntityInfo"), "entity", Name=physical(spec.name))
    singular = spec.title[:-1] if spec.title.endswith("s") and not spec.title.endswith("ss") else spec.title
    localized(info, singular)
    localized(info, spec.title, "LocalizedCollectionNames", "LocalizedCollectionName")
    localized(info, spec.title, "Descriptions", "Description")
    node(info, "EntitySetName", logical(spec.name) + "s")
    fields = node(info, "attributes")
    attribute(fields, spec.name + "id", introduced, system=True)
    for name in spec.fields:
        attribute(fields, name, introduced, key=name == "key", secure=name in secured_fields(spec.name))
    if spec.keyed:
        alternate = node(node(info, "EntityKeys"), "EntityKey")
        keyname = logical(spec.name + "_receiptkey")
        elements(
            alternate,
            {"Name": keyname, "LogicalName": keyname, "IntroducedVersion": introduced, "IsCustomizable": 0},
        )
        node(node(alternate, "EntityKeyAttributes"), "AttributeName", logical("key"))
        localized(alternate, "Unique receipt key", "displaynames", "displayname")
    elements(
        info,
        {
            "IsDuplicateCheckSupported": 0,
            "IsBusinessProcessEnabled": 0,
            "IsRequiredOffline": 0,
            "IsConnectionsEnabled": 0,
            "IsDocumentManagementEnabled": 0,
            "AutoCreateAccessTeams": 0,
            "OwnershipTypeMask": "UserOwned",
            "IsAuditEnabled": 1,
            "IsActivity": 0,
            "IsActivityParty": 0,
            "IsMailMergeEnabled": 0,
            "IsMapiGridEnabled": 1,
            "IsReadingPaneEnabled": 1,
            "IsQuickCreateEnabled": 0,
            "SyncToExternalSearchIndex": 0,
            "IntroducedVersion": introduced,
            "IsCustomizable": 1,
            "IsRenameable": 1,
            "CanModifyAuditSettings": 1,
            "CanCreateAttributes": 1,
            "CanCreateForms": 1,
            "CanCreateCharts": 1,
            "CanCreateViews": 1,
            "ChangeTrackingEnabled": 0,
        },
    )
    for child in ("FormXml", "SavedQueries", "RibbonDiffXml"):
        node(root, child)
    if with_charts:
        node(root, "Visualizations")
    save(directory / "Entity.xml", root)


def form_file(directory, spec, introduced, managed):
    fid = bracket(identifier("form", spec.name))
    shell = Element("forms")
    detail = node(shell, "systemform")
    elements(
        detail,
        {"formid": fid, "IntroducedVersion": introduced, "FormPresentation": 1, "FormActivationState": 1},
    )
    form = node(detail, "form", headerdensity="HighWithControls")
    tab = node(
        node(form, "tabs"),
        "tab",
        verticallayout="true",
        id=bracket(identifier("tab", spec.name)),
        IsUserDefined="1",
    )
    localized(tab, spec.title, "labels", "label")
    column = node(node(tab, "columns"), "column", width="100%")
    section = node(
        node(column, "sections"),
        "section",
        name="details",
        id=bracket(identifier("section", spec.name)),
        IsUserDefined="1",
        showlabel="false",
        columns="11",
    )
    rows = node(section, "rows")
    for field in spec.fields:
        if field == "key":
            continue
        cell = node(
            node(rows, "row"), "cell", id=bracket(identifier("cell", spec.name, field)), showlabel="true"
        )
        localized(cell, label(field), "labels", "label")
        node(
            cell,
            "control",
            id=logical(field),
            classid=CONTROL_IDS[datatype(field)],
            datafieldname=logical(field),
            disabled="false"
            if spec.name in COMMANDS or spec.name in {"authority", "policy", "worker", "round", "slot"}
            else "true",
        )
    if spec.name in COMMANDS:
        libid = bracket(identifier("webresource", RESOURCE))
        libraries = node(form, "formLibraries")
        node(libraries, "Library", name=RESOURCE, libraryUniqueId=libid)
        event = node(node(form, "events"), "event", name="onload", application="false", active="true")
        node(
            node(event, "Handlers"),
            "Handler",
            functionName="JmoCommands.attach",
            libraryName=RESOURCE,
            handlerUniqueId=bracket(identifier("handler", spec.name)),
            enabled="true",
            passExecutionContext="true",
        )
    localized(detail, spec.title)
    save(directory / "FormXml" / "main" / (fid + ("_managed" if managed else "") + ".xml"), shell)
    return fid


def saved_view(directory, spec, introduced, suffix="active", label_override=None, conditions=None):
    viewid = bracket(identifier("view", spec.name, suffix))
    shell = Element("savedqueries")
    view = node(shell, "savedquery")
    elements(
        view,
        {
            "IsCustomizable": 1,
            "CanBeDeleted": 1,
            "isquickfindquery": 0,
            "isprivate": 0,
            "isdefault": 1 if suffix == "active" else 0,
            "savedqueryid": viewid,
        },
    )
    grid = node(
        node(view, "layoutxml"),
        "grid",
        name="resultset",
        jump=logical("title"),
        select="1",
        icon="1",
        preview="1",
    )
    row = node(grid, "row", name="result", id=logical(spec.name + "id"))
    for field in spec.view:
        node(row, "cell", name=logical(field), width="280" if field == "title" else "145")
    node(view, "querytype", 0)
    fetch = node(node(view, "fetchxml"), "fetch", version="1.0", mapping="logical")
    entity = node(fetch, "entity", name=logical(spec.name))
    for field in (spec.name + "id", *spec.view):
        node(entity, "attribute", name=logical(field))
    node(entity, "order", attribute=logical("end" if "end" in spec.view else "title"), descending="false")
    if conditions is None:
        conditions = spec.filter
    if conditions:
        target = node(entity, "filter", type="and")
        for field, operator, value in conditions:
            values = {"attribute": logical(field), "operator": operator}
            if value:
                values["value"] = value
            node(target, "condition", **values)
    node(view, "IntroducedVersion", introduced)
    localized(view, label_override or spec.title)
    save(directory / "SavedQueries" / (viewid + ".xml"), shell)
    return viewid


def chart_file(directory, spec, field, metric):
    chart_id = bracket(identifier("chart", spec.name, field, metric))
    title = (
        ("Published worker cohorts" if metric == "cohort" else "Published completed assessments")
        + " by "
        + field
    )
    chart = Element("visualization")
    elements(
        chart,
        {
            "savedqueryvisualizationid": chart_id,
            "isdefault": 0,
            "primaryentitytypecode": logical(spec.name),
            "IntroducedVersion": "0.11.0.0",
            "isvisible": 1,
            "IsCustomizable": 1,
        },
    )
    data = node(node(chart, "datadescription"), "datadefinition")
    fetch = node(node(data, "fetchcollection"), "fetch", mapping="logical", aggregate="true")
    entity = node(fetch, "entity", name=logical(spec.name))
    node(entity, "attribute", name=logical(metric), aggregate="sum", alias="report_measure")
    node(entity, "attribute", name=logical(field), groupby="true", alias="report_group")
    node(entity, "order", alias="report_group", descending="false")
    filters = node(entity, "filter", type="and")
    node(filters, "condition", attribute=logical("state"), operator="eq", value="published")
    category = node(node(data, "categorycollection"), "category", alias="report_group")
    node(node(category, "measurecollection"), "measure", alias="report_measure")

    presentation = node(
        node(chart, "presentationdescription"), "Chart", Palette="None", PaletteCustomColors="47, 116, 141"
    )
    node(node(presentation, "Series"), "Series", ChartType="Column", IsValueShownAsLabel="True")
    area = node(node(presentation, "ChartAreas"), "ChartArea")
    node(area, "AxisX", Title=label(field))
    node(area, "AxisY", Title="Count", Minimum="0")
    localized(chart, title)
    save(directory / "Visualizations" / (chart_id + ".xml"), chart)
    return chart_id


def role_file(src, name, tables):
    roleid = bracket(identifier("role", name))
    role = Element("Role", {"id": roleid, "name": "JMO " + name})
    elements(
        role, {"IsCustomizable": 0, "IsAutoAssigned": 0, "Description": "Scoped " + name + " role for JMO"}
    )
    privileges = node(role, "RolePrivileges")
    privileged_configuration = name == "Configuration custodian"
    readable = set(STAFF_READ[name].split())
    if any(name in authors for authors in DRAFT_ROLES.values()):
        readable.add("receipt")
    for spec in tables:
        as_name = physical(spec.name)
        allowed = set()
        if spec.name in readable:
            allowed.add("Read")
        if name in DRAFT_ROLES.get(spec.name, ()):
            allowed |= {"Read", "Create", "Write"}
        if privileged_configuration and spec.name in {"authority", "policy", "round", "slot"}:
            allowed |= {"Read", "Create", "Write"}
        for right in sorted(allowed):
            node(
                privileges,
                "RolePrivilege",
                name="prv" + right + as_name,
                level="Global" if privileged_configuration else "Basic",
            )
    save(src / "Roles" / ("JMO " + name + ".xml"), role)
    return roleid


def field_profiles(src, roots):
    profiles = Element("FieldSecurityProfiles")
    for name, fields in FIELD_PROFILES.items():
        profile_id = bracket(identifier("field-profile", name))
        profile = node(
            profiles,
            "FieldSecurityProfile",
            name=name,
            description="Read approved supporting evidence",
            fieldsecurityprofileid=profile_id,
        )
        permissions = node(profile, "FieldPermissions")
        for table, attributes in fields.items():
            for attribute_name in attributes:
                elements(
                    node(permissions, "FieldPermission"),
                    {
                        "EntityName": logical(table),
                        "AttributeName": logical(attribute_name),
                        "CanRead": 4,
                        "CanUpdate": 0,
                        "CanCreate": 0,
                    },
                )
        node(roots, "RootComponent", type="70", id=profile_id, behavior="0")
    save(src / "Other/FieldSecurityProfiles.xml", profiles)


def api_components(src, api, table):
    path = src / "customapis" / api
    root = Element("customapi", uniquename=api)
    elements(root, {"allowedcustomprocessingsteptype": 0, "bindingtype": 0})
    for key in ("description", "displayname"):
        node(node(root, key, default=api), "label", description=api, languagecode=LANGUAGE)
    elements(
        root,
        {
            "executeprivilegename": "prvRead" + physical(table),
            "iscustomizable": 0,
            "isfunction": 0,
            "isprivate": 0,
            "name": api,
        },
    )
    node(node(root, "plugintypeid"), "plugintypeid", identifier("plugin-type", PLUGIN))
    node(root, "workflowsdkstepenabled", 0)
    # Dataverse appends these component files as child elements during import.
    save(path / "customapi.xml", root, xml_declaration=False)
    for kind, collection, name, datatype_code in (
        ("requestparameter", "requestparameters", "DraftId", 12),
        ("responseproperty", "responseproperties", "Outcome", 10),
        ("responseproperty", "responseproperties", "RecordId", 12),
        ("responseproperty", "responseproperties", "ReceiptId", 12),
        ("responseproperty", "responseproperties", "Reference", 10),
    ):
        child = Element("customapi" + kind, uniquename=name)
        for key in ("description", "displayname"):
            node(node(child, key, default=name), "label", description=name, languagecode=LANGUAGE)
        node(child, "iscustomizable", 0)
        if kind == "requestparameter":
            node(child, "isoptional", 0)
        elements(child, {"name": name, "type": datatype_code})
        save(
            path / ("customapi" + collection) / name / ("customapi" + kind + ".xml"),
            child,
            xml_declaration=False,
        )


def web_resource(src, version):
    target = src / "WebResources" / "jmow_commands.js"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(Path(__file__).with_name("commands.js").read_bytes())
    wid = identifier("webresource", RESOURCE)
    root = Element("WebResource")
    elements(
        root,
        {
            "WebResourceId": wid,
            "Name": RESOURCE,
            "DisplayName": "JMO native commands",
            "Description": "Submit saved JMO drafts to authenticated Dataverse actions.",
            "WebResourceType": 3,
            "IsEnabledForMobileClient": 0,
            "IsAvailableForMobileOffline": 0,
            "IsCustomizable": 0,
            "LanguageCode": LANGUAGE,
            "IntroducedVersion": version,
            "FileName": "/WebResources/" + target.name,
        },
    )
    save(target.with_suffix(target.suffix + ".data.xml"), root)
    return wid


def plugin(src, assembly, assembly_identity, introduced):
    assetid = identifier("plugin-assembly", ASSEMBLY)
    directory = src / "PluginAssemblies" / (ASSEMBLY.replace(".", "") + "-" + assetid.upper())
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / (ASSEMBLY + ".dll")
    target.write_bytes(assembly.read_bytes())
    root = Element(
        "PluginAssembly", FullName=assembly_identity, PluginAssemblyId=assetid, CustomizationLevel="1"
    )
    elements(
        root,
        {
            "IsolationMode": 2,
            "SourceType": 0,
            "IntroducedVersion": introduced,
            "FileName": "/" + target.relative_to(src).as_posix(),
        },
    )
    kind = node(
        node(root, "PluginTypes"),
        "PluginType",
        Name=PLUGIN,
        AssemblyQualifiedName=PLUGIN + ", " + assembly_identity,
        PluginTypeId=identifier("plugin-type", PLUGIN),
    )
    node(kind, "FriendlyName", "JMO transactional commands")
    save(target.with_suffix(".dll.data.xml"), root)
    return assetid


def app(src, tables, views, forms, charts, roles, managed):
    document = Element("AppModule")
    elements(
        document,
        {
            "UniqueName": APP,
            "IntroducedVersion": "0.7.0.0",
            "WebResourceId": "953b9fac-1e5e-e611-80d6-00155ded156f",
            "statecode": 0,
            "statuscode": 1,
            "FormFactor": 1,
            "ClientType": 4,
            "NavigationType": 0,
        },
    )
    elements_node = node(document, "AppModuleComponents")
    for spec in tables:
        if spec.area == "internal":
            continue
        node(elements_node, "AppModuleComponent", type="1", schemaName=logical(spec.name))
        node(elements_node, "AppModuleComponent", type="60", id=forms[spec.name])
        for view in views[spec.name]:
            node(elements_node, "AppModuleComponent", type="26", id=view)
        for chart in charts.get(spec.name, ()):
            node(elements_node, "AppModuleComponent", type="59", id=chart)
    node(elements_node, "AppModuleComponent", type="62", schemaName=APP)
    rolemap = node(document, "AppModuleRoleMaps")
    for r in roles:
        node(rolemap, "Role", id=r)
    localized(document, "JMO Workforce")
    localized(
        document,
        "Recruitment, assignments, reviews and registration preparation",
        "Descriptions",
        "Description",
    )
    suffix = "_managed.xml" if managed else ".xml"
    save(src / "AppModules" / APP / ("AppModule" + suffix), document)
    site = Element("AppModuleSiteMap")
    elements(
        site,
        {
            "SiteMapUniqueName": APP,
            "EnableCollapsibleGroups": "True",
            "ShowHome": "True",
            "ShowPinned": "True",
            "ShowRecents": "True",
        },
    )
    site_map = node(site, "SiteMap", IntroducedVersion="0.7.0.0")
    area = node(site_map, "Area", Id="area_jmo", ShowGroups="true")
    node(node(area, "Titles"), "Title", LCID=LANGUAGE, Title="JMO Workforce")
    for section, title in (
        ("recruitment", "Recruitment"),
        ("placements", "Rotations and allocations"),
        ("reviews", "Performance and reporting"),
        ("registration", "Registration"),
        ("administration", "Configuration"),
    ):
        visible = [spec for spec in tables if spec.area == section]
        if not visible:
            continue
        group = node(area, "Group", Id="group_" + section, IsProfile="false")
        node(node(group, "Titles"), "Title", LCID=LANGUAGE, Title=title)
        for spec in visible:
            entity = node(
                group,
                "SubArea",
                Id="table_" + spec.name,
                Entity=logical(spec.name),
                Client="All",
                AvailableOffline="false",
                PassParams="false",
                Sku="All",
            )
            node(node(entity, "Titles"), "Title", LCID=LANGUAGE, Title=spec.title)
    localized(site, "JMO Workforce")
    save(src / "AppModuleSiteMaps" / APP / ("AppModuleSiteMap" + suffix), site)


def build_source(src, baseline, assembly, assembly_identity, version, managed):
    from .schema import RELEASES

    src.mkdir(parents=True)
    seed = SafeET.parse(baseline).getroot()
    manifest = seed.find("SolutionManifest")
    if (
        manifest.findtext("UniqueName") != SOLUTION
        or manifest.findtext("Publisher/UniqueName") != PUBLISHER
    ):
        raise ValueError("The saved baseline does not identify the approved JMO solution and publisher")
    new = Element(seed.tag, seed.attrib)
    new.append(manifest)
    for chapter in ("RootComponents", "MissingDependencies"):
        original = manifest.find(chapter)
        if original is not None:
            manifest.remove(original)
    manifest.find("Version").text = version
    manifest.find("Managed").text = "1" if managed else "0"
    description = manifest.find("Descriptions/Description")
    description.set("description", "JMO Dataverse app and transactional workforce commands")
    roots = node(manifest, "RootComponents")
    styles = selected(version)
    forms = {}
    views = {}
    charts = {}
    for spec in styles:
        directory = src / "Entities" / physical(spec.name)
        introduced = RELEASES[spec.introduced]
        with_charts = spec.name == "termreport"
        entity_file(directory, spec, introduced, with_charts)
        forms[spec.name] = form_file(directory, spec, introduced, managed)
        views[spec.name] = [saved_view(directory, spec, introduced)]
        queues = {
            "case": (
                (
                    "manager",
                    "Applications for manager recommendation",
                    (
                        ("state", "eq", "open"),
                        ("decision", "ne", "approved"),
                        ("decision", "ne", "declined"),
                        ("decision", "ne", "recommended"),
                    ),
                ),
                (
                    "delegate",
                    "Recommendations for decision",
                    (("state", "eq", "open"), ("decision", "eq", "recommended")),
                ),
            ),
            "workitem": (
                (
                    "supervisor",
                    "Supervision requests",
                    (("state", "eq", "open"), ("kind", "eq", "supervision")),
                ),
                (
                    "exceptions",
                    "Workforce exceptions",
                    (("state", "eq", "open"), ("kind", "ne", "supervision")),
                ),
            ),
            "assignment": (
                ("roster", "Roster reconciliation due", (("rosterstate", "eq", "pending-reconciliation"),)),
            ),
        }
        for suffix, title, conditions in queues.get(spec.name, ()):
            views[spec.name].append(saved_view(directory, spec, introduced, suffix, title, conditions))
        if spec.name == "assessment":
            views[spec.name].append(
                saved_view(
                    directory,
                    spec,
                    introduced,
                    "overdue",
                    "Overdue assessment work",
                    (
                        ("end", "olderthan-x-minutes", "1"),
                        ("state", "ne", "signed"),
                        ("state", "ne", "acknowledged"),
                        ("state", "ne", "needs-replan"),
                        ("state", "ne", "replanned"),
                        ("state", "ne", "cancelled"),
                    ),
                )
            )
        if with_charts:
            charts[spec.name] = [
                chart_file(directory, spec, group, metric)
                for group in ("service", "term")
                for metric in ("cohort", "signedcount")
            ]
        node(roots, "RootComponent", type="1", schemaName=logical(spec.name), behavior="0")
    role_ids = []
    for role in STAFF_READ:
        if ROLE_PHASE.get(role, 0) > stage(version):
            continue
        rid = role_file(src, role, styles)
        role_ids.append(rid)
        node(roots, "RootComponent", type="20", id=rid, behavior="0")
    field_profiles(src, roots)
    for table, name in COMMANDS.items():
        api_components(src, name, table)
    aid = plugin(src, assembly, assembly_identity, RELEASES[0])
    node(roots, "RootComponent", type="91", id=bracket(aid), schemaName=assembly_identity, behavior="0")
    for step in registered_steps(version):
        target = src / "SdkMessageProcessingSteps" / step.name
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(step.read_bytes())
        node(roots, "RootComponent", type="92", id=step.stem, behavior="0")
    wid = web_resource(src, RELEASES[0])
    node(roots, "RootComponent", type="61", id=bracket(wid), schemaName=RESOURCE, behavior="0")
    app(src, styles, views, forms, charts, role_ids, managed)
    node(roots, "RootComponent", type="62", schemaName=APP, behavior="0")
    node(roots, "RootComponent", type="80", schemaName=APP, behavior="0")
    node(manifest, "MissingDependencies")
    save(src / "Other" / "Solution.xml", new)
    customs = Element("ImportExportXml")
    for part in PARTS:
        node(customs, part)
    node(node(customs, "Languages"), "Language", LANGUAGE)
    save(src / "Other" / "Customizations.xml", customs)
