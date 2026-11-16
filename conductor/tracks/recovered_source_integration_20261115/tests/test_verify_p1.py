# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic rejection cases for the recovery evidence verifier."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


VERIFIER_PATH = Path(__file__).resolve().parents[1] / "tools" / "verify_p1.py"
SPEC = importlib.util.spec_from_file_location("careops_recovery_verify_p1", VERIFIER_PATH)
assert SPEC is not None and SPEC.loader is not None
verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify)

ARTIFACT_BYTES = b"Fictional recovery input for identity checks only.\n"
SOURCE_BYTES = b"A fictional recovered source file.\n"
RIGHTS_BYTES = b"Fictional provenance declaration; no permission is granted.\n"
OWNER_PR = 1001


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def fixture_git_environment() -> dict[str, str]:
    return {
        **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_AUTHOR_NAME": "Synthetic fixture",
        "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Synthetic fixture",
        "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
    }


def blob_id(content: bytes) -> str:
    """Use read-only native Git plumbing independently of the verifier."""
    result = subprocess.run(
        ["git", "hash-object", "--stdin"],
        input=content,
        cwd=tempfile.gettempdir(),
        env=fixture_git_environment(),
        capture_output=True,
        check=True,
    )
    return result.stdout.decode("ascii").strip()


def manifest_digest(manifest: dict) -> str:
    return sha256(json.dumps(manifest, sort_keys=True).encode("utf-8"))


def synthetic_manifest() -> dict:
    return {
        "distinct_artifacts": 1,
        "received_file_instances": 2,
        "artifacts": [{
            "id": "synthetic-input",
            "filename": "example.bundle",
            "aliases": ["example-copy.bundle"],
            "size_bytes": len(ARTIFACT_BYTES),
            "sha256": sha256(ARTIFACT_BYTES),
            "instances": 2,
        }],
    }


def source_identity(content: bytes) -> dict:
    return {"blob": blob_id(content), "sha256": sha256(content), "mode": "100644"}


def pending_path(path: str, content: bytes, post_baseline: bool) -> dict:
    return {
        "path": path,
        "post_baseline": post_baseline,
        "source": source_identity(content),
        "main": None,
        "main_status": "absent",
        "packet": "synthetic-source-review",
        "source_import_admitted": False,
        "proposed_destination": path,
        "destination_status": "tentative_owner_review_required",
        "missing_evidence": ["Existing owner has not reviewed these fictional bytes."],
        "rights_evidence_ids": ["synthetic-rights-review-pending"],
        "screening": {"checker_blob": "a" * 40, "rule_ids": [], "approval": False},
        "owner_overrides": [],
    }


def synthetic_record(manifest: dict) -> dict:
    row = pending_path("candidate.txt", SOURCE_BYTES, True)
    row["owner_overrides"] = [{
        "pr": OWNER_PR,
        "head": "6" * 40,
        "entry": {"blob": row["source"]["blob"], "mode": "100644"},
        "status": "identical",
    }]
    return {
        "schema_version": 1,
        "scope": "p1-source-reconciliation",
        "source_manifest_sha256": manifest_digest(manifest),
        "claims": {
            "source_imports_admitted": False,
            "native_qualified": False,
            "operationally_accepted": False,
            "merged": False,
        },
        "source": {
            "root": "1" * 40,
            "commit": "2" * 40,
            "tree": "3" * 40,
            "tag_object": "4" * 40,
            "commit_count": 2,
        },
        "public_main": {"commit": "5" * 40, "tree": "7" * 40},
        "rights_evidence": [{
            "id": "synthetic-rights-review-pending",
            "status": "unresolved",
            "path": "rights.txt",
            "source_commit": "2" * 40,
            "blob": blob_id(RIGHTS_BYTES),
            "sha256": sha256(RIGHTS_BYTES),
        }],
        "owners": [{
            "pr": OWNER_PR,
            "head": "6" * 40,
            "tree": "8" * 40,
            "handoff_accepted": False,
        }],
        "packets": [{
            "id": "synthetic-source-review",
            "owner_prs": [OWNER_PR],
            "status": "prepared_for_existing_owner",
            "missing_evidence": ["Owner review and source rights remain unverified."],
            "source_imports_admitted": False,
            "source_paths": ["candidate.txt"],
            "latest_source_path_count": 1,
        }],
        "paths": [row],
        "privacy_screening": {
            "checker": {"blob": "a" * 40},
            "screened_paths": 1,
            "finding_count": 0,
            "rule_counts": {},
            "approvals": "empty_object",
        },
        "counts": {
            "source_files": 2,
            "identical_to_main": 1,
            "absent_from_main": 1,
            "divergent_from_main": 0,
            "main_only_files": 0,
            "exception_paths": 1,
            "post_baseline_paths": 1,
        },
    }


class EvidenceAssertions(unittest.TestCase):
    def assert_rejected(self, code: str, function, *args) -> None:
        with self.assertRaises(verify.EvidenceError) as caught:
            function(*args)
        self.assertEqual(str(caught.exception), code)


class DocumentRejectionTests(EvidenceAssertions):
    def setUp(self) -> None:
        self.manifest = synthetic_manifest()
        self.record = synthetic_record(self.manifest)

    def validate(self, record: dict | None = None) -> None:
        verify.verify_document(
            self.record if record is None else record,
            self.manifest,
            manifest_digest(self.manifest),
        )

    def test_pending_owner_packet_is_valid_without_implying_admission(self) -> None:
        before = copy.deepcopy(self.record)
        self.validate()
        self.assertEqual(self.record, before)

    def test_manifest_binding_cannot_be_replaced_by_an_unrelated_digest(self) -> None:
        self.record["source_manifest_sha256"] = "0" * 64
        self.assert_rejected("manifest-binding", self.validate)

    def test_missing_artifact_digest_is_not_an_identity(self) -> None:
        del self.manifest["artifacts"][0]["sha256"]
        self.record["source_manifest_sha256"] = manifest_digest(self.manifest)
        self.assert_rejected("artifact-digest", self.validate)

    def test_boolean_is_not_a_schema_version(self) -> None:
        self.record["schema_version"] = True
        self.assert_rejected("schema-version", self.validate)

    def test_tag_identity_cannot_be_declared_as_the_source_commit(self) -> None:
        self.record["source"]["commit"] = self.record["source"]["tag_object"]
        self.assert_rejected("tag-is-not-source-commit", self.validate)

    def test_override_cannot_silently_reference_an_older_owner_head(self) -> None:
        self.record["paths"][0]["owner_overrides"][0]["head"] = "9" * 40
        self.assert_rejected("stale-owner-head", self.validate)

    def test_duplicate_exception_is_rejected_even_with_adjusted_counts(self) -> None:
        self.record["paths"].append(copy.deepcopy(self.record["paths"][0]))
        self.record["counts"]["exception_paths"] = 2
        self.record["counts"]["post_baseline_paths"] = 2
        self.assert_rejected("duplicate-source-path", self.validate)

    def test_owner_acceptance_cannot_be_invented(self) -> None:
        self.record["owners"][0]["handoff_accepted"] = True
        self.assert_rejected("unproved-owner-acceptance", self.validate)

    def test_completion_claims_cannot_be_invented(self) -> None:
        for claim in self.record["claims"]:
            with self.subTest(claim=claim):
                changed = copy.deepcopy(self.record)
                changed["claims"][claim] = True
                self.assert_rejected("unsupported-completion-claim", self.validate, changed)

    def test_individual_source_admission_cannot_be_invented(self) -> None:
        self.record["paths"][0]["source_import_admitted"] = True
        self.assert_rejected("unproved-source-admission", self.validate)

    def test_packet_source_admission_cannot_be_invented(self) -> None:
        self.record["packets"][0]["source_imports_admitted"] = True
        self.assert_rejected("unproved-packet-admission", self.validate)

    def test_packet_cannot_drop_a_path_by_also_lowering_its_count(self) -> None:
        self.record["packets"][0]["source_paths"] = []
        self.record["packets"][0]["latest_source_path_count"] = 0
        self.assert_rejected("packet-path-membership", self.validate)

    def test_packet_membership_cannot_duplicate_a_source_path(self) -> None:
        packet = self.record["packets"][0]
        packet["source_paths"] *= 2
        packet["latest_source_path_count"] = 2
        self.assert_rejected("packet-path-membership", self.validate)

    def test_packet_count_must_be_an_exact_integer_count(self) -> None:
        for count in (2, 1.0, True):
            with self.subTest(count=count, value_type=type(count).__name__):
                changed = copy.deepcopy(self.record)
                changed["packets"][0]["latest_source_path_count"] = count
                self.assert_rejected("packet-path-count", self.validate, changed)

    def test_row_cannot_change_packets_without_changing_the_partition(self) -> None:
        other = copy.deepcopy(self.record["packets"][0])
        other.update({"id": "another-packet", "source_paths": [], "latest_source_path_count": 0})
        self.record["packets"].append(other)
        self.record["paths"][0]["packet"] = other["id"]
        self.assert_rejected("packet-path-membership", self.validate)

    def test_unselected_destination_may_remain_null(self) -> None:
        self.record["paths"][0]["proposed_destination"] = None
        self.record["paths"][0]["destination_status"] = "unselected"
        self.validate()

    def test_destination_requires_a_normalized_relative_path(self) -> None:
        for destination in ("/outside.txt", "../outside.txt", "nested/../outside.txt", "nested//file.txt", "", "nested\\file.txt"):
            with self.subTest(destination=destination):
                changed = copy.deepcopy(self.record)
                changed["paths"][0]["proposed_destination"] = destination
                self.assert_rejected("source-path", self.validate, changed)

    def test_destination_status_must_match_the_destination_decision(self) -> None:
        cases = [
            (None, "tentative_owner_review_required"),
            ("candidate.txt", "unselected"),
            ("candidate.txt", "approved"),
        ]
        for destination, status in cases:
            with self.subTest(destination=destination, status=status):
                changed = copy.deepcopy(self.record)
                changed["paths"][0].update({
                    "proposed_destination": destination,
                    "destination_status": status,
                })
                self.assert_rejected("destination-status", self.validate, changed)

    def test_rights_clearance_cannot_be_invented(self) -> None:
        self.record["rights_evidence"][0]["status"] = "approved"
        self.assert_rejected("unproved-rights-clearance", self.validate)

    def test_rights_path_cannot_escape_the_source_tree(self) -> None:
        self.record["rights_evidence"][0]["path"] = "/outside-rights.txt"
        self.assert_rejected("source-path", self.validate)

    def test_rights_declaration_must_reference_the_selected_source_commit(self) -> None:
        self.record["rights_evidence"][0]["source_commit"] = self.record["source"]["root"]
        self.assert_rejected("rights-source-commit", self.validate)

    def test_rights_declaration_requires_complete_object_and_content_digests(self) -> None:
        for field, code in (("blob", "rights-blob"), ("sha256", "rights-content-digest")):
            with self.subTest(field=field):
                changed = copy.deepcopy(self.record)
                changed["rights_evidence"][0][field] = "not-a-digest"
                self.assert_rejected(code, self.validate, changed)

    def test_rights_reference_must_resolve_to_a_declared_evidence_item(self) -> None:
        self.record["paths"][0]["rights_evidence_ids"] = ["nonexistent-evidence"]
        self.assert_rejected("unknown-rights-evidence", self.validate)

    def test_screening_cannot_be_promoted_to_approval(self) -> None:
        self.record["paths"][0]["screening"]["approval"] = True
        self.assert_rejected("unproved-screening-approval", self.validate)

    def test_screening_summary_cannot_disagree_with_its_path_results(self) -> None:
        cases = [
            ("screened_paths", 0),
            ("finding_count", 17),
            ("rule_counts", {"fictional-rule": 1}),
            ("approvals", "approved"),
        ]
        for field, value in cases:
            with self.subTest(field=field):
                changed = copy.deepcopy(self.record)
                changed["privacy_screening"][field] = value
                self.assert_rejected("screening-summary-mismatch", self.validate, changed)

    def test_record_counts_are_nonnegative_integers(self) -> None:
        for value in (2.0, True, -1):
            with self.subTest(value=value, value_type=type(value).__name__):
                changed = copy.deepcopy(self.record)
                changed["counts"]["source_files"] = value
                self.assert_rejected("invalid-count", self.validate, changed)

    def test_duplicate_json_keys_are_rejected_at_any_depth(self) -> None:
        cases = [
            '{"scope": "one", "scope": "two"}',
            '{"claims": {"merged": false, "merged": true}}',
        ]
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "record.json"
            for content in cases:
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    self.assert_rejected("duplicate-json-key", verify.load_json, path)

    def test_non_finite_json_is_not_accepted_as_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "record.json"
            for literal in ("NaN", "Infinity", "-Infinity"):
                with self.subTest(literal=literal):
                    path.write_text('{"value": ' + literal + '}', encoding="utf-8")
                    self.assert_rejected("non-finite-json", verify.load_json, path)


class ArtifactIdentityTests(EvidenceAssertions):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.manifest = synthetic_manifest()
        for name in ("example.bundle", "example-copy.bundle"):
            (self.root / name).write_bytes(ARTIFACT_BYTES)

    def test_each_declared_instance_is_verified(self) -> None:
        self.assertEqual(verify.verify_artifacts(self.manifest, [self.root]), 2)

    def test_missing_primary_or_alias_is_rejected(self) -> None:
        for name in ("example.bundle", "example-copy.bundle"):
            with self.subTest(name=name):
                path = self.root / name
                path.unlink()
                self.assert_rejected(
                    "artifact-missing", verify.verify_artifacts, self.manifest, [self.root]
                )
                path.write_bytes(ARTIFACT_BYTES)

    def test_same_size_modified_bytes_fail_the_recorded_hash(self) -> None:
        modified = b"X" + ARTIFACT_BYTES[1:]
        self.assertEqual(len(modified), len(ARTIFACT_BYTES))
        (self.root / "example.bundle").write_bytes(modified)
        self.assert_rejected(
            "artifact-digest-mismatch", verify.verify_artifacts, self.manifest, [self.root]
        )

    def test_conflicting_second_location_is_not_hidden_by_a_valid_first_copy(self) -> None:
        second = self.root / "second-location"
        second.mkdir()
        (second / "example.bundle").write_bytes(b"X" + ARTIFACT_BYTES[1:])
        self.assert_rejected(
            "artifact-digest-mismatch",
            verify.verify_artifacts,
            self.manifest,
            [self.root, second],
        )


class GitIdentityTests(EvidenceAssertions):
    """Small independent histories expose evidence that JSON shape cannot prove."""

    def git(self, repo: Path, *args: str) -> str:
        owned_root = Path(self.temporary.name).resolve()
        resolved_repo = repo.resolve()
        if not resolved_repo.is_relative_to(owned_root):
            raise ValueError("fixture-repository-outside-temporary-directory")
        result = subprocess.run(
            ["git", "-C", str(resolved_repo), "-c", "core.hooksPath=" + os.devnull, *args],
            env=fixture_git_environment(),
            capture_output=True,
            check=True,
        )
        return result.stdout.decode("utf-8").strip()

    def commit(self, repo: Path, message: str) -> str:
        self.git(repo, "add", "--all")
        self.git(repo, "-c", "commit.gpgSign=false", "commit", "--quiet", "-m", message)
        return self.git(repo, "rev-parse", "HEAD")

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.archive = root / "archive"
        self.public = root / "public"
        for repo in (self.archive, self.public):
            repo.mkdir()
            self.git(repo, "init", "--quiet", "--initial-branch=main", "--object-format=sha1")

        same = b"Same bytes in both independent histories.\n"
        archive_only = b"Present since the recovered snapshot root.\n"
        changed = b"Recovered change after the snapshot root.\n"
        introduced = b"New recovered file after the snapshot root.\n"
        maintained = b"Independently maintained implementation.\n"
        proposed = b"An existing owner's alternative implementation.\n"

        for path, content in {
            "same.txt": same,
            "rights.txt": RIGHTS_BYTES,
            "archive-only.txt": archive_only,
            "changed.txt": b"The earlier recovered version.\n",
        }.items():
            (self.archive / path).write_bytes(content)
        (self.archive / "same.txt").chmod(0o755)
        baseline = self.commit(self.archive, "Synthetic archive root")
        (self.archive / "changed.txt").write_bytes(changed)
        (self.archive / "introduced.txt").write_bytes(introduced)
        tip = self.commit(self.archive, "Synthetic recovered change")
        self.git(self.archive, "-c", "tag.gpgSign=false", "tag", "-a", "synthetic-release", "-m", "Synthetic tag", tip)

        for path, content in {
            "same.txt": same,
            "rights.txt": RIGHTS_BYTES,
            "changed.txt": maintained,
            "main-only.txt": b"An independently maintained file.\n",
        }.items():
            (self.public / path).write_bytes(content)
        main = self.commit(self.public, "Synthetic maintained root")
        self.git(self.public, "update-ref", "refs/remotes/origin/main", main)
        (self.public / "changed.txt").write_bytes(proposed)
        (self.public / "introduced.txt").write_bytes(introduced)
        owner_head = self.commit(self.public, "Synthetic existing owner change")
        self.owner_ref = "refs/remotes/origin/pr/" + str(OWNER_PR)
        self.git(self.public, "update-ref", self.owner_ref, owner_head)

        self.manifest = synthetic_manifest()
        self.record = synthetic_record(self.manifest)
        # These Git fixtures exercise source/owner/rights identity, not a scanner execution receipt.
        self.record.pop("privacy_screening")
        self.record["source"] = {
            "root": baseline,
            "commit": tip,
            "tree": self.git(self.archive, "rev-parse", tip + "^{tree}"),
            "tag_object": self.git(self.archive, "rev-parse", "refs/tags/synthetic-release"),
            "commit_count": 2,
        }
        self.record["rights_evidence"][0]["source_commit"] = tip
        self.record["public_main"] = {
            "commit": main,
            "tree": self.git(self.public, "rev-parse", main + "^{tree}"),
        }
        self.record["owners"][0].update({
            "head": owner_head,
            "tree": self.git(self.public, "rev-parse", owner_head + "^{tree}"),
        })
        rows = [
            pending_path("archive-only.txt", archive_only, False),
            pending_path("changed.txt", changed, True),
            pending_path("introduced.txt", introduced, True),
        ]
        rows[1]["main"] = {"blob": blob_id(maintained), "mode": "100644"}
        rows[1]["main_status"] = "divergent"
        rows[1]["owner_overrides"] = [{
            "pr": OWNER_PR,
            "head": owner_head,
            "entry": {"blob": blob_id(proposed), "mode": "100644"},
            "status": "divergent",
        }]
        rows[2]["owner_overrides"] = [{
            "pr": OWNER_PR,
            "head": owner_head,
            "entry": {"blob": blob_id(introduced), "mode": "100644"},
            "status": "identical",
        }]
        self.record["paths"] = rows
        self.record["packets"][0].update({
            "source_paths": ["archive-only.txt", "changed.txt", "introduced.txt"],
            "latest_source_path_count": 3,
        })
        self.record["counts"] = {
            "source_files": 5,
            "identical_to_main": 2,
            "absent_from_main": 2,
            "divergent_from_main": 1,
            "main_only_files": 1,
            "exception_paths": 3,
            "post_baseline_paths": 2,
            "post_baseline_commits": 1,
            "source_blob_present_in_owner_heads": 1,
            "post_baseline_blob_present_in_owner_heads": 1,
            "shared_paths_with_mode_difference": 1,
            "identical_blob_paths_with_mode_difference": 1,
        }

    def validate_document(self) -> None:
        verify.verify_document(self.record, self.manifest, manifest_digest(self.manifest))

    def validate_git(self) -> None:
        verify.verify_git(self.record, self.archive, self.public)

    def test_independent_source_main_and_owner_histories_match_the_record(self) -> None:
        self.validate_document()
        self.validate_git()

    def test_verifier_refuses_an_empty_git_operation(self) -> None:
        before = self.git(self.public, "show-ref")
        self.assert_rejected("git-read-operation", verify.git, self.public)
        self.assertEqual(self.git(self.public, "show-ref"), before)

    def test_verifier_refuses_git_writes_without_changing_refs_or_config(self) -> None:
        refs_before = self.git(self.public, "show-ref")
        config = self.public / ".git" / "config"
        config_before = config.read_bytes()
        operations = [
            ("update-ref", "refs/heads/unexpected", self.record["public_main"]["commit"]),
            ("config", "--local", "fixture.forbidden", "true"),
        ]
        for operation in operations:
            with self.subTest(operation=operation[0]):
                self.assert_rejected("git-read-operation", verify.git, self.public, *operation)
                self.assertEqual(self.git(self.public, "show-ref"), refs_before)
                self.assertEqual(config.read_bytes(), config_before)

    def test_verifier_refuses_transport_operations_without_side_effects(self) -> None:
        public_refs = self.git(self.public, "show-ref")
        archive_refs = self.git(self.archive, "show-ref")
        clone_path = Path(self.temporary.name) / "unexpected-clone"
        operations = [
            ("fetch", str(self.archive), "HEAD"),
            ("push", str(self.archive), "HEAD:refs/heads/unexpected"),
            ("clone", str(self.archive), str(clone_path)),
        ]
        for operation in operations:
            with self.subTest(operation=operation[0]):
                self.assert_rejected("git-read-operation", verify.git, self.public, *operation)
                self.assertEqual(self.git(self.public, "show-ref"), public_refs)
                self.assertEqual(self.git(self.archive, "show-ref"), archive_refs)
                self.assertFalse((self.public / ".git" / "FETCH_HEAD").exists())
                self.assertFalse(clone_path.exists())

    def test_fixture_helper_refuses_a_repository_outside_its_temporary_directory(self) -> None:
        with tempfile.TemporaryDirectory() as outside_name:
            outside = Path(outside_name)
            sentinel = outside / "untouched.txt"
            sentinel.write_bytes(b"Fictional external sentinel.\n")
            with self.assertRaisesRegex(ValueError, "fixture-repository-outside-temporary-directory"):
                self.git(outside, "init", "--quiet")
            self.assertEqual(list(outside.iterdir()), [sentinel])
            self.assertEqual(sentinel.read_bytes(), b"Fictional external sentinel.\n")

    def test_omitted_root_existing_exception_is_rejected_after_counts_are_adjusted(self) -> None:
        self.record["paths"].pop(0)
        self.record["counts"]["exception_paths"] -= 1
        self.record["packets"][0]["source_paths"].remove("archive-only.txt")
        self.record["packets"][0]["latest_source_path_count"] -= 1
        self.validate_document()
        self.assert_rejected("git-exception-coverage", self.validate_git)

    def test_omitted_post_baseline_path_is_rejected_after_counts_are_adjusted(self) -> None:
        self.record["paths"].pop(2)
        self.record["counts"]["exception_paths"] -= 1
        self.record["counts"]["post_baseline_paths"] -= 1
        self.record["packets"][0]["source_paths"].remove("introduced.txt")
        self.record["packets"][0]["latest_source_path_count"] -= 1
        self.validate_document()
        self.assert_rejected("git-delta-coverage", self.validate_git)

    def test_tag_object_cannot_evade_type_check_using_a_different_tag_hash(self) -> None:
        original = self.record["source"]["tag_object"]
        self.git(self.archive, "-c", "tag.gpgSign=false", "tag", "-a", "another-tag", "-m", "Another synthetic tag")
        self.record["source"]["commit"] = original
        self.record["source"]["tag_object"] = self.git(self.archive, "rev-parse", "refs/tags/another-tag")
        self.record["rights_evidence"][0]["source_commit"] = original
        self.validate_document()
        self.assert_rejected("git-object-not-commit", self.validate_git)

    def test_well_formed_but_wrong_content_digest_is_rejected(self) -> None:
        self.record["paths"][1]["source"]["sha256"] = "0" * 64
        self.validate_document()
        self.assert_rejected("source-content-mismatch", self.validate_git)

    def test_advanced_owner_ref_invalidates_the_pinned_comparison(self) -> None:
        (self.public / "changed.txt").write_bytes(b"A newer fictional owner change.\n")
        newer = self.commit(self.public, "Synthetic owner advance")
        self.git(self.public, "update-ref", self.owner_ref, newer)
        self.validate_document()
        self.assert_rejected("stale-owner-ref", self.validate_git)

    def test_omitted_owner_difference_is_detected_from_actual_owner_objects(self) -> None:
        self.record["paths"][1]["owner_overrides"] = []
        self.validate_document()
        self.assert_rejected("owner-comparison-mismatch", self.validate_git)

    def test_rights_declaration_cannot_name_an_unrelated_or_missing_file(self) -> None:
        for path in ("same.txt", "missing-rights.txt"):
            with self.subTest(path=path):
                self.record["rights_evidence"][0]["path"] = path
                self.validate_document()
                self.assert_rejected("rights-object-mismatch", self.validate_git)

    def test_rights_declaration_cannot_borrow_another_files_git_blob(self) -> None:
        self.record["rights_evidence"][0]["blob"] = self.record["paths"][0]["source"]["blob"]
        self.validate_document()
        self.assert_rejected("rights-object-mismatch", self.validate_git)

    def test_rights_declaration_digest_must_match_the_actual_git_bytes(self) -> None:
        self.record["rights_evidence"][0]["sha256"] = sha256(b"A different fictional declaration.\n")
        self.validate_document()
        self.assert_rejected("rights-content-mismatch", self.validate_git)

    def test_derived_owner_and_mode_counts_are_recomputed_from_git(self) -> None:
        original_counts = self.record["counts"].copy()
        fields = (
            "post_baseline_commits",
            "source_blob_present_in_owner_heads",
            "post_baseline_blob_present_in_owner_heads",
            "shared_paths_with_mode_difference",
            "identical_blob_paths_with_mode_difference",
        )
        for field in fields:
            with self.subTest(field=field):
                self.record["counts"] = {**original_counts, field: 0}
                self.validate_document()
                self.assert_rejected("git-counts", self.validate_git)


if __name__ == "__main__":
    unittest.main()
