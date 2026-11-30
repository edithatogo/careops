# SPDX-License-Identifier: Apache-2.0
"""Replace only deferred rows in an accepted Semantic Scholar silver page set."""

import base64
import hashlib
import json
from pathlib import Path


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()


def stage(previous, coverage, batch_scope, batch_raw, retained, output):
    """Validate the verified batch and retained single receipts before staging."""
    if (batch_scope["httpStatus"] != 200 or digest(batch_raw) != batch_scope["sha256"]
            or coverage["counts"].get("deferred")):
        raise ValueError("Complete hash-bound source generation required")
    responses = dict(zip(batch_scope["ids"], json.loads(batch_raw), strict=True))
    if len(responses) != len(batch_scope["ids"]):
        raise ValueError("Duplicate batch identifier")
    final = {row["key"]: row for row in coverage["manifest"]}
    if len(final) != coverage["canonical"] or len(final) != len(coverage["manifest"]):
        raise ValueError("Frozen publication keys differ")
    output.mkdir(parents=True, exist_ok=False)
    changes, seen, updated, used_batch = {}, set(), set(), set()
    for file in previous["files"]:
        path = Path(file["path"])
        raw = path.read_bytes()
        if digest(raw) != file["sha256"] or path.name != file["name"]:
            raise ValueError("Prior page bytes differ")
        rows = json.loads(raw)
        changed = False
        for i, row in enumerate(rows):
            key = row["key"]
            new = final[key]
            if key in seen or any(row[k] != new[k] for k in ("key", "source", "identifier")):
                raise ValueError("Prior source identity differs")
            seen.add(key)
            if row["status"] != "deferred":
                if row["status"] != new["status"]:
                    raise ValueError("Protected disposition differs")
                continue
            if new["status"] != "matched":
                raise ValueError("Deferred lookup lacks a verified match")
            identifier = new["identifier"]
            observation = coverage["observations"][identifier]
            if identifier in responses:
                if responses[identifier] != observation["record"]:
                    raise ValueError("Batch record differs from accepted observation")
                # Keep the full raw HTTP body in bronze. This per-record JSON is a
                # silver projection, with a hash and position back to that body.
                evidence = {"httpStatus": 200, "batchSha256": batch_scope["sha256"],
                            "batchIndex": batch_scope["ids"].index(identifier)}
                used_batch.add(identifier)
            else:
                receipt = json.loads((retained / Path(observation["archive"]).name).read_bytes())
                payload = base64.b64decode(receipt["raw"], validate=True)
                scope = json.loads(receipt["scope"])
                if (receipt["httpStatus"] != 200 or receipt["sha256"] != digest(payload)
                        or scope != {"ids": [identifier], "fields": batch_scope["fields"], "transport": "single"}
                        or json.loads(payload) != observation["record"]):
                    raise ValueError("Retained single response differs")
                evidence = {"httpStatus": 200, "sha256": receipt["sha256"], "rawBase64": receipt["raw"]}
            # Archive paths in model pages are logical names, not workstation paths.
            version = {**observation, "archive": Path(observation["archive"]).name}
            rows[i] = {**new, "versions": [version], "requestEvidence": evidence}
            updated.add(key)
            changed = True
        if changed:
            payload = wire(rows)
            name = "semantic-silver-" + digest(payload)[:16] + ".json"
            (output / name).write_bytes(payload)
            changes[file["name"]] = {"name": name, "sha256": digest(payload)}
    if seen != set(final) or used_batch != set(responses):
        raise ValueError("Prior or batch scope did not reconcile")
    return {"replaced": changes, "updated_keys": sorted(updated), "counts": coverage["counts"]}
