"""Dataverse component inventory shared by source generation and release verification."""

from dataclasses import dataclass

RELEASES = (
    "0.7.0.0",
    "0.8.0.0",
    "0.9.0.0",
    "0.10.0.0",
    "0.11.0.0",
    "0.12.0.0",
    "0.12.0.1",
    "0.12.0.2",
    "0.12.0.3",
    "0.12.0.4",
)
CURRENT_RELEASE = RELEASES[-1]
FEATURES = ("PLACEMENTS", "ASSESSMENTS", "REGISTRATION")
APP = "jmow_Workforce"
COMMANDS = {
    "intake": "jmow_SubmitIntake",
    "batch": "jmow_ImportCampaign",
    "request": "jmow_ApplyCaseAction",
}
RESOURCE = "jmow_/commands.js"
FIELD_PROFILES = {
    "JMO Restricted intake evidence": {"source": ("contact", "payload", "legacyref")},
    "JMO Restricted assessment evidence": {"assessment": ("reference", "selfreference", "digest")},
    "JMO Restricted registration evidence": {
        "registration": ("artifactref", "artifactdigest", "boardref", "conditionsref")
    },
}


def secured_fields(table_name):
    return {field for profile in FIELD_PROFILES.values() for field in profile.get(table_name, ())}


LABELS = {
    "title": "Name",
    "key": "Receipt key",
    "case": "Application ID",
    "contact": "Contact email",
    "service": "Service",
    "term": "Term",
    "target": "Target record ID",
    "subject": "Subject record ID",
    "related": "Related record ID",
    "digest": "Evidence SHA-256",
    "evidence": "Evidence reference",
    "edition": "Evidence edition",
    "reference": "Source or delivery reference",
    "external": "External identifier",
    "start": "Start or effective date",
    "end": "End or due date",
    "days": "Days from verified start",
    "fte": "FTE in thousandths",
    "capacity": "Funded FTE in thousandths",
    "choice": "Ranked slot IDs or action choice",
    "submit": "Apply on save · type submit",
    "actor": "Dataverse user ID",
    "team": "Dataverse owner team ID",
    "sequence": "Expected edition or sequence",
    "scopekey": "Approved scope key",
    "leftkey": "Local intake key",
    "rightkey": "Campaign application key",
    "sourcekey": "Source key",
    "occurred": "Recorded on",
    "supervisor": "Supervisor user ID",
    "authorityref": "Authority reference",
    "selfreference": "Self-assessment reference",
    "payload": "Payload or mapped values",
    "released": "Release effective date",
    "sourceuuid": "Registered Forms source UUID",
    "responseid": "Original Forms response ID",
    "legacyref": "Previous application reference",
    "redirect": "Retained application ID",
    "nextowner": "Next responsible role",
    "release": "Campaign release ID",
    "previousassignment": "Earlier assignment ID",
    "rosterstate": "Roster reconciliation",
    "commenced": "Verified commencement",
    "periodstart": "Reporting period start",
    "periodend": "Reporting period end",
    "artifactref": "Signed form reference",
    "artifactdigest": "Signed form fingerprint",
    "boardeffective": "Board decision effective date",
}
DATES = {"start", "end", "occurred", "released", "commenced", "periodstart", "periodend", "boardeffective"}
NUMBERS = {
    "sequence",
    "revision",
    "fte",
    "capacity",
    "count",
    "days",
    "sourcerevision",
    "recommendationsourcerevision",
    "acceptedcount",
    "replayedcount",
    "stalecount",
    "heldcount",
    "withdrawncount",
    "leftrevision",
    "rightrevision",
    "previoussequence",
    "minimum",
    "cohort",
    "reviewcount",
    "signedcount",
    "overduecount",
}
MEMOS = {"payload", "reason", "resolution"}
HEX = {"key", "digest", "leftkey", "rightkey", "sourcekey", "scopekey", "exceptiondigest", "artifactdigest"}


@dataclass(frozen=True)
class Table:
    name: str
    title: str
    fields: tuple[str, ...]
    view: tuple[str, ...]
    introduced: int = 0
    area: str = "recruitment"
    keyed: bool = True
    # Alternate keys and access teams protect rows independently of view filters.
    filter: tuple[tuple[str, str, str], ...] = ()


def words(text):
    return tuple(text.split())


def table(name, title, fields, view, introduced=0, area="recruitment", keyed=True, filter=()):
    names = ("title",) + (("key",) if keyed else ()) + words(fields)
    if len(names) != len(set(names)):
        raise ValueError("Duplicate fields on " + name)
    columns = ("title",) + words(view)
    if not set(columns) <= set(names):
        raise ValueError("Unknown view field on " + name)
    return Table(name, title, names, columns, introduced, area, keyed, filter)


SCOPE = "facility service term "
TABLES = (
    table(
        "intake",
        "Local intake drafts",
        SCOPE + "contact supervision sourceuuid responseid legacyref submit",
        "facility service term",
        keyed=False,
    ),
    table("batch", "Campaign batch drafts", "facility payload submit", "facility", keyed=False),
    table(
        "request",
        "Case action drafts",
        "action reason subject target related sequence revision issuer campaign round evidence edition digest reference "
        "choice start end fte artifactdigest submit",
        "action subject sequence",
        keyed=False,
    ),
    table(
        "case",
        "Applications",
        SCOPE
        + "state sequence decision team offer recommendation edition digest evidence sourcerevision recommendationsourcerevision redirect worker archivestate",
        "facility service term state decision sequence",
    ),
    table(
        "workitem",
        "Workforce queue",
        SCOPE
        + "case subject kind state sequence sourcekey reason resolution nextowner occurred end team count digest issuer campaign round reference",
        "kind facility service term state nextowner end sequence",
        filter=(("state", "eq", "open"),),
    ),
    table(
        "source",
        "Intake sources",
        SCOPE
        + "case kind contact supervision state external sequence reference campaign round digest payload sourceuuid responseid legacyref issuer",
        "case kind state sequence",
    ),
    table(
        "release",
        "Campaign releases",
        SCOPE
        + "campaign round issuer count payload digest state occurred nextowner acceptedcount replayedcount stalecount heldcount withdrawncount",
        "campaign round issuer count state heldcount nextowner",
    ),
    table(
        "campaignchoice",
        "Campaign preferences",
        SCOPE + "case sourcekey external supervision revision state",
        "case service term revision state",
        4,
    ),
    table(
        "campaignreceipt",
        "Campaign reconciliation rows",
        SCOPE + "release case external revision state related nextowner reference occurred",
        "external revision state reference nextowner",
        4,
    ),
    table(
        "receipt",
        "My request receipts",
        "target state reference digest actor occurred sourcekey",
        "state reference occurred",
    ),
    table(
        "caseevent",
        "Case history",
        SCOPE + "kind target related actor authorityref reason edition digest evidence occurred "
        "sequence state choice reference payload",
        "kind target occurred sequence",
    ),
    table(
        "evidence",
        "Evidence editions",
        SCOPE + "case edition digest reference actor occurred sourcerevision",
        "case edition occurred",
    ),
    table(
        "match",
        "Confirmed intake links",
        SCOPE
        + "leftkey rightkey state authorityref digest edition sequence case related target issuer campaign round leftrevision rightrevision resolution",
        "facility state edition",
    ),
    table("sourcefence", "Intake link reservations", SCOPE + "sequence", "facility", area="internal"),
    table(
        "authority",
        "Role and decision authorities",
        SCOPE + "actor role subject authorityref team start end state",
        "role facility service term state",
        area="administration",
        keyed=False,
    ),
    table(
        "policy",
        "Approved scopes and form editions",
        SCOPE
        + "kind actor state start end pathway reference edition digest days team basis choice minimum periodstart periodend",
        "kind facility state edition",
        area="administration",
    ),
    table(
        "worker",
        "Workers",
        SCOPE + "case state eligibility digest sequence profile reference end",
        "facility service state profile end",
        1,
        "placements",
    ),
    table(
        "workerlink",
        "Accepted appointment links",
        SCOPE + "case worker authorityref reference edition digest actor occurred",
        "case worker reference occurred",
        4,
        "placements",
    ),
    table(
        "availability",
        "Worker availability",
        SCOPE + "worker state start end sequence",
        "worker state start end sequence",
        4,
        "placements",
    ),
    table(
        "round",
        "Preference rounds",
        SCOPE + "state start end",
        "facility term state end",
        1,
        "placements",
        False,
    ),
    table(
        "slot",
        "Rotation slots",
        SCOPE + "round state eligibility supervision capacity supervisor start end digest edition sequence",
        "service term start end capacity state",
        1,
        "placements",
        False,
    ),
    table(
        "preference",
        "Worker preferences",
        SCOPE + "worker round choice state sequence",
        "worker round sequence state",
        1,
        "placements",
    ),
    table(
        "assignment",
        "Assignments",
        SCOPE + "worker slot supervisor state response start end released fte edition digest sequence team "
        "previousassignment revision previoussequence replacement rosterstate rostereference commenced commenceref exceptionpolicy exceptiondigest exceptionref",
        "worker service term start end fte state response rosterstate sequence",
        1,
        "placements",
    ),
    table(
        "assessment",
        "Assessment worklist",
        SCOPE + "assignment worker supervisor kind state end occurred selfreference reference "
        "edition digest signer sequence replacement related",
        "service term kind end state sequence",
        2,
        "reviews",
    ),
    table(
        "termreport",
        "Scoped term and assessment reports",
        SCOPE
        + "state periodstart periodend occurred edition digest basis team reference sequence cohort reviewcount signedcount overduecount",
        "service term periodstart periodend state cohort reviewcount signedcount overduecount",
        4,
        "reviews",
    ),
    table(
        "registration",
        "Registration preparation",
        SCOPE + "assignment worker pathway kind state end occurred reference edition "
        "digest payload policy reviewer signer external sequence start basis choice artifactref artifactdigest "
        "practitionerref practitioner boardstate boardref boardeffective boardactor conditionsref replacement",
        "pathway edition end state boardstate sequence",
        3,
        "registration",
    ),
)

# Table read privileges are Basic unless explicitly noted otherwise. Tenant owners
# assign scope teams and named test users outside the managed package.
STAFF_READ = {
    "Intake": "case",
    "Worker": "preference availability round slot assignment assessment registration",
    "Workforce": "case workitem source release campaignchoice campaignreceipt caseevent evidence worker workerlink round slot preference availability assignment assessment termreport",
    "Campaign publisher": "release campaignreceipt",
    "Campaign custodian": "release campaignreceipt match evidence",
    "Clinical supervisor": "workitem slot assignment assessment",
    "Manager": "case evidence slot assignment",
    "Delegate": "case evidence caseevent",
    "Panel": "case evidence",
    "Director": "case evidence",
    "HR": "assignment case worker workerlink",
    "Education": "worker assignment assessment registration termreport",
    "Systems access": "assignment",
    "Allocator": "assignment worker slot round preference",
    "Registration preparer": "assignment registration policy",
    "Registration reviewer": "registration",
    "Registration signer": "registration",
    "Registration outcome verifier": "registration",
    "Reporting lead": "termreport",
    "Records reviewer": "caseevent evidence",
    "Configuration custodian": "authority policy worker slot round",
}
ROLE_PHASE = {
    "Allocator": 1,
    "Registration preparer": 3,
    "Registration reviewer": 3,
    "Registration signer": 3,
    "Registration outcome verifier": 4,
    "Reporting lead": 4,
}
DRAFT_ROLES = {
    "intake": {"Intake", "Workforce"},
    "batch": {"Campaign publisher"},
    "request": STAFF_READ.keys()
    - {"Intake", "Campaign publisher", "Records reviewer", "Configuration custodian"},
}


def stage(version):
    return RELEASES.index(version)


def selected(version):
    return tuple(table for table in TABLES if table.introduced <= stage(version))


def label(field):
    return LABELS.get(field, field.replace("_", " ").capitalize())


def logical(name):
    return "jmow_" + name


def physical(name):
    return logical(name[0].upper() + name[1:])
