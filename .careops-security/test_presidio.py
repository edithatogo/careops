# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Synthetic Git-range, destination, offline and redaction acceptance tests."""

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


scan, gate = module("presidio_scan"), module("pre_push")
POLICY = json.loads((HERE / "presidio-policy.json").read_text())


REPO = 'fictional/example'
BASE, TIP, HEAD = ('a' * 40, 'b' * 40, 'c' * 40)
ADDR = '123+fictional@users.noreply.github.com'
MESSAGE = f'Validate source (#5)\n\nCo-authored-by: Fictional <{ADDR}>\n\n'
ENV = {'GITHUB_REPOSITORY': REPO, 'GITHUB_EVENT_NAME': 'push', 'GITHUB_REF': 'refs/heads/main',
       'GITHUB_ACTIONS': 'true', 'GITHUB_REF_PROTECTED': 'true', 'GITHUB_SHA': TIP}
COMMIT = f'repos/{REPO}/commits/{TIP}'
PR = f'repos/{REPO}/pulls/5'
AUTHORS = PR + '/commits?per_page=100'


def proof_data(message=MESSAGE):
    return {
        COMMIT: {'sha': TIP, 'parents': [{'sha': BASE}], 'committer': {'login': 'web-flow'},
                 'commit': {'message': message.rstrip('\n'),
                            'verification': {'verified': True, 'reason': 'valid'}}},
        PR: {'number': 5, 'merged': True, 'merge_commit_sha': TIP,
             'base': {'ref': 'main', 'repo': {'full_name': REPO, 'visibility': 'public', 'private': False}},
             'head': {'sha': HEAD}, 'commits': 1},
        AUTHORS: [{'sha': HEAD, 'author': {'id': 123, 'login': 'fictional'},
                   'commit': {'message': 'Synthetic source change', 'author': {'email': ADDR}}}],
    }


def bind(data=None, env=ENV, message=MESSAGE):
    data = proof_data(message) if data is None else data
    return gate.verified_bindings(REPO, BASE, TIP, message, 1, env, data.__getitem__)


class AttributionTests(unittest.TestCase):
    def test_exact_positive(self):
        bindings = bind()
        blob = gate.digest(MESSAGE)
        start = MESSAGE.index(ADDR)
        self.assertEqual(frozenset({(gate.digest('message:' + blob), blob, 1, start,
                                     start + len(ADDR), gate.digest(ADDR))}), bindings)

    def test_wrong_events_do_not_query_api(self):
        for key, wrong in [('GITHUB_REPOSITORY', 'fictional/fork'), ('GITHUB_EVENT_NAME', 'pull_request'),
                           ('GITHUB_REF', 'refs/heads/topic'), ('GITHUB_REF_PROTECTED', 'false'),
                           ('GITHUB_SHA', HEAD), ('GITHUB_ACTIONS', 'false')]:
            observer = Mock()
            self.assertFalse(gate.verified_bindings(REPO, BASE, TIP, MESSAGE, 1, ENV | {key: wrong}, observer))
            observer.assert_not_called()

    def test_body_or_incomplete_footer_not_considered(self):
        for msg in [MESSAGE + 'Further prose\n', f'Validate source (#5)\nCo-authored-by: Fictional <{ADDR}>',
                    MESSAGE.replace('Co-authored-by:', 'Signed-off-by:')]:
            self.assertFalse(bind(message=msg))

    def test_different_domain_and_unlinked_addresses_are_not_excluded(self):
        for address in [ADDR + '.invalid', ADDR.replace('123+', '456+'), 'person@example.invalid',
                        'fictional@users.noreply.github.com']:
            self.assertFalse(bind(message=MESSAGE.replace(ADDR, address)))

    def test_legacy_login_address_requires_exact_public_association(self):
        legacy = ADDR.split('+', 1)[1]
        message = MESSAGE.replace(ADDR, legacy)
        data = proof_data(message)
        self.assertFalse(bind(data, message=message))
        data[AUTHORS][0]['commit']['author']['email'] = legacy
        self.assertEqual(1, len(bind(data, message=message)))

    def test_invalid_commit_proof(self):
        for field, value in [('sha', HEAD), ('committer', {'login': 'fictional'}),
                             ('parents', [{'sha': HEAD}]), ('parents', [{'sha': BASE}, {'sha': HEAD}])]:
            data = proof_data()
            data[COMMIT][field] = value
            self.assertFalse(bind(data))
        data = proof_data()
        data[COMMIT]['commit']['verification']['verified'] = False
        self.assertFalse(bind(data))
        data = proof_data()
        data[COMMIT]['commit']['message'] += '\nUnverified content'
        self.assertFalse(bind(data))

    def test_wrong_pr_proof(self):
        for field, value in [('merged', False), ('merge_commit_sha', HEAD), ('number', 6), ('commits', 101)]:
            data = proof_data()
            data[PR][field] = value
            self.assertFalse(bind(data))
        data = proof_data()
        data[PR]['base']['repo']['private'] = True
        self.assertFalse(bind(data))
        data = proof_data()
        data[PR]['base']['ref'] = 'topic'
        self.assertFalse(bind(data))

    def test_rebase_does_not_supply_a_distinct_merge_message(self):
        data = proof_data()
        data[AUTHORS][0]['commit']['message'] = MESSAGE.rstrip('\n')
        self.assertFalse(bind(data))

    def test_public_handle_or_exact_commit_association_missing(self):
        for field in ['author', 'commit', 'sha']:
            data = proof_data()
            data[AUTHORS][0].pop(field)
            self.assertFalse(bind(data))
        data = proof_data()
        data[AUTHORS][0]['commit']['author']['email'] = 'fictional@example.invalid'
        self.assertFalse(bind(data))

    def test_partial_or_unavailable_metadata(self):
        data = proof_data()
        data[PR]['commits'] = 2
        self.assertFalse(bind(data))
        self.assertFalse(bind({}))
        self.assertFalse(gate.verified_bindings(REPO, BASE, TIP, MESSAGE, 1, ENV,
                                                Mock(side_effect=OSError('unavailable'))))

    def test_only_exact_email_finding_can_match(self):
        verified = bind()
        row, = verified
        keys = ('identity', 'blob_sha256', 'entity_index', 'start', 'end', 'value_sha256')
        finding = dict(zip(keys, row, strict=True))
        item = {**finding, 'text': MESSAGE}
        self.assertTrue(gate.admits_finding(item, finding, verified))
        for key, bad in [('identity', 'a' * 64), ('blob_sha256', 'a' * 64), ('entity_index', 0),
                         ('entity_index', True), ('start', row[3] - 1), ('end', row[4] + 1),
                         ('value_sha256', 'a' * 64)]:
            self.assertFalse(gate.admits_finding(item, finding | {key: bad}, verified))
        self.assertFalse(gate.admits_finding(item | {'text': MESSAGE + 'altered'}, finding, verified))

    def test_transport_passes_only_one_verified_detector_row(self):
        approved = bind()
        row, = approved
        keys = ('identity', 'blob_sha256', 'entity_index', 'start', 'end', 'value_sha256')
        finding = dict(zip(keys, row, strict=True))
        item = {'identity': row[0], 'blob_sha256': row[1], 'text': MESSAGE}

        def result(details):
            def worker(*_args, **_kwargs):
                return json.dumps({'protocol': 1, 'checked': 1, 'findings': [
                    {'identity': item['identity'], 'details': details},
                ]}).encode()
            return worker

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            python = root / '.venv-careops-presidio/bin/python'
            python.parent.mkdir(parents=True)
            python.touch()
            with (
                patch.object(gate, 'load_rejections', return_value=set()),
                patch.object(gate, 'load_reviews', return_value={'findings': []}),
            ):
                with self.assertRaises(gate.Refusal):
                    gate.scanner(root, [item], POLICY, result([finding]))
                gate.scanner(root, [item], POLICY, result([finding]), attribution=approved)
                with self.assertRaises(gate.Refusal):
                    gate.scanner(root, [item], POLICY, result([finding, dict(finding, start=0)]),
                                 attribution=approved)

    def test_unlinked_canonical_address_still_flagged_next_to_verified_span(self):
        other = '456+elsewhere@users.noreply.github.com'
        message = MESSAGE.rstrip('\n') + f'\nCo-authored-by: Other <{other}>\n\n'
        proof, = bind(message=message)
        self.assertEqual(gate.digest(ADDR), proof[-1])
        self.assertNotEqual(gate.digest(other), proof[-1])


class DestinationTests(unittest.TestCase):
    def test_only_explicit_private_repository(self):
        calls = []

        def command(args):
            calls.append(args)
            return (
                json.dumps(
                    {
                        "private": True,
                        "visibility": "private",
                        "full_name": POLICY["repository"],
                    }
                ).encode()
                if args[0] == "gh"
                else b""
            )

        self.assertEqual(
            [],
            gate.destination(
                "https://github.com/" + POLICY["repository"] + ".git", POLICY, command
            ),
        )
        self.assertEqual(2, len(calls))
        calls.clear()
        self.assertEqual(
            [],
            gate.destination(
                "https://github.com/" + POLICY["repository"],
                POLICY,
                command,
                advertise=False,
            ),
        )
        self.assertEqual(1, len(calls))
        for url in [
            "https://example.invalid/repo",
            "https://github.com/other/repo.git",
            "https://github.com/" + POLICY["repository"] + ".git?extra=value",
        ]:
            with self.subTest(url_hash=len(url)), self.assertRaises(gate.Refusal):
                gate.destination(url, POLICY, command)

    def test_public_unknown_or_wrong_identity_refused(self):
        for state in [
            {"private": False, "full_name": POLICY["repository"]},
            {},
            {"private": True, "full_name": "other/repo"},
        ]:
            with self.assertRaises(gate.Refusal):
                gate.destination(
                    "https://github.com/" + POLICY["repository"],
                    POLICY,
                    lambda _, state=state: json.dumps(state).encode(),
                )

    def test_explicit_destination_visibility_and_inconsistent_metadata(self):
        policy = gate.load_destination_policy(POLICY)
        self.assertEqual("PUBLIC", policy["requiredVisibility"])
        url = "https://github.com/" + policy["repository"] + ".git"
        for visibility in ("PRIVATE", "PUBLIC"):
            candidate = {**policy, "requiredVisibility": visibility}
            is_private = visibility == "PRIVATE"
            accepted = {"full_name": policy["repository"], "private": is_private, "visibility": visibility.lower()}
            self.assertEqual([], gate.destination(url, candidate, lambda _: json.dumps(accepted).encode(), advertise=False))
            for state in [
                {**accepted, "private": not is_private},
                {**accepted, "visibility": "public" if is_private else "private"},
                {**accepted, "full_name": "other/repo"},
                {**accepted, "private": 0},
                {},
            ]:
                with self.subTest(visibility=visibility, state=state), self.assertRaises(gate.Refusal):
                    gate.destination(url, candidate, lambda _, value=state: json.dumps(value).encode(), advertise=False)
        with self.assertRaises(gate.Refusal):
            gate.destination(url + "?extra=value", policy, lambda _: b"{}")
        with self.assertRaises(gate.Refusal):
            gate.destination(url, {**policy, "requiredVisibility": "UNKNOWN"}, lambda _: b"{}")

    def test_destination_control_required_and_exact(self):
        policy = gate.load_destination_policy(POLICY)
        with tempfile.TemporaryDirectory() as directory, patch.object(gate, "HERE", Path(directory)):
            path = Path(directory) / "destination-policy.json"
            with self.assertRaises(FileNotFoundError):
                gate.load_destination_policy(POLICY)
            for candidate in [
                {**policy, "repository": "other/repo"},
                {**policy, "host": "example.invalid"},
                {**policy, "requiredVisibility": "UNKNOWN"},
                {**policy, "schemaVersion": True},
            ]:
                path.write_text(json.dumps(candidate))
                with self.assertRaises(gate.Refusal):
                    gate.load_destination_policy(POLICY)
            path.write_text(json.dumps(policy)[:-1] + ', "requiredVisibility": "PUBLIC"}')
            with self.assertRaises(gate.Refusal):
                gate.load_destination_policy(POLICY)
            path.write_text(json.dumps(policy))
            self.assertEqual(policy, gate.load_destination_policy(POLICY))

    def test_invalid_push_and_nonbranch_refused(self):
        for payload in [
            b"bad line",
            ("refs/heads/a " + "a" * 40 + " refs/tags/v1 " + "0" * 40).encode(),
        ]:
            with self.assertRaises(gate.Refusal):
                gate.push_rows(payload)

    def test_missing_scanner_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(gate.Refusal):
            gate.scanner(Path(d), [], POLICY)

    def test_scanner_sends_only_reviews_for_exact_batch_bindings(self):
        item = {"identity": "a" * 64, "blob_sha256": "b" * 64, "text": "Fictional scanner input"}
        matching = {
            "identity": item["identity"],
            "blob_sha256": item["blob_sha256"],
            "entity_index": 0,
            "start": 0,
            "end": 9,
            "value_sha256": "c" * 64,
            "reason": "synthetic test fixture",
            "reviewer": "offline test",
        }
        controls = {
            "schemaVersion": 1,
            "findings": [
                matching,
                dict(matching, identity="d" * 64),
                dict(matching, blob_sha256="e" * 64),
            ],
        }

        def command(args, *, data, timeout):
            payload = json.loads(data)
            self.assertEqual([item], payload["items"])
            self.assertEqual([matching], payload["reviews"]["findings"])
            return json.dumps({"protocol": 1, "checked": 1, "findings": []}).encode()

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            python = root / ".venv-careops-presidio/bin/python"
            python.parent.mkdir(parents=True)
            python.touch()
            with (
                patch.object(gate, "load_rejections", return_value=set()),
                patch.object(gate, "load_reviews", return_value=controls) as load,
            ):
                gate.scanner(root, [item], POLICY, command)
            load.assert_called_once_with(POLICY)

    def test_failed_commands_never_echo_output(self):
        result = subprocess.CompletedProcess([], 1, b"private-output", b"private-error")
        with (
            patch.object(gate.subprocess, "run", return_value=result),
            contextlib.redirect_stderr(io.StringIO()) as err,
            self.assertRaises(gate.Refusal),
        ):
            gate.run(["fictional-command"])
        self.assertEqual("", err.getvalue())

    def test_notification_failure_does_not_authorise_push(self):
        with (
            patch.object(gate.sys, "platform", "darwin"),
            patch.object(gate.subprocess, "run", side_effect=OSError),
        ):
            gate.notify()  # Only the optional notification is swallowed; main returns failure.

    def test_final_destination_readback_refuses_changed_or_unavailable_refs(self):
        with patch.object(gate, "check_transport_rewrites") as rewrite:
            with patch.object(gate, "destination", return_value=["old", "new"]):
                gate.confirm_destination("qualified-url", POLICY, ["old"])
            rewrite.assert_called_once()
            with patch.object(gate, "destination", return_value=["new"]):
                with self.assertRaises(gate.Refusal):
                    gate.confirm_destination("qualified-url", POLICY, ["old"])
            with patch.object(gate, "destination", side_effect=gate.Refusal("unavailable")):
                with self.assertRaises(gate.Refusal):
                    gate.confirm_destination("qualified-url", POLICY, ["old"])

    def test_legacy_timeout_refuses_before_final_destination_check(self):
        payload = ("refs/heads/a " + "a" * 40 + " refs/heads/a " + "0" * 40 + "\n").encode()

        def command(args, **kwargs):
            if args[0] == "git":
                return str(HERE.parent).encode()
            self.assertEqual(gate.LEGACY_AUDIT_TIMEOUT_SECONDS, kwargs["timeout"])
            raise subprocess.TimeoutExpired(args, kwargs["timeout"])

        with (
            patch.object(gate.sys, "argv", ["pre_push.py", "origin", "qualified-url", "--legacy", "legacy.py"]),
            patch.object(gate.sys, "stdin", types.SimpleNamespace(buffer=io.BytesIO(payload))),
            patch.object(gate, "run", side_effect=command),
            patch.object(gate, "git", return_value=b"false"),
            patch.object(gate, "check_transport_rewrites"),
            patch.object(gate, "destination", return_value=[]),
            patch.object(gate, "scan_outgoing"),
            patch.object(gate, "confirm_destination") as confirm,
            patch.object(gate, "notify"),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(1, gate.main())
            confirm.assert_not_called()


class GitScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic")
        self.git("config", "user.email", "synthetic@example.invalid")
        (self.root / "sample.txt").write_text("ordinary source")
        self.base = self.commit()

    def git(self, *args):
        return scan.git(self.root, *args)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Synthetic source update")
        return self.git("rev-parse", "HEAD").decode().strip()

    def test_intermediate_deleted_text_and_message_preserved(self):
        text = "".join(map(chr, [74, 97, 110, 101, 32, 68, 111, 101]))
        (self.root / "temporary.txt").write_text(text)
        self.commit()
        (self.root / "temporary.txt").unlink()
        tip = self.commit()
        items = scan.selected_text(self.root, tip, [self.base], POLICY)
        self.assertTrue(any(x["text"] == text for x in items))
        self.assertTrue(any("Synthetic source update" in x["text"] for x in items))
        self.assertTrue(all(len(x["identity"]) == 64 for x in items))

    def test_index_cannot_hide_outgoing_blob(self):
        (self.root / "sample.txt").write_text("outgoing text")
        tip = self.commit()
        (self.root / "sample.txt").write_text("different staged text")
        self.git("add", "sample.txt")
        items = scan.selected_text(self.root, tip, [self.base], POLICY)
        self.assertTrue(any(x["text"] == "outgoing text" for x in items))
        self.assertFalse(any(x["text"] == "different staged text" for x in items))

    def test_scope_limit_fails_instead_of_truncating(self):
        (self.root / "sample.txt").write_text("changed source")
        tip = self.commit()
        with self.assertRaises(scan.Refusal):
            scan.selected_text(
                self.root, tip, [self.base], {**POLICY, "maxTotalBytes": 1}
            )

    def test_batches_cover_intermediate_deleted_text_and_messages(self):
        (self.root / "transient.txt").write_text("fictional transient source")
        self.commit()
        (self.root / "transient.txt").unlink()
        (self.root / "sample.txt").write_text("fictional final source")
        tip = self.commit()
        expected = list({item["identity"]: item for item in
                         scan.iter_selected_text(self.root, tip, [self.base], POLICY)}.values())
        seen = []
        policy = {**POLICY, "maxBlobs": 2, "maxTotalBytes": 1000}

        def inspect(_root, batch, _policy):
            self.assertLessEqual(len(batch), policy["maxBlobs"])
            self.assertLessEqual(sum(len(x["text"].encode()) for x in batch), policy["maxTotalBytes"])
            seen.extend(batch)

        gate.scan_outgoing(self.root, [(tip, self.base)], [self.base], policy, inspect=inspect)
        self.assertGreater(len(expected), policy["maxBlobs"])
        self.assertEqual(expected, seen)
        self.assertTrue(any(x["text"] == "fictional transient source" for x in seen))


class BoundedBatchTests(unittest.TestCase):
    def test_all_distinct_items_scanned_once_across_tips_and_byte_boundaries(self):
        items = [
            {"identity": str(i), "text": value}
            for i, value in enumerate(("a", "éé", "bbb", "c", "dddd"))
        ]
        by_tip = {"one": items[:3], "two": [items[1], *items[3:]]}
        batches = []
        policy = {**POLICY, "maxBlobs": 2, "maxTotalBytes": 5}

        def select(_root, tip, bases, _policy):
            self.assertEqual(["base"], bases)
            yield from by_tip[tip]

        def inspect(_root, batch, _policy):
            self.assertLessEqual(len(batch), 2)
            self.assertLessEqual(sum(len(x["text"].encode()) for x in batch), 5)
            batches.append(list(batch))

        gate.scan_outgoing(Path("."), [("one", "old"), ("two", "old")],
                           ["base"], policy, select=select, inspect=inspect)
        self.assertGreater(len(batches), 1)
        self.assertEqual(items, [item for batch in batches for item in batch])

    def test_late_batch_refusal_blocks_and_empty_scope_checks_model(self):
        items = [{"identity": str(i), "text": "safe"} for i in range(5)]
        calls = []

        def select(_root, _tip, _bases, _policy):
            yield from items

        def refuse_later(_root, batch, _policy):
            calls.append(list(batch))
            if len(calls) == 2:
                raise gate.Refusal("synthetic_finding")

        policy = {**POLICY, "maxBlobs": 2, "maxTotalBytes": 100}
        with self.assertRaises(gate.Refusal):
            gate.scan_outgoing(Path("."), [("one", "old")], [], policy,
                               select=select, inspect=refuse_later)
        self.assertEqual([2, 2], list(map(len, calls)))
        empty = []
        gate.scan_outgoing(Path("."), [], [], policy,
                           inspect=lambda _root, batch, _policy: empty.append(batch))
        self.assertEqual([[]], empty)

    def test_late_selection_error_never_authorizes_a_partially_scanned_range(self):
        inspected = []

        def select(*_args):
            for number in range(3):
                yield {"identity": str(number), "text": "safe"}
            raise gate.Refusal("git_read_failed")

        with self.assertRaises(gate.Refusal):
            gate.scan_outgoing(Path("."), [("one", "old")], [],
                               {**POLICY, "maxBlobs": 2}, select=select,
                               inspect=lambda _root, batch, _policy: inspected.append(list(batch)))
        self.assertEqual([2], list(map(len, inspected)))

    def test_invalid_or_single_oversized_batch_fails_closed(self):
        item = {"identity": "fixture", "text": "oversized"}
        for changes in ({"maxBlobs": 0}, {"maxTotalBytes": 0},
                        {"maxBlobs": True}, {"maxTotalBytes": 3}):
            with self.subTest(changes=changes), self.assertRaises(gate.Refusal):
                gate.scan_outgoing(Path("."), [("one", "old")], [],
                                   {**POLICY, **changes},
                                   select=lambda *_args: iter([item]),
                                   inspect=lambda *_args: self.fail("must not scan"))

    def test_operational_batches_keep_large_allowed_item_intact(self):
        items = [{"identity": str(i), "text": "x"} for i in range(gate.SCAN_BATCH_ITEMS + 1)]
        items.append({"identity": "large", "text": "x" * (gate.SCAN_BATCH_BYTES + 1)})
        seen = []
        gate.scan_outgoing(Path("."), [("one", "old")], [], POLICY,
                           select=lambda *_args: iter(items),
                           inspect=lambda _root, batch, _policy: seen.append(list(batch)))
        self.assertEqual([gate.SCAN_BATCH_ITEMS, 1, 1], list(map(len, seen)))
        self.assertEqual(items, [item for batch in seen for item in batch])


class EngineUnitTests(unittest.TestCase):
    def test_exact_review_cannot_approve_changed_text(self):
        class Result:
            entity_type, start, end = "PERSON", 0, 4

        class Analyzer:
            def analyze(self, **_kwargs):
                return [Result()]

        item = {"identity": "a" * 64, "text": "code-only"}
        first = scan.analyze([item], POLICY, Analyzer())
        approval = {
            **first["findings"][0]["details"][0],
            "reason": "synthetic technical token",
            "reviewer": "source-review",
        }
        accepted = scan.analyze([item], POLICY, Analyzer(), {"findings": [approval]})
        self.assertFalse(accepted["findings"])
        changed = scan.analyze(
            [{**item, "text": "other text"}],
            POLICY,
            Analyzer(),
            {"findings": [approval]},
        )
        self.assertTrue(changed["findings"])

    def test_scan_output_contains_no_match_or_filename(self):
        class Result:
            entity_type = "PERSON"
            start = 0
            end = 9

        class Analyzer:
            def analyze(self, **_kwargs):
                return [Result()]

        secret = "synthetic personal content"
        result = scan.analyze(
            [{"identity": "a" * 64, "text": secret}], POLICY, Analyzer()
        )
        output = json.dumps(result)
        self.assertNotIn(secret, output)
        self.assertEqual(["PERSON"], result["findings"][0]["entities"])

    def test_overlap_covers_boundaries(self):
        chunks = []

        class Analyzer:
            def analyze(self, **kwargs):
                chunks.append(kwargs["text"])
                return []

        scan.analyze(
            [{"identity": "a" * 64, "text": "abcdefghijklmno"}],
            {**POLICY, "chunkCharacters": 8, "overlapCharacters": 3},
            Analyzer(),
        )
        self.assertEqual("fgh", chunks[0][-3:])
        self.assertTrue(chunks[1].startswith("fgh"))


class ManagedInstallationTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("gitleaks"), "Qualified Gitleaks is required")
    def test_scoped_staged_reviews_keep_legacy_chain_and_rollback(self):
        """Exercise a complete scoped install in disposable repositories."""
        installer = module("install_managed")
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            root = base / "repo"
            subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
            source = root / ".careops-security"
            source.mkdir()
            shutil.copyfile(HERE / "install_managed.py", source / "install_managed.py")
            for name in installer.FILES:
                shutil.copyfile(HERE / name, source / name)
            (source / "gitleaks-reviewed.ignore").write_bytes(b"# Historical reviews\n")
            fictional = root / "fictional.py"
            fictional.write_text('api_key = "' + "ghp_" + "4V5U5WT5W1wx6RY7mRkC3dxpqqEa6A2aBCDe" + '"  # gitleaks:allow\n')
            subprocess.run(["git", "-C", str(root), "add", "fictional.py"], check=True, capture_output=True)
            raw_report = base / "report.json"
            scan = subprocess.run(
                ["gitleaks", "git", ".", "--pre-commit", "--staged", "--gitleaks-ignore-path", "/dev/null",
                 "--ignore-gitleaks-allow", "--redact", "--no-banner", "--report-format", "json", "--report-path", str(raw_report)],
                cwd=root, capture_output=True, check=False,
            )
            self.assertEqual(1, scan.returncode)
            finding = json.loads(raw_report.read_text())[0]
            review = {"path": finding["File"], "blob_sha256": hashlib.sha256(fictional.read_bytes()).hexdigest(),
                      "rule": finding["RuleID"], "start_line": finding["StartLine"], "end_line": finding["EndLine"],
                      "start_column": finding["StartColumn"], "end_column": finding["EndColumn"],
                      "reason": "Fictional test value.", "reviewer": "fixture-reviewer"}
            config = b'title="default"\n[extend]\nuseDefault=true\n'
            (source / "gitleaks-reviewed-staged.json").write_text(json.dumps({
                "schemaVersion": 1, "scannerVersion": "8.30.1", "config_sha256": hashlib.sha256(config).hexdigest(),
                "reviews": [review],
            }))
            subprocess.run(["git", "-C", str(root), "add", ".careops-security/gitleaks_staged.py",
                            ".careops-security/gitleaks-reviewed-staged.json"], check=True, capture_output=True)
            env_dir = root / ".venv-careops-privacy-hooks"
            subprocess.run([sys._base_executable, "-m", "venv", "--without-pip", str(env_dir)], check=True, capture_output=True)
            bundle = root / ".git/careops-privacy-hooks-v1"
            hooks = bundle / "hooks"
            hooks.mkdir(parents=True)
            (bundle / "gitleaks-reviewed.ignore").write_bytes(b"# Historical reviews\n")
            (bundle / "registry.json").write_text(json.dumps({"checkouts": {str(root): {}}}))
            baseline = (
                b"import os,subprocess,sys\nfrom pathlib import Path\n"
                b"root=Path.cwd().resolve()\nenv=dict(os.environ)\n"
                b"gitleaks=['gitleaks','git','.','--gitleaks-ignore-path','/dev/null','--ignore-gitleaks-allow','--redact','--no-banner']\n"
                b"def run(command,**kwargs): return subprocess.run(command,check=False,**kwargs).returncode\n"
                b"event=sys.argv[1]\nfailed=0\nif event=='pre-commit':\n"
                b"        Path(os.environ['CHAIN_MARKER']).write_text('previous\\n')\n"
                b"        failed|=bool(run(['git','diff','--cached','--check'],env=env))\n"
                + installer.STAGED_SCAN_LINE
                + b"        with Path(os.environ['CHAIN_MARKER']).open('a') as stream: stream.write('privacy\\n')\n"
                  b"elif event=='pre-push':\n        failed=0\nelse: raise SystemExit(1)\nraise SystemExit(int(failed))\n"
            )
            dispatch = bundle / "dispatch.py"
            dispatch.write_bytes(baseline)
            before = ("#!/bin/sh\n# legacy dispatcher " + str(dispatch) + "\nexit 0\n").encode()
            for event in ("pre-commit", "pre-push"):
                (hooks / event).write_bytes(before)
                (hooks / event).chmod(0o700)
            subprocess.run(["git", "-C", str(root), "config", "core.hooksPath", str(hooks)], check=True, capture_output=True)
            driver = """
import hashlib,importlib.util,os,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('installer',sys.argv[1]); installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
original=Path(sys.argv[2]);backup=original.parent/'dispatch.before-staged-reviews.py'
installer.DISPATCHER_BASELINE_SHA256=hashlib.sha256((backup if backup.exists() else original).read_bytes()).hexdigest()
if sys.argv[3]=='fault':
 original=os.replace
 def fail_receipt(source,destination):
  if str(destination).endswith('presidio-hook-installation.json'): raise OSError('synthetic rollback')
  return original(source,destination)
 os.replace=fail_receipt
installer.main(enable_staged_reviews=True)
"""
            command = [str(env_dir / "bin/python"), "-I", "-c", driver, str(source / "install_managed.py"), str(dispatch)]
            failure = subprocess.run([*command, "fault"], cwd=root, capture_output=True, check=False)
            self.assertNotEqual(0, failure.returncode)
            self.assertEqual(baseline, dispatch.read_bytes())
            self.assertEqual(before, (hooks / "pre-commit").read_bytes())
            self.assertEqual(before, (hooks / "pre-push").read_bytes())
            self.assertFalse((bundle / "presidio-hook-installation.json").exists())
            installed = subprocess.run([*command, "ok"], cwd=root, capture_output=True, check=False)
            self.assertEqual(0, installed.returncode, installed.stderr.decode())
            receipt = json.loads((bundle / "presidio-hook-installation.json").read_text())
            guards = receipt["stagedSecretReviewCheckouts"]
            self.assertEqual({str(root)}, set(guards))
            self.assertEqual(installer.render_dispatcher(baseline, guards), dispatch.read_bytes())
            self.assertEqual(baseline, (bundle / "dispatch.before-staged-reviews.py").read_bytes())
            saved_dispatch = dispatch.read_bytes()
            saved_commit = (hooks / "pre-commit").read_bytes()
            saved_push = (hooks / "pre-push").read_bytes()
            saved_receipt = (bundle / "presidio-hook-installation.json").read_bytes()
            control = source / "gitleaks-reviewed-staged.json"
            saved_control = control.read_bytes()
            control.write_bytes(saved_control + b" ")
            subprocess.run(["git", "-C", str(root), "add", ".careops-security/gitleaks-reviewed-staged.json"],
                           check=True, capture_output=True)
            failed_update = subprocess.run([*command, "fault"], cwd=root, capture_output=True, check=False)
            self.assertNotEqual(0, failed_update.returncode)
            self.assertEqual(saved_dispatch, dispatch.read_bytes())
            self.assertEqual(saved_commit, (hooks / "pre-commit").read_bytes())
            self.assertEqual(saved_push, (hooks / "pre-push").read_bytes())
            self.assertEqual(saved_receipt, (bundle / "presidio-hook-installation.json").read_bytes())
            control.write_bytes(saved_control)
            subprocess.run(["git", "-C", str(root), "add", ".careops-security/gitleaks-reviewed-staged.json"],
                           check=True, capture_output=True)
            repeated = subprocess.run([*command, "ok"], cwd=root, capture_output=True, check=False)
            self.assertEqual(0, repeated.returncode, repeated.stderr.decode())
            self.assertEqual(saved_dispatch, dispatch.read_bytes())
            marker = base / "chain-marker"
            env = dict(os.environ, CHAIN_MARKER=str(marker))
            result = subprocess.run([str(hooks / "pre-commit")], cwd=root, env=env, capture_output=True, check=False)
            self.assertEqual(0, result.returncode, result.stderr.decode())
            self.assertEqual("previous\nprivacy\n", marker.read_text())
            fictional.write_text(fictional.read_text() + "# changed staged blob\n")
            subprocess.run(["git", "-C", str(root), "add", "fictional.py"], check=True, capture_output=True)
            result = subprocess.run([str(hooks / "pre-commit")], cwd=root, env=env, capture_output=True, check=False)
            self.assertNotEqual(0, result.returncode)
            self.assertEqual("previous\nprivacy\n", marker.read_text())
            other = base / "other"
            subprocess.run(["git", "init", "-q", str(other)], check=True, capture_output=True)
            (other / "fictional.py").write_bytes(fictional.read_bytes())
            subprocess.run(["git", "-C", str(other), "add", "fictional.py"], check=True, capture_output=True)
            result = subprocess.run([str(env_dir / "bin/python"), "-I", str(dispatch), "pre-commit"],
                                    cwd=other, env=env, capture_output=True, check=False)
            self.assertNotEqual(0, result.returncode)
            self.assertEqual("previous\nprivacy\n", marker.read_text())

    def test_actual_managed_entrypoint_and_changed_owner_refusal(self):
        """Install into a synthetic Git common dir, not the user's active hooks."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            subprocess.run(
                ["git", "init", "-q", str(root)], check=True, capture_output=True
            )
            fixture = b"fictional reviewed source\n"
            (root / "fixture.txt").write_bytes(fixture)
            subprocess.run(["git", "-C", str(root), "add", "fixture.txt"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(root), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture"], check=True, capture_output=True)
            fixture_commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
            source = root / ".careops-security"
            source.mkdir()
            for name in [
                "install_managed.py",
                "pre_push.py",
                "presidio_scan.py",
                "presidio-policy.json",
                "destination-policy.json",
                "presidio-reviewed-findings.json",
                "presidio-reviewed-costing.json",
                "presidio-reviewed-decisions.json",
                "presidio-reviewed-rims.json",
                "presidio-reviewed-observatory.json",
                "presidio-reviewed-registry.json",
                "presidio-rejected-source.json",
                "redact_legacy.py",
                "gitleaks_staged.py",
                "gitleaks-reviewed-staged.json",
            ]:
                shutil.copyfile(HERE / name, source / name)
            initial_reviews = b"# Existing exact review\n" + ("a" * 40 + ":older.py:generic-api-key:1\n").encode()
            desired_reviews = initial_reviews + (
                "# Synthetic review; reviewer: fixture-reviewer.\n"
                + "# Exact blob SHA-256 " + hashlib.sha256(fixture).hexdigest() + "; Fictional fixture.\n"
                + fixture_commit + ":fixture.txt:generic-api-key:1\n"
            ).encode()
            (source / "gitleaks-reviewed.ignore").write_bytes(desired_reviews)
            env = root / ".venv-careops-privacy-hooks"
            subprocess.run(
                [sys._base_executable, "-m", "venv", "--without-pip", str(env)],
                check=True,
                capture_output=True,
            )
            bundle = root / ".git/careops-privacy-hooks-v1"
            hooks = bundle / "hooks"
            hooks.mkdir(parents=True)
            (bundle / "gitleaks-reviewed.ignore").write_bytes(initial_reviews)
            dispatch = bundle / "dispatch.py"
            sentinel = "synthetic-diagnostic-must-not-escape"
            dispatch.write_text("print(" + repr(sentinel) + ")\n")
            (bundle / "registry.json").write_text(
                json.dumps({"checkouts": {str(root): {}}})
            )
            before = "#!/bin/sh\n# legacy dispatcher " + str(dispatch) + "\nexit 0\n"
            for event in ["pre-commit", "pre-push"]:
                (hooks / event).write_text(before)
                (hooks / event).chmod(0o700)
            subprocess.run(
                ["git", "-C", str(root), "config", "core.hooksPath", str(hooks)],
                check=True,
                capture_output=True,
            )
            command = [
                str(env / "bin/python"),
                "-I",
                str(source / "install_managed.py"),
            ]
            installed = subprocess.run(
                command, cwd=root, capture_output=True, check=False
            )
            self.assertEqual(0, installed.returncode)
            installed_receipt = json.loads((bundle / "presidio-hook-installation.json").read_text())
            self.assertEqual("PUBLIC", installed_receipt["requiredDestinationVisibility"])
            self.assertFalse(installed_receipt["privateDestinationRequired"])
            self.assertEqual((source / "gitleaks-reviewed.ignore").read_bytes(),
                             (bundle / "gitleaks-reviewed.ignore").read_bytes())
            self.assertEqual(before, (bundle / "pre-push.before-presidio").read_text())
            # A refused URL stops before gh/network/model use. Shell withholds even startup errors.
            outcome = subprocess.run(
                [str(hooks / "pre-push"), "origin", "https://example.invalid/repo"],
                cwd=root,
                env={**os.environ, "CI": "1"},
                input=b"",
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(0, outcome.returncode)
            self.assertNotIn(str(root).encode(), outcome.stdout + outcome.stderr)
            self.assertNotIn(sentinel.encode(), outcome.stdout + outcome.stderr)
            committed = subprocess.run(
                [str(hooks / "pre-commit")], cwd=root, capture_output=True, check=False
            )
            self.assertEqual(0, committed.returncode)
            self.assertNotIn(sentinel.encode(), committed.stdout + committed.stderr)
            expected_reviews = (bundle / "gitleaks-reviewed.ignore").read_bytes()
            expected_push = (hooks / "pre-push").read_bytes()
            expected_commit = (hooks / "pre-commit").read_bytes()
            receipt = bundle / "presidio-hook-installation.json"
            expected_receipt = receipt.read_bytes()
            addition = (
                "# Second fictional review; reviewer: fixture-reviewer.\n"
                + "# Exact blob SHA-256 " + hashlib.sha256(fixture).hexdigest() + "; Fictional fixture.\n"
                + fixture_commit + ":fixture.txt:another-rule:1\n"
            ).encode()
            (source / "gitleaks-reviewed.ignore").write_bytes(expected_reviews + addition)
            fault = """
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location('installer', sys.argv[1])
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
original = os.replace
def fail_receipt(source, destination):
    if str(destination).endswith('presidio-hook-installation.json'):
        raise OSError('synthetic receipt failure')
    return original(source, destination)
os.replace = fail_receipt
try:
    installer.main()
except OSError:
    sys.exit(0)
sys.exit(1)
"""
            failed_receipt = subprocess.run(
                [str(env / "bin/python"), "-I", "-c", fault, str(source / "install_managed.py")],
                cwd=root, capture_output=True, check=False,
            )
            self.assertEqual(0, failed_receipt.returncode)
            self.assertEqual(expected_reviews, (bundle / "gitleaks-reviewed.ignore").read_bytes())
            self.assertEqual(expected_push, (hooks / "pre-push").read_bytes())
            self.assertEqual(expected_commit, (hooks / "pre-commit").read_bytes())
            self.assertEqual(expected_receipt, receipt.read_bytes())
            (source / "gitleaks-reviewed.ignore").write_bytes(initial_reviews)
            nonadditive = subprocess.run(command, cwd=root, capture_output=True, check=False)
            self.assertNotEqual(0, nonadditive.returncode)
            self.assertEqual(expected_reviews, (bundle / "gitleaks-reviewed.ignore").read_bytes())
            self.assertEqual(expected_push, (hooks / "pre-push").read_bytes())
            (source / "gitleaks-reviewed.ignore").write_bytes(expected_reviews)
            (hooks / "pre-push").write_text("other-owner-hook\n")
            refused = subprocess.run(
                command, cwd=root, capture_output=True, check=False
            )
            self.assertNotEqual(0, refused.returncode)
            self.assertEqual("other-owner-hook\n", (hooks / "pre-push").read_text())

    def test_gitleaks_review_sync_is_additive_exact_and_rejects_wildcards(self):
        installer = module("install_managed")
        entry = ("a" * 40 + ":fixture.py:generic-api-key:1\n").encode()
        previous = b"# Exact review\n" + entry
        blob = b"fictional reviewed blob"
        header = ("# reviewer: fixture\n# Exact blob SHA-256 " + hashlib.sha256(blob).hexdigest() + "; Fictional fixture.\n").encode()
        valid = ("b" * 40 + ":other.py:generic-api-key:2\n").encode()
        reader = lambda _commit, _path: blob
        installer.validated_gitleaks_reviews(previous, previous + header + valid, reader)
        for invalid in (b"# replaced\n", previous + entry,
                        previous + header + ("b" * 40 + ":*.py:generic-api-key:2\n").encode(),
                        previous + header + ("b" * 40 + ":../file.py:generic-api-key:2\n").encode(),
                        previous + header + valid.replace(b"other.py", b"changed.py")):
            with self.subTest(length=len(invalid)), self.assertRaises(ValueError):
                invalid_reader = (lambda _commit, path: b"changed" if path == "changed.py" else blob)
                installer.validated_gitleaks_reviews(previous, invalid, invalid_reader)


class ReviewMetadataTests(unittest.TestCase):
    def item(self, text, filename="presidio-reviewed-findings.json"):
        raw = text.encode()
        oid = hashlib.sha1(
            b"blob " + str(len(raw)).encode() + b"\0" + raw, usedforsecurity=False
        ).hexdigest()
        return {
            "identity": hashlib.sha256(
                (".careops-security/" + filename + ":" + oid).encode()
            ).hexdigest(),
            "text": text,
        }

    def test_only_exact_typed_control_numbers_not_free_text_or_other_paths(self):
        row = {
            "identity": "a" * 64,
            "blob_sha256": "b" * 64,
            "start": 1689,
            "end": 1692,
            "entity_index": 0,
            "value_sha256": "c" * 64,
            "reason": "contact 131000",
            "reviewer": "synthetic source review",
        }
        manifest = {
            "schemaVersion": 1,
            "policy_sha256": hashlib.sha256(
                (HERE / "presidio-policy.json").read_bytes()
            ).hexdigest(),
            "findings": [row],
        }
        text = json.dumps(manifest, separators=(",", ":"))
        item = self.item(text)
        offset = text.index("1689")
        candidate = {
            "entity_index": POLICY["entities"].index("PHONE_NUMBER"),
            "start": offset,
            "end": offset + 4,
        }
        self.assertTrue(gate.review_control_number(item, candidate, POLICY))
        hash_offset = text.index('"' + 'b' * 64 + '"') + 1
        hash_finding = {**candidate, "entity_index": POLICY["entities"].index("PERSON"), "start": hash_offset, "end": hash_offset + 64}
        self.assertTrue(gate.review_control_number(item, hash_finding, POLICY))
        label_offset = text.index('blob_sha256')
        self.assertTrue(gate.review_control_number(item, {
            "entity_index": POLICY["entities"].index("PERSON"),
            "start": label_offset + 2, "end": label_offset + len("blob_sha256"),
        }, POLICY))
        self.assertFalse(gate.review_control_number(
            item, {**hash_finding, "end": hash_offset + 16}, POLICY
        ))
        self.assertTrue(gate.review_control_number(
            item, {**hash_finding, "end": hash_offset + 52}, POLICY
        ))
        self.assertFalse(gate.review_control_number(
            {**item, "identity": "d" * 64}, hash_finding, POLICY
        ))
        self.assertFalse(
            gate.review_control_number(
                {**item, "identity": "d" * 64}, candidate, POLICY
            )
        )
        offset = text.index("131000")
        self.assertFalse(
            gate.review_control_number(
                item, {**candidate, "start": offset, "end": offset + 6}, POLICY
            )
        )

    def test_invalid_control_schema_cannot_clear_a_numeric_finding(self):
        text = '{"schemaVersion":1,"start":1689}'
        offset = text.index("1689")
        candidate = {
            "entity_index": POLICY["entities"].index("PHONE_NUMBER"),
            "start": offset,
            "end": offset + 4,
        }
        self.assertFalse(gate.review_control_number(self.item(text), candidate, POLICY))

    def test_cached_metadata_never_reuses_a_changed_control_or_free_text(self):
        gate._review_control_metadata.cache_clear()
        row = {'identity':'a'*64, 'blob_sha256':'b'*64, 'entity_index':0,
               'start':1689, 'end':1694, 'value_sha256':'c'*64,
               'reason':'fictional numeric layout', 'reviewer':'source review'}
        document = {'schemaVersion':1, 'policy_sha256':hashlib.sha256((HERE/'presidio-policy.json').read_bytes()).hexdigest(), 'findings':[row]}
        text = json.dumps(document)
        offset = text.index('1689')
        finding = {'entity_index':POLICY['entities'].index('PHONE_NUMBER'), 'start':offset, 'end':offset+4}
        item = self.item(text)
        self.assertTrue(gate.review_control_number(item, finding, POLICY))
        self.assertTrue(gate.review_control_number(item, finding, POLICY))
        self.assertEqual(gate._review_control_metadata.cache_info().hits, 1)
        changed = text.replace('"start": 1689', '"reason_extra": 1689')
        self.assertFalse(gate.review_control_number(self.item(changed), finding, POLICY))
        row['reason'] = 'fictional escaped metadata: "start": 1689'
        free_text = json.dumps(document)
        start = free_text.rindex('1689')
        self.assertFalse(gate.review_control_number(self.item(free_text), {**finding,'start':start,'end':start+4}, POLICY))

    def test_ner_joined_typed_digest_pairs_never_admit_free_text(self):
        row = {'identity':'a'*64,'blob_sha256':'b'*64,'entity_index':0,
               'start':0,'end':1,'value_sha256':'c'*64,
               'reason':'fictional personal text remains scanned','reviewer':'source review'}
        document = {'schemaVersion':1,'policy_sha256':hashlib.sha256((HERE/'presidio-policy.json').read_bytes()).hexdigest(),'findings':[row]}
        text = json.dumps(document,separators=(',',':'))
        start = text.index('identity')
        end = text.index('b'*64)+16
        finding = {'entity_index':POLICY['entities'].index('PERSON'),'start':start,'end':end}
        self.assertTrue(gate.review_control_number(self.item(text),finding,POLICY))
        through_offset = {**finding,'end':text.index('"value_sha256"')+6}
        self.assertTrue(gate.review_control_number(self.item(text),through_offset,POLICY))
        self.assertFalse(gate.review_control_number(self.item(text,'other.json'),finding,POLICY))
        self.assertFalse(gate.review_control_number(self.item(text),{**finding,'entity_index':POLICY['entities'].index('PHONE_NUMBER')},POLICY))
        through_reason = {**finding,'end':text.index('personal text')+len('personal text')}
        self.assertFalse(gate.review_control_number(self.item(text),through_reason,POLICY))
        row['reason'] = 'escaped "identity":"'+'d'*64+'"'
        escaped = json.dumps(document,separators=(',',':'))
        a = escaped.index('escaped')
        self.assertFalse(gate.review_control_number(self.item(escaped),{**finding,'start':a,'end':escaped.index('d'*64)+64},POLICY))



class NetworkRefusalTests(unittest.TestCase):
    def test_existing_udp_socket_and_dns_cannot_bypass_offline_guard(self):
        methods = (
            "connect", "connect_ex", "bind", "listen", "accept", "send", "sendall",
            "sendto", "sendmsg", "sendmsg_afalg", "recv", "recv_into", "recvfrom",
            "recvfrom_into", "recvmsg", "recvmsg_into",
        )
        functions = ("create_connection", "getaddrinfo", "gethostbyname",
                     "gethostbyname_ex", "gethostbyaddr", "getnameinfo")
        # Every original I/O path has a sentinel: a failed guard cannot send even
        # a synthetic packet. The socket predates the class-method replacement.
        with scan.socket.socket(scan.socket.AF_INET, scan.socket.SOCK_DGRAM) as existing:
            with contextlib.ExitStack() as stack:
                stack.enter_context(patch.dict(os.environ))
                for name in methods:
                    if hasattr(scan.socket.socket, name):
                        stack.enter_context(patch.object(scan.socket.socket, name,
                            side_effect=AssertionError("unexpected native socket call")))
                for name in functions:
                    stack.enter_context(patch.object(scan.socket, name,
                        side_effect=AssertionError("unexpected native resolver call")))
                scan.prohibit_network()
                for name in methods:
                    if hasattr(existing, name):
                        with self.subTest(method=name), self.assertRaises(scan.Refusal):
                            getattr(existing, name)()
                for name in functions:
                    with self.subTest(resolver=name), self.assertRaises(scan.Refusal):
                        getattr(scan.socket, name)()




class ExactReviewSplitTests(unittest.TestCase):
    def test_fixed_controls_are_required_and_policy_bound(self):
        document = {"schemaVersion": 1, "policy_sha256": hashlib.sha256((HERE / "presidio-policy.json").read_bytes()).hexdigest(), "findings": []}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copyfile(HERE / "presidio-policy.json", root / "presidio-policy.json")
            for name in gate.REVIEW_FILES:
                (root / name).write_text(json.dumps(document))
            with patch.object(gate, "HERE", root):
                self.assertEqual([], gate.load_reviews(POLICY)["findings"])
                size = len(json.dumps(document).encode())
                limits = {**POLICY, "maxBlobBytes": size, "maxTotalBytes": size * 4}
                self.assertEqual([], gate.load_reviews(limits)["findings"])
                with self.assertRaises(gate.Refusal):
                    gate.load_reviews({**limits, "maxTotalBytes": size * 4 - 1})
                extra = root / gate.OBSERVATORY_REVIEWS
                extra.write_text(json.dumps(document) + "\n")
                with self.assertRaises(gate.Refusal):
                    gate.load_reviews(limits)
                extra.write_text(json.dumps(document))
                registry = root / gate.REGISTRY_REVIEWS
                registry.write_text(json.dumps(document) + "\n")
                with self.assertRaises(gate.Refusal):
                    gate.load_reviews(limits)
                registry.write_text(json.dumps(document))
                for name in gate.REVIEW_FILES:
                    missing = root / name
                    missing.unlink()
                    with self.subTest(missing=name), self.assertRaises(FileNotFoundError): gate.load_reviews(POLICY)
                    missing.write_text(json.dumps(document))
                second = root / gate.REVIEW_FILES[1]
                for bad in [{**document, "policy_sha256": "0" * 64}, {**document, "findings": [{}]}]:
                    second.write_text(json.dumps(bad))
                    with self.assertRaises(gate.Refusal): gate.load_reviews(POLICY)
                second.write_text('{"schemaVersion":1,"schemaVersion":1}')
                with self.assertRaises(gate.Refusal): gate.load_reviews(POLICY)

    def test_only_fixed_second_path_gets_typed_metadata_handling(self):
        document = {"schemaVersion": 1, "policy_sha256": hashlib.sha256((HERE / "presidio-policy.json").read_bytes()).hexdigest(), "findings": [{"identity": "a" * 64, "blob_sha256": "b" * 64, "entity_index": 0, "start": 1689, "end": 1692, "value_sha256": "c" * 64, "reason": "contact 131000", "reviewer": "fictional review"}]}
        text = json.dumps(document)
        fixture = ReviewMetadataTests()
        for name in gate.REVIEW_FILES[1:]:
            with self.subTest(control=name):
                item = fixture.item(text, name)
                offset = text.index("1689")
                finding = {"entity_index": POLICY["entities"].index("PHONE_NUMBER"), "start": offset, "end": offset + 4}
                self.assertTrue(gate.review_control_number(item, finding, POLICY))
                self.assertFalse(gate.review_control_number(fixture.item(text, "arbitrary.json"), finding, POLICY))
                offset = text.index("131000")
                self.assertFalse(gate.review_control_number(item, {**finding, "start": offset, "end": offset + 6}, POLICY))


class ExactReviewIndexTests(unittest.TestCase):
    def test_every_binding_and_review_authority_remains_required(self):
        class Result:
            entity_type, start, end = "PERSON", 0, 4
        class Analyzer:
            def analyze(self, **kwargs): return [Result()]
        item = {"identity": "a" * 64, "blob_sha256": "b" * 64, "text": "code-only"}
        initial = scan.analyze([item], POLICY, Analyzer())
        approval = {**initial["findings"][0]["details"][0], "reason": "fictional code token", "reviewer": "source review"}
        decoys = [{**approval, "identity": str(n).zfill(64)} for n in range(10000)]
        accepted = scan.analyze([item], POLICY, Analyzer(), {"findings": [*decoys, approval]})
        self.assertEqual(1, accepted["reviewed"])
        self.assertFalse(accepted["findings"])
        for field in approval:
            bad = {**approval, field: "" if field in {"reason", "reviewer"} else (-1 if isinstance(approval[field], int) else "c" * 64)}
            with self.subTest(field=field):
                refused = scan.analyze([item], POLICY, Analyzer(), {"findings": [*decoys, bad]})
                self.assertEqual(0, refused["reviewed"])
                self.assertTrue(refused["findings"])


class RejectedSourceTests(unittest.TestCase):
    def test_known_private_preimage_refused_before_scanner_or_model(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(HERE / 'presidio-policy.json', root / 'presidio-policy.json')
            document = {'schemaVersion': 1, 'policy_sha256': hashlib.sha256((root/'presidio-policy.json').read_bytes()).hexdigest(),
                        'rejected': [{'identity': 'a'*64, 'blob_sha256': 'b'*64, 'reason': 'confirmed private source'}]}
            control = root / gate.REJECT_FILE
            control.write_text(json.dumps(document))
            item = {'identity': 'a'*64, 'blob_sha256': 'b'*64, 'text': 'ordinary source with a private binding'}
            with patch.object(gate, 'HERE', root), patch.object(gate, 'load_reviews', side_effect=AssertionError('No positive review lookup permitted')), patch.object(gate, 'run', side_effect=AssertionError('No scanner process permitted')) as command:
                with self.assertRaisesRegex(gate.Refusal, 'known_private_source_blob'):
                    gate.scanner(root, [item], POLICY, command=command)
                command.assert_not_called()
                control.write_text(control.read_text().replace('"schemaVersion": 1', '"schemaVersion": 1, "schemaVersion": 1'))
                with self.assertRaisesRegex(gate.Refusal, 'duplicate_rejection_member'):
                    gate.load_rejections(POLICY)
                control.write_text(json.dumps({**document, 'rejected': []}))
                with self.assertRaisesRegex(gate.Refusal, 'invalid_rejection_control'):
                    gate.load_rejections(POLICY)
                control.unlink()
                control.mkdir()
                with self.assertRaisesRegex(gate.Refusal, 'nonregular_rejection_control'):
                    gate.load_rejections(POLICY)
                control.rmdir()
                control.write_bytes(b' ' * (POLICY['maxBlobBytes'] + 1))
                with self.assertRaisesRegex(gate.Refusal, 'rejection_control_scope_limit'):
                    gate.load_rejections(POLICY)
                control.unlink()
                with self.assertRaises(FileNotFoundError):
                    gate.load_rejections(POLICY)


class InstallerDestinationSnapshotTests(unittest.TestCase):
    def test_exact_snapshot_validation(self):
        installer = module("install_managed")
        detector = {"repository": "example/fixture", "host": "github.com"}
        destination = {**detector, "schemaVersion": 1, "requiredVisibility": "PUBLIC"}
        payload = {
            "presidio-policy.json": json.dumps(detector).encode(),
            "destination-policy.json": json.dumps(destination).encode(),
        }
        self.assertEqual("PUBLIC", installer.destination_visibility(payload))
        private = json.dumps({**destination, "requiredVisibility": "PRIVATE"}).encode()
        self.assertEqual("PRIVATE", installer.destination_visibility({**payload, "destination-policy.json": private}))
        for raw in (
            b"{}", b"[]", b"null", b"{",
            json.dumps({**destination, "schemaVersion": True}).encode(),
            json.dumps({**destination, "requiredVisibility": "UNKNOWN"}).encode(),
            json.dumps({**destination, "repository": "other/fixture"}).encode(),
            json.dumps({**destination, "host": "example.invalid"}).encode(),
            json.dumps({**destination, "unexpected": True}).encode(),
            json.dumps(destination).encode()[:-1] + b', "requiredVisibility": "PUBLIC"}',
        ):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                installer.destination_visibility({**payload, "destination-policy.json": raw})


if __name__ == "__main__":
    unittest.main()
