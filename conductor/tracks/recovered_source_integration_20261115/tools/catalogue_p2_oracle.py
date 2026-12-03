# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Read-only independent P2 Catalogue descriptor and mapping preflight.

This oracle is NOT the Catalogue mapping implementation or a source-admission
mechanism. Maintained Catalogue owners select mapping versions, conversion code,
source permissions and native qualification. A passing synthetic oracle does not
establish any of those decisions.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

# The six exact descriptive Choice values from the accepted PR304 design.
# Not identities, access permissions, approval states, or medallion stages.
_KINDS = frozenset({
    "clinical-registry", "operational-register", "research-dataset",
    "analysis-output", "reference-data", "other",
})
_CORE_LISTS = {"Catalogue_Datasets", "Catalogue_Resources"}
_CORE_LIBRARIES = {"Catalogue_Assets"}


class P2EvidenceError(ValueError):
    """Stable, content-free rejection of incomplete/misleading P2 evidence."""


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise P2EvidenceError(code)


def load_json(path: Path) -> dict[str, Any]:
    """Read a local descriptor, rejecting duplicate keys and non-finite JSON."""
    def distinct(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            _require(key not in result, "duplicate-json-key")
            result[key] = value
        return result

    def invalid_constant(_token: str) -> Any:
        raise P2EvidenceError("non-finite-json")

    try:
        parsed = json.loads(path.read_text(encoding="utf-8"),
                            object_pairs_hook=distinct, parse_constant=invalid_constant)
    except (UnicodeError, OSError, json.JSONDecodeError) as exc:
        raise P2EvidenceError("unreadable-contract-json") from exc
    _require(isinstance(parsed, dict), "contract-not-object")
    return parsed


def _non_kind_physical(core: dict[str, Any]) -> dict[str, Any]:
    """Compare physical definitions without erasing non-DatasetKind changes."""
    clone = copy.deepcopy(core)
    for item in clone["lists"]:
        if item["name"] == "Catalogue_Datasets":
            item["columns"] = [c for c in item["columns"] if c["name"] != "DatasetKind"]
            item["indexed"] = [n for n in item.get("indexed", []) if n != "DatasetKind"]
    return clone


def inspect_descriptors(
    conceptual: Mapping[str, Any], physical: Mapping[str, Any],
    previous_physical: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Report exact static schema gaps, never claim a version mapping is accepted."""
    blockers: list[str] = []
    _require(isinstance(conceptual, Mapping) and isinstance(physical, Mapping), "descriptor-type")
    _require(conceptual.get("contractId") == "careops.catalogue.metadata", "conceptual-id")
    c_version = conceptual.get("version")
    p_version = physical.get("schemaVersion")
    _require(isinstance(c_version, str) and bool(c_version), "conceptual-version")
    _require(isinstance(p_version, str) and bool(p_version), "physical-version")
    impl = conceptual.get("implementation")
    c_domain = conceptual.get("domain")
    p_core = physical.get("core")
    _require(isinstance(impl, Mapping) and isinstance(c_domain, Mapping), "conceptual-structure")
    _require(isinstance(p_core, Mapping), "physical-core-structure")
    _require(isinstance(p_core.get("lists"), list) and isinstance(p_core.get("libraries"), list),
             "physical-core-structure")
    try:
        lists = {x["name"]: x for x in p_core["lists"]}
        libraries = {x["name"] for x in p_core["libraries"]}
        current = lists["Catalogue_Datasets"]
        columns = current["columns"]
        names = [x["name"] for x in columns]
        indexed = current.get("indexed", [])
        dataset_fields = c_domain["Dataset"]["fields"]
    except (KeyError, TypeError, ValueError) as exc:
        raise P2EvidenceError("descriptor-structure") from exc
    _require(isinstance(columns, list) and isinstance(dataset_fields, list), "descriptor-structure")
    if (len(lists) != 2 or len(p_core["lists"]) != 2 or set(lists) != _CORE_LISTS or len(p_core["libraries"]) != 1 or
        libraries != _CORE_LIBRARIES or
        set(impl.get("coreListNames", [])) != _CORE_LISTS or
        set(impl.get("coreLibraryNames", [])) != _CORE_LIBRARIES):
        blockers.append("physical-core-topology")
    if len(names) != len({name.casefold() for name in names}):
        blockers.append("duplicate-Dataset-column")
    if len(dataset_fields) != len({str(field).casefold() for field in dataset_fields}):
        blockers.append("duplicate-conceptual-field")
    if "DatasetKind" not in dataset_fields:
        blockers.append("conceptual-DatasetKind-absent")
    kinds = next((col for col in columns if col["name"] == "DatasetKind"), None)
    options: list[str] = []
    if kinds is None:
        blockers.append("physical-DatasetKind-absent")
    else:
        values = kinds.get("options")
        options = list(values) if isinstance(values, list) else []
        if (kinds.get("type") != "Choice" or kinds.get("required") is not True or
            kinds.get("default") != "other" or "DatasetKind" not in indexed or
            len(options) != 6 or not all(isinstance(x, str) for x in options) or
            set(options) != _KINDS or len(options) != len({x.casefold() for x in options})):
            blockers.append("DatasetKind-choice-incompatible")
    if previous_physical is not None:
        _require(isinstance(previous_physical, Mapping), "prior-descriptor-type")
        prior_core = previous_physical.get("core")
        _require(isinstance(prior_core, dict), "prior-descriptor-structure")
        try:
            if _non_kind_physical(dict(p_core)) != _non_kind_physical(prior_core):
                blockers.append("nonadditive-physical-field-drift")
        except (KeyError, TypeError) as exc:
            raise P2EvidenceError("prior-descriptor-structure") from exc
    return {
        "status": "blocked" if blockers else "static-alignment-only",
        "blockers": blockers,
        "kind_values": options,
        "descriptor_versions_compared": [c_version, p_version],
        "consumer_mapping_qualified": False,
        "source_imports_admitted": False,
        "native_qualified": False,
        "operationally_accepted": False,
    }


def probe_roundtrip(
    encode: Callable[[dict[str, Any]], dict[str, Any]],
    decode: Callable[[dict[str, Any]], dict[str, Any]],
    downgrade: Callable[[dict[str, Any]], dict[str, Any]],
    kinds: Sequence[str],
    sample: Mapping[str, Any],
) -> dict[str, Any]:
    """Probe a caller-supplied candidate using fictional records only.

    This makes no claim about the candidate's source identity, version-pair
    support, native permission checks or whether it is the maintained adapter.
    The receiving owners must bind those separately to any acceptance receipt.
    """
    _require(isinstance(kinds, Sequence) and not isinstance(kinds, str), "kind-vocabulary")
    _require(len(kinds) == 6 and len(set(kinds)) == 6 and set(kinds) == _KINDS,
             "kind-vocabulary")
    _require(isinstance(sample, Mapping) and "DatasetKind" not in sample, "sample")

    def roundtrip(row: dict[str, Any], code: str) -> None:
        original = copy.deepcopy(row)
        encoded = encode(row)
        _require(row == original, "input-mutated")
        _require(isinstance(encoded, dict), "encoded-not-record")
        replay = encode(copy.deepcopy(original))
        _require(encoded == replay, "non-deterministic")
        copy_encoded = copy.deepcopy(encoded)
        restored = decode(encoded)
        _require(encoded == copy_encoded, "encoded-mutated")
        _require(isinstance(restored, dict) and restored == original, code)

    for kind in kinds:
        record = {**copy.deepcopy(dict(sample)), "DatasetKind": kind}
        roundtrip(record, "roundtrip-lossy")

    absent = copy.deepcopy(dict(sample))
    roundtrip(absent, "legacy-absence-collapsed")
    explicit_other = {**copy.deepcopy(dict(sample)), "DatasetKind": "other"}
    roundtrip(explicit_other, "roundtrip-lossy")

    invalid = (None, "", " ", "other ", "OTHER", 123, [])
    for value in invalid:
        row = {**copy.deepcopy(dict(sample)), "DatasetKind": value}
        try:
            encode(row)
        except ValueError:
            continue
        raise P2EvidenceError("invalid-kind-accepted")

    for kind in kinds:
        representative = {**copy.deepcopy(dict(sample)), "DatasetKind": kind}
        try:
            downgrade(representative)
        except ValueError:
            pass
        else:
            raise P2EvidenceError("lossy-downgrade-accepted")
    _require(downgrade(copy.deepcopy(absent)) == absent, "absent-legacy-downgrade-lossy")
    return {
        "status": "fictional-candidate-behaviour-observed",
        "scenarios": 21,
        "source_admitted": False,
        "native_qualified": False,
        "authoritative_mapping_accepted": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conceptual", type=Path, required=True)
    parser.add_argument("--physical", type=Path, required=True)
    parser.add_argument("--prior-physical", type=Path)
    args = parser.parse_args(argv)
    try:
        c = load_json(args.conceptual)
        p = load_json(args.physical)
        prior = load_json(args.prior_physical) if args.prior_physical else None
        result = inspect_descriptors(c, p, prior)
    except (P2EvidenceError, KeyError, TypeError) as exc:
        code = str(exc) if isinstance(exc, P2EvidenceError) else "descriptor-invalid"
        print(json.dumps({"status": "blocked", "error": code}), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 2 if result["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
