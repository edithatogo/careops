"""Validate fictional environment configuration and render exact readback queries."""

import argparse
import json
import os
import re
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from .promotion import in_condition, query
from .release import require, write_json
from .schema import CURRENT_RELEASE, FIELD_PROFILES, STAFF_READ, logical, selected
from .solution import identifier, save

TOKEN = re.compile(r"[a-z0-9][a-z0-9-]{0,63}\Z")
WINDOW_POLICIES = {"registration-form", "availability-exception", "term-report"}
TABLES = {item.name: item for item in selected(CURRENT_RELEASE)}
ROLES = {
    "intake",
    "worker",
    "workforce",
    "publisher",
    "custodian",
    "supervisor",
    "manager",
    "delegate",
    "panel",
    "director",
    "hr",
    "education",
    "systems",
    "allocator",
    "registration",
    "registration-reviewer",
    "registration-signer",
    "registration-board",
    "reporting",
}


def guid(value):
    parsed = UUID(value)
    require(parsed.int != 0, "Use a nonempty Dataverse GUID")
    return str(parsed)


def token(value):
    require(isinstance(value, str) and TOKEN.fullmatch(value), f"Invalid scope token {value!r}")
    return value


def key(*parts):
    # Match .NET's UTF-16 string length before hashing its UTF-8 framing.
    value = "".join(f"{len(part.encode('utf-16-le')) // 2}:{part}" for part in parts)
    return sha256(value.encode()).hexdigest()


def current_window(row):
    start, end = (datetime.fromisoformat(row[field]) for field in ("start", "end"))
    require(
        start.utcoffset() is not None and end.utcoffset() is not None and start < end,
        "Approval rows require an ordered window with explicit UTC offsets",
    )
    require(row["state"] == "approved", "Only declared approved fixture rows are included")
    return start, end


def policy_key(row, identity):
    kind = row["kind"]
    facility = row["facility"]
    if kind == "forms-cutover":
        require(
            len(identity) == 1
            and bool(row.get("actor") and row.get("edition") and row.get("reference"))
            and re.fullmatch(r"[0-9a-f]{64}", row.get("digest", "")),
            "Forms cutover requires its operator, mapping edition and previous-writer closure evidence",
        )
        return key(kind, guid(identity[0]))
    if kind == "campaign-scope":
        require(
            len(identity) == 3 and row.get("actor"),
            "Provide the registered issuer, campaign, round and publisher",
        )
        return key(kind, facility, *(token(part) for part in identity))
    if kind in {"supervision-scope", "assessment-routing"}:
        return key(kind, facility, token(row["service"]), token(row["term"]))
    if kind == "intake-retention":
        return key(kind, facility)
    if kind == "worker-profile":
        return key(kind, facility, token(row["choice"]))
    require(
        kind in WINDOW_POLICIES and len(identity) == 1,
        "Provide a named policy identity for this policy kind",
    )
    return key(kind, facility, row.get("service", ""), row.get("term", ""), token(identity[0]))


def draft_rows(table, inputs, teams):
    keys = set()
    grants = []
    rows = []
    for source in inputs:
        row = {name: value for name, value in source.items() if name != "identity"}
        require(set(row) <= set(TABLES[table].fields) - {"key"}, "Undeclared configuration field")
        require(bool(row.get("title")), "Enter a name for every configuration row")
        token(row["facility"])
        dates = current_window(row)
        row["team"] = guid(row["team"])
        require(row["team"] in teams, "Policy and authority owner must be a declared team")
        for field in ("service", "term"):
            if row.get(field, "") not in {"", "*"}:
                token(row[field])
        if row.get("actor"):
            row["actor"] = guid(row["actor"])
        if table == "authority":
            require(
                row["role"] in ROLES and bool(row["authorityref"] and row.get("actor")),
                "Unknown role or missing authority reference",
            )
            if row["role"] == "worker":
                row["subject"] = guid(row["subject"])
            for other, window in grants:
                if any(row[k] != other[k] for k in ("actor", "role", "facility")):
                    continue
                overlap = all(
                    row.get(k, "") in {"*", other.get(k, "")} or other.get(k, "") == "*"
                    for k in ("service", "term", "subject")
                )
                require(
                    not (overlap and dates[0] < window[1] and window[0] < dates[1]),
                    "Overlapping grants for one actor and role",
                )
            grants.append((row, dates))
            record_key = key(
                *(
                    row.get(k, "")
                    for k in ("actor", "role", "facility", "service", "term", "subject", "start")
                )
            )
        else:
            record_key = policy_key(row, source.get("identity", []))
            row["key"] = record_key
        require(record_key not in keys, "Duplicate configuration key")
        keys.add(record_key)
        record_id = str(UUID(key(table, record_key)[:32]))
        fields = {logical(k): value for k, value in row.items()}
        fields[logical(table + "id")] = record_id
        fields["ownerid@odata.bind"] = f"/teams({row['team']})"
        rows.append(fields)
    return rows


def prepare(manifest, output):
    require(
        manifest["mode"] == "fictional" and bool(manifest["approval_reference"]),
        "A fictional environment with an approval reference is required",
    )
    environment = guid(manifest["environment_id"])
    teams = {}
    for entry in manifest["teams"]:
        team = guid(entry["id"])
        require(
            team not in teams
            and set(entry["roles"]) <= STAFF_READ.keys()
            and set(entry.get("profiles", [])) <= FIELD_PROFILES.keys(),
            "Unrecognised or duplicate team role or field profile",
        )
        teams[team] = {
            "roles": {role: identifier("role", role) for role in entry["roles"]},
            "profiles": {name: identifier("field-profile", name) for name in entry.get("profiles", [])},
        }
    controls = {
        table: draft_rows(table, manifest[plural], teams)
        for table, plural in (("authority", "authorities"), ("policy", "policies"))
    }
    require(
        teams and all(controls.values()),
        "Provide the target owner teams, their authorities and the approved policies",
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(
        output / "fictional-configuration.json",
        {
            "environment_id": environment,
            "approval_reference": manifest["approval_reference"],
            "team_assignments": teams,
            "rows": controls,
        },
    )
    check_names = set()
    for check in manifest["checks"]:
        name = token(check["name"])
        table = check["table"]
        fields = check["fields"]
        expected = check["expect"]
        require(
            name not in check_names
            and bool(fields)
            and set(fields) <= set(TABLES[table].fields)
            and expected in {"row", "absent", "restricted-fields"},
            "Invalid direct role test definition",
        )
        check_names.add(name)
        fetch, entity = query(logical(table), " ".join(logical(field) for field in [table + "id", *fields]))
        in_condition(entity, logical(table + "id"), {guid(check["id"])})
        save(output / (name + ".xml"), fetch)
    write_json(
        output / "expected-direct-readback.json",
        {"environment_id": environment, "checks": manifest["checks"]},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    prepare(json.loads(args.manifest.read_text(encoding="utf-8")), args.output)


if __name__ == "__main__":
    main()
