# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Prevent the required privacy context from omitting offline semantic checks."""
import copy
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def verify(document):
    if document.get('permissions') != {'contents': 'read'}:
        raise ValueError('Privacy job requires read-only repository scope')
    triggers = document.get('on', document.get(True, {}))
    if 'pull_request_target' in triggers or not {'push', 'pull_request'} <= set(triggers):
        raise ValueError('Ordinary source events required')
    job = document['jobs']['privacy']
    if job['name'] != 'Privacy and secrets' or job.get('continue-on-error') or job.get('if'):
        raise ValueError('Required context must execute and fail closed')
    runner = job.get('runs-on')
    selected_ppg = """github.repository == 'edithatogo/careops' &&
        github.event_name == 'pull_request' && github.event.repository.private == false &&
        github.event.pull_request.head.repo.full_name == github.repository &&
        github.event.pull_request.base.repo.full_name == github.repository &&
        github.event.pull_request.base.ref == 'main' &&
        github.event.pull_request.head.ref == 'codex/fix-ppg-atlas-qualification-lock'"""
    private = """github.repository == 'edithatogo/careops' &&
        github.event_name == 'pull_request' && github.event.repository.private == true &&
        github.event.pull_request.head.repo.full_name == github.repository &&
        github.event.pull_request.base.repo.full_name == github.repository &&
        vars.CAREOPS_PRIVACY_LOCAL_PR == format('{0}', github.event.number) &&
        format('careops-privacy-pr-{0}-{1}', github.event.number, github.event.pull_request.head.sha)"""
    local_label = "format('careops-ppg-privacy-{0}-{1}', github.run_id, github.run_attempt)"
    expected_runner = " ".join(("${{ (" + selected_ppg + " && " + local_label + ") || ("
                                + private + ") || 'ubuntu-latest' }}").split())
    if not isinstance(runner, str) or " ".join(runner.split()) != expected_runner:
        raise ValueError('Local privacy runner scope or run identity changed')
    steps = job['steps']
    admission = steps[0]
    expected_admission = " ".join(("${{ " + selected_ppg + " }}").split())
    if (admission.get('name') != 'Verify local privacy runner admission'
            or " ".join(admission.get('if', '').split()) != expected_admission
            or admission.get('shell') != 'bash' or admission.get('continue-on-error')
            or 'test "${CAREOPS_PPG_ADMITTED_RUN:-}" = "$GITHUB_RUN_ID:$GITHUB_RUN_ATTEMPT"'
                not in admission.get('run', '').splitlines()):
        raise ValueError('Selected public PPG runs require fail-closed runner admission')
    always_steps = {
        'Test redacted Gitleaks diagnostics',
        'Scan complete history with verified Gitleaks',
    }
    diagnostic = 'Diagnose fixed public policy candidate'
    for step in steps[1:]:
        condition = step.get('if')
        if step.get('continue-on-error'):
            raise ValueError('Required privacy stages must not be ignored')
        if step.get('name') in always_steps:
            if condition != 'always()':
                raise ValueError('Full history diagnostics must execute even after another refusal')
        elif step.get('name') == diagnostic:
            expected = "${{ failure() && github.event_name == 'pull_request' && github.event.number == 384 && github.event.pull_request.head.repo.full_name == github.repository }}"
            if condition != expected:
                raise ValueError('Diagnostic scope changed')
        elif condition:
            raise ValueError('Required privacy stages must not be skipped')
    checkouts = [s for s in steps if s.get('uses', '').startswith('actions/checkout@')]
    if len(checkouts) != 1 or checkouts[0]['with'].get('persist-credentials') is not False or checkouts[0]['with'].get('fetch-depth') != 0:
        raise ValueError('Complete source history without persisted credentials required')
    commands = '\n'.join(s.get('run', '') for s in steps)
    required = ['--require-hashes --only-binary=:all:', 'requirements-presidio.lock',
                'qualify_presidio.py', 'test_presidio.py', 'check.py --base',
                '--ignore-gitleaks-allow', 'git merge-base --is-ancestor',
                'pre_push.py --ci-base "$base" --ci-tip "$TIP_REVISION"']
    if any(value not in commands for value in required):
        raise ValueError('Missing privacy coverage or exact range gate')
    if any(s.get('uses', '').startswith('actions/upload-artifact@') for s in steps):
        raise ValueError('Raw privacy artifacts must not be uploaded')


class SemanticWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workflow = yaml.safe_load((ROOT / '.github/workflows/privacy.yml').read_text())

    def test_required_context_covers_rules_secrets_and_semantic_privacy(self):
        verify(self.workflow)

    def test_private_runner_is_rejected(self):
        value = copy.deepcopy(self.workflow)
        value['jobs']['privacy']['runs-on'] = 'self-hosted'
        with self.assertRaises(ValueError):
            verify(value)
        for clause in ('github.event.repository.private == true &&',
                       'github.event.repository.private == false &&',
                       "github.event.pull_request.head.ref == 'codex/fix-ppg-atlas-qualification-lock' &&",
                       'github.run_attempt',
                       'github.event.pull_request.head.repo.full_name == github.repository &&',
                       'github.event.pull_request.base.repo.full_name == github.repository &&',
                       'github.event.pull_request.head.sha'):
            value = copy.deepcopy(self.workflow)
            value['jobs']['privacy']['runs-on'] = value['jobs']['privacy']['runs-on'].replace(clause, '')
            with self.subTest(clause=clause), self.assertRaises(ValueError):
                verify(value)

    def test_gitleaks_diagnostics_remain_independent_of_semantic_refusal(self):
        for name in ('Test redacted Gitleaks diagnostics', 'Scan complete history with verified Gitleaks'):
            value = copy.deepcopy(self.workflow)
            step = next(s for s in value['jobs']['privacy']['steps'] if s.get('name') == name)
            step['if'] = 'success()'
            with self.assertRaises(ValueError):
                verify(value)

    def test_omitting_model_qualification_is_rejected(self):
        value = copy.deepcopy(self.workflow)
        value['jobs']['privacy']['steps'] = [s for s in value['jobs']['privacy']['steps'] if 'qualify_presidio.py' not in s.get('run', '')]
        with self.assertRaises(ValueError):
            verify(value)

    def test_soft_failure_or_credential_persistence_is_rejected(self):
        value = copy.deepcopy(self.workflow)
        value['jobs']['privacy']['continue-on-error'] = True
        with self.assertRaises(ValueError):
            verify(value)
        value = copy.deepcopy(self.workflow)
        next(s for s in value['jobs']['privacy']['steps'] if s.get('uses', '').startswith('actions/checkout@'))['with']['persist-credentials'] = True
        with self.assertRaises(ValueError):
            verify(value)

    def test_pr_scan_uses_source_tip_only_for_the_verified_merge_tree(self):
        step = next(
            step for step in self.workflow['jobs']['privacy']['steps']
            if 'pre_push.py --ci-base' in step.get('run', '')
        )
        self.assertEqual(step['env']['PR_HEAD_REVISION'], '${{ github.event.pull_request.head.sha }}')
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)

            def git(*args):
                return subprocess.run(
                    ['git', '-C', str(repo), *args], check=True, capture_output=True, text=True,
                ).stdout.strip()

            git('init', '--quiet', '--initial-branch=main')
            git('config', 'user.name', 'Fictional CI')
            git('config', 'user.email', 'ci@example.invalid')
            git('commit', '--allow-empty', '-m', 'root fixture')
            root_commit = git('rev-parse', 'HEAD')
            git('commit', '--allow-empty', '-m', 'base fixture')
            base = git('rev-parse', 'HEAD')
            git('switch', '-c', 'candidate')
            (repo / 'example.txt').write_text('fictional source\n')
            git('add', 'example.txt')
            git('commit', '-m', 'candidate fixture')
            candidate = git('rev-parse', 'HEAD')
            git('switch', 'main')
            git('merge', '--no-ff', 'candidate', '-m', 'matching merge fixture')

            recorder = repo / '.venv-careops-privacy/bin/python'
            recorder.parent.mkdir(parents=True)
            recorder.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            recorder.chmod(0o700)

            def scan(event='pull_request', head=candidate, base_revision=base):
                env = {**os.environ, 'GITHUB_EVENT_NAME': event, 'BASE_REVISION': base_revision, 'PR_HEAD_REVISION': head}
                return subprocess.run(
                    ['bash', '--noprofile', '--norc', '-eo', 'pipefail', '-c', step['run']],
                    env=env, cwd=repo, capture_output=True, text=True,
                )

            accepted = scan()
            self.assertEqual(accepted.returncode, 0, accepted.stderr)
            self.assertEqual(accepted.stdout.splitlines()[-4:], ['--ci-base', base, '--ci-tip', candidate])
            self.assertNotEqual(scan(head=base).returncode, 0)

            # A stacked PR can use an equivalent synthetic merge of its base
            # as the first parent, rather than the base commit itself.
            git('switch', '-c', 'stacked-preview', root_commit)
            git('merge', '--no-ff', base, '-m', f'Merge {base} into {root_commit}')
            synthetic_base = git('rev-parse', 'HEAD')
            git('merge', '--no-ff', 'candidate', '-m', f'Merge {candidate} into {synthetic_base}')
            synthetic_tip = git('rev-parse', 'HEAD')
            stacked = scan()
            self.assertEqual(stacked.returncode, 0, stacked.stderr)
            self.assertEqual(stacked.stdout.splitlines()[-4:], ['--ci-base', base, '--ci-tip', candidate])

            # A deeper stack may contain several GitHub-generated merges.
            git('switch', '-c', 'deeper-candidate', 'candidate')
            (repo / 'example.txt').write_text('fictional source, next layer\n')
            git('add', 'example.txt')
            git('commit', '-m', 'next candidate fixture')
            next_tip = git('rev-parse', 'HEAD')
            git('switch', 'stacked-preview')
            git('merge', '--no-ff', 'deeper-candidate', '-m', f'Merge {next_tip} into {synthetic_tip}')
            deeper = scan(head=next_tip, base_revision=candidate)
            self.assertEqual(deeper.returncode, 0, deeper.stderr)
            self.assertEqual(deeper.stdout.splitlines()[-4:], ['--ci-base', candidate, '--ci-tip', next_tip])

            # Reverting hidden intermediate content must not make an
            # arbitrary first-parent history look like a synthetic preview.
            git('switch', '-c', 'hidden-history', base)
            (repo / 'hidden.txt').write_text('fictional intermediate content\n')
            git('add', 'hidden.txt')
            git('commit', '-m', 'hidden intermediate fixture')
            git('rm', 'hidden.txt')
            git('commit', '-m', 'restore base tree fixture')
            git('merge', '--no-ff', 'candidate', '-m', 'misleading history fixture')
            self.assertEqual(git('rev-parse', 'HEAD^{tree}'), git('rev-parse', f'{candidate}^{{tree}}'))
            hidden = scan()
            self.assertNotEqual(hidden.returncode, 0)
            self.assertEqual(hidden.stdout, '')

            # Equal final trees must not hide a changed first-parent tree.
            git('switch', '-c', 'changed-parent', base)
            (repo / 'parent-only.txt').write_text('fictional parent change\n')
            git('add', 'parent-only.txt')
            git('commit', '-m', 'changed parent fixture')
            git('merge', '--no-ff', '--no-commit', 'candidate')
            git('rm', 'parent-only.txt')
            git('commit', '-m', 'misleading merge fixture')
            self.assertEqual(git('rev-parse', 'HEAD^{tree}'), git('rev-parse', f'{candidate}^{{tree}}'))
            changed_parent = scan()
            self.assertNotEqual(changed_parent.returncode, 0)
            self.assertEqual(changed_parent.stdout, '')

            # A same-tree first parent from an unrelated history is not a
            # verified preview of the declared base.
            git('switch', '--orphan', 'unrelated-parent')
            git('commit', '--allow-empty', '-m', 'unrelated parent fixture')
            git('merge', '--allow-unrelated-histories', '--no-ff', 'candidate', '-m', 'unrelated merge fixture')
            self.assertEqual(git('rev-parse', 'HEAD^{tree}'), git('rev-parse', f'{candidate}^{{tree}}'))
            unrelated = scan()
            self.assertNotEqual(unrelated.returncode, 0)
            self.assertEqual(unrelated.stdout, '')

            git('switch', '-c', 'different-tree', base)
            git('merge', '--no-ff', '--no-commit', 'candidate')
            (repo / 'example.txt').write_text('different fictional source\n')
            git('add', 'example.txt')
            git('commit', '-m', 'different merge fixture')
            rejected = scan()
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(rejected.stdout, '')

            git('switch', 'candidate')
            pushed = scan(event='push', head='')
            self.assertEqual(pushed.returncode, 0, pushed.stderr)
            self.assertEqual(pushed.stdout.splitlines()[-4:], ['--ci-base', base, '--ci-tip', candidate])


if __name__ == '__main__':
    unittest.main()
