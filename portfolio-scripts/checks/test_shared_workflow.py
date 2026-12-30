"""Exercise the actual reusable job identity guard before any code checkout."""
import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


class PackageDestination(unittest.TestCase):
    def test_public_builds_and_private_candidate_jobs_are_separate(self):
        read_only = (
            "(github.event_name != 'push' && github.event_name != 'workflow_dispatch') || "
            "github.ref != 'refs/heads/main' || github.repository != 'edithatogo/careops' || "
            "github.event.repository.private != true"
        )
        private_target = (
            "github.ref == 'refs/heads/main' && github.repository == 'edithatogo/careops' && "
            "github.event.repository.private == true"
        )
        retain = "(github.event_name == 'push' || github.event_name == 'workflow_dispatch') && " + private_target
        attest = "github.event_name == 'workflow_dispatch' && inputs.native-attestation == true && " + private_target
        standard_private = ('deliver-main', 'verify-main-candidate', 'attest-package')
        routes = {
            'process-package': (('build',), standard_private),
            'approve': (('power-platform-package',), standard_private),
            'ppg-package': (('build',), standard_private),
            'fcd-package': (
                ('package', 'costing-package', 'decisions-package'),
                ('retain-private-candidate', 'costing-retain-private-candidate', 'decisions-retain-private-candidate'),
            ),
        }
        for workflow, (build_jobs, private_jobs) in routes.items():
            with self.subTest(workflow=workflow):
                document = yaml.safe_load((ROOT / f'.github/workflows/{workflow}.yml').read_text())
                self.assertEqual(document['permissions'], {'contents': 'read'})
                jobs = document['jobs']
                expected_build = read_only
                expected_retain = retain
                expected_attest = attest
                if workflow == 'ppg-package':
                    expected_build = (
                        "github.repository == 'edithatogo/careops' && "
                        "((github.event_name == 'pull_request' && "
                        "github.event.pull_request.head.repo.full_name == github.repository && "
                        "github.event.pull_request.base.repo.full_name == github.repository && "
                        "github.event.pull_request.base.ref == 'main') || "
                        "((github.event_name == 'push' || github.event_name == 'workflow_dispatch') && "
                        "github.ref == 'refs/heads/main' && github.ref_protected && "
                        "github.event.repository.private == false))"
                    )
                    expected_retain = retain.replace("'refs/heads/main' && ", "'refs/heads/main' && github.ref_protected && ")
                    expected_attest = attest.replace("'refs/heads/main' && ", "'refs/heads/main' && github.ref_protected && ")
                self.assertEqual(
                    {name for name, job in jobs.items() if job.get('permissions', {}).get('contents') == 'write'},
                    set(private_jobs),
                )
                for name in build_jobs:
                    job = jobs[name]
                    self.assertEqual(' '.join(job['if'].split()), expected_build)
                    self.assertEqual(job.get('permissions', document['permissions']), {'contents': 'read'})
                    for step in job['steps']:
                        self.assertNotIn('gh release ', step.get('run', ''))
                        self.assertNotIn('actions/upload-artifact@', step.get('uses', ''))
                for name in private_jobs:
                    job = jobs[name]
                    self.assertEqual(job['if'], expected_attest if name == 'attest-package' else expected_retain)
                    if name == 'attest-package':
                        self.assertIn('deliver-main', job['needs'])
                if workflow == 'fcd-package':
                    for build, private in zip(build_jobs, private_jobs, strict=True):
                        self.assertEqual(jobs[private]['steps'][:-1], jobs[build]['steps'])


class PolicyIdentity(unittest.TestCase):
    def test_conflict_observers_split_owner_and_harness_events(self):
        workflows = ROOT / ".github/workflows"
        harness = yaml.safe_load((workflows / "harness.yml").read_text())
        harness_events = harness.get("on", harness.get(True))
        self.assertEqual(harness["name"], "Harness gate")
        self.assertIn("pull_request", harness_events)
        self.assertFalse(harness_events["pull_request"])

        # Keep the owner-only path independent of bot activity. No PR-target
        # subscription may reach the provider's actor check on either path.
        self.check_observer(
            "merge-conflict-reconcile.yml",
            {
                "push": {"branches": ["main"]},
                "schedule": [{"cron": "23 3 * * *"}],
                "workflow_dispatch": None,
            },
            "github.actor == github.repository_owner && "
            "github.triggering_actor == github.repository_owner",
        )
        self.check_observer(
            "merge-conflict-harness.yml",
            {"workflow_run": {"workflows": [harness["name"]], "types": ["completed"]}},
            "github.event_name == 'workflow_run' && "
            "github.event.workflow_run.name == 'Harness gate' && "
            "github.event.workflow_run.path == '.github/workflows/harness.yml' && "
            "github.event.workflow_run.head_repository.id == github.event.repository.id && "
            "((github.event.workflow_run.event == 'push' && github.event.workflow_run.head_branch == 'main') || "
            "github.event.workflow_run.event == 'pull_request') && "
            "github.actor_id == github.event.workflow_run.actor.id && "
            "(github.event.workflow_run.actor.id == github.event.repository.owner.id || "
            "(github.event.workflow_run.actor.type == 'Bot' && github.event.workflow_run.actor.id == 29139614)) && "
            "(github.triggering_actor == github.actor || github.triggering_actor == github.repository_owner)",
        )

    def check_observer(self, filename, events, guard):
        observer = yaml.safe_load((ROOT / ".github/workflows" / filename).read_text())
        self.assertEqual(set(observer) - {"on", True}, {"name", "permissions", "concurrency", "jobs"})
        self.assertEqual(observer.get("on", observer.get(True)), events)
        self.assertEqual(observer["permissions"], {"contents": "read", "pull-requests": "read"})
        self.assertEqual(
            observer["concurrency"],
            {"group": "merge-conflict-reconciliation", "cancel-in-progress": False},
        )
        self.assertEqual(set(observer["jobs"]), {"reconcile"})
        job = observer["jobs"]["reconcile"]
        # Pin the full expression so an extra OR cannot bypass an ownership check.
        self.assertEqual(" ".join(job["if"].split()), guard)
        self.assertEqual(set(job), {"if", "uses", "with"})
        self.assertEqual(set(job["with"]), {"standards_revision"})
        pin = job["with"]["standards_revision"]
        self.assertEqual(pin, "06cbb4d763719f0ef00ea22b519c9f496482b8de")
        self.assertEqual(
            job["uses"],
            f"edithatogo/repository-standards/.github/workflows/reusable-merge-conflict-reconcile.yml@{pin}",
        )
        self.assertNotIn("secrets", job)

    def test_ppg_runtime_jobs_require_a_runner_for_this_attempt(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/ppg-package.yml').read_text())
        jobs = workflow['jobs']
        signed = jobs['attest-package']
        self.assertEqual(signed['runs-on'], 'ubuntu-latest')
        self.assertIn("github.event.repository.private == true", signed['if'])
        self.assertIn('inputs.native-attestation == true', signed['if'])
        self.assertEqual(sum('--deny-self-hosted-runners' in step.get('run', '') for step in signed['steps']), 1)
        label = 'careops-ppg-linux-${{ github.run_id }}-${{ github.run_attempt }}'
        hosted_push = (
            "github.event_name == 'push' && github.repository == 'edithatogo/careops' && "
            "github.ref == 'refs/heads/main' && github.ref_protected && github.event.repository.private == false"
        )
        self.assertEqual(
            ' '.join(workflow['concurrency']['group'].split()),
            "${{ " + hosted_push + " && 'ppg-package-hosted-main' || "
            "format('ppg-package-{0}-{1}', github.event_name, github.ref) }}",
        )
        self.assertEqual(workflow['concurrency']['cancel-in-progress'], "${{ github.event_name == 'pull_request' }}")
        source_label = (
            "${{ (github.event_name == 'pull_request' || (" + hosted_push + ")) && 'ubuntu-latest' || "
            "format('careops-ppg-linux-{0}-{1}', github.run_id, github.run_attempt) }}"
        )
        source_jobs = {'build', 'atlas-python315', 'portable-content', 'tests'}
        release_jobs = {'deliver-main', 'verify-main-candidate'}
        self.assertEqual(set(jobs), source_jobs | release_jobs | {'attest-package'})
        source = jobs['build']['steps'][0]
        local = jobs['deliver-main']['steps'][0]
        renderer = jobs['build']['steps'][1]
        self.assertEqual(renderer['if'], "runner.environment == 'github-hosted'")
        self.assertIn('--simulate --no-install-recommends install poppler-utils', renderer['run'])
        self.assertIn('download "${packages[@]}"', renderer['run'])
        self.assertNotIn('--download-only', renderer['run'])
        self.assertNotIn('--allow-unauthenticated', renderer['run'])
        self.assertEqual(renderer, jobs['tests']['steps'][1])
        for name in source_jobs | release_jobs:
            with self.subTest(job=name):
                job = jobs[name]
                self.assertTrue(all('sudo ' not in step.get('run', '') for step in job['steps']))
                if name in release_jobs:
                    self.assertEqual(job['runs-on'], label)
                    self.assertEqual(job['steps'][0], local)
                    continue
                self.assertEqual(' '.join(job['runs-on'].split()), source_label)
                self.assertEqual(job['steps'][0], source)
                self.assertEqual(job.get('permissions', workflow['permissions']), {'contents': 'read'})
                if name in ('build', 'tests'):
                    self.assertEqual(job['steps'][1], renderer)
                for step in job['steps']:
                    if step.get('uses', '').startswith('actions/checkout@'):
                        self.assertIs(step['with']['persist-credentials'], False)
                    self.assertNotIn('actions/upload-artifact', step.get('uses', ''))
                    self.assertNotIn('gh release ', step.get('run', ''))
        admitted = {
            'GITHUB_EVENT_NAME': 'workflow_dispatch', 'GITHUB_REF': 'refs/heads/main', 'GITHUB_REF_PROTECTED': 'true',
            'RUNNER_ENVIRONMENT': 'self-hosted', 'RUNNER_OS': 'Linux', 'RUNNER_ARCH': 'X64',
            'GITHUB_RUN_ID': '8', 'GITHUB_RUN_ATTEMPT': '2', 'CAREOPS_PPG_ADMITTED_RUN': '8:2',
        }

        def verify(step, environment, expected):
            result = subprocess.run(
                ['bash', '-s'], input=step['run'], text=True,
                env={'PATH': os.environ['PATH']} | environment, timeout=5, check=False,
            )
            self.assertEqual(result.returncode, expected)

        for step in (local, source):
            for changes, expected in [({}, 0),
                                      ({'RUNNER_ENVIRONMENT': 'github-hosted'}, 1),
                                      ({'RUNNER_ARCH': 'ARM64'}, 0), ({'RUNNER_ARCH': 'ARM'}, 1),
                                      ({'RUNNER_OS': 'Windows'}, 1),
                                      ({'CAREOPS_PPG_ADMITTED_RUN': '9:2'}, 1),
                                      ({'CAREOPS_PPG_ADMITTED_RUN': '8:1'}, 1),
                                      ({'CAREOPS_PPG_ADMITTED_RUN': ''}, 1)]:
                with self.subTest(step=step['name'], changes=changes):
                    verify(step, admitted | changes, expected)
        for changes in ({'GITHUB_REF_PROTECTED': 'false'}, {'GITHUB_REF': 'refs/heads/topic'},
                        {'GITHUB_EVENT_NAME': 'pull_request_target'}, {'GITHUB_EVENT_NAME': 'pull_request'}):
            verify(source, admitted | changes, 1)

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'event.json'
            hosted = {
                'GITHUB_EVENT_NAME': 'pull_request', 'GITHUB_EVENT_PATH': str(path),
                'RUNNER_ENVIRONMENT': 'github-hosted', 'RUNNER_OS': 'Linux', 'RUNNER_ARCH': 'X64',
            }
            repo = 'edithatogo/careops'
            protected = {'GITHUB_EVENT_NAME': 'push', 'GITHUB_REF': 'refs/heads/main',
                         'GITHUB_REF_PROTECTED': 'true', 'GITHUB_EVENT_PATH': str(path)}
            public = {'repository': {'full_name': repo, 'private': False}, 'ref': 'refs/heads/main'}
            path.write_text(json.dumps(public))
            verify(source, hosted | protected, 0)
            verify(source, admitted | protected, 1)
            for changes in ({'GITHUB_REF_PROTECTED': 'false'}, {'GITHUB_REF': 'refs/heads/topic'},
                            {'GITHUB_EVENT_NAME': 'workflow_dispatch'}, {'RUNNER_ENVIRONMENT': 'self-hosted'},
                            {'RUNNER_ARCH': 'ARM64'}, {'RUNNER_OS': 'Windows'}):
                with self.subTest(push=changes):
                    verify(source, hosted | protected | changes, 1)
            for wrong in ({'ref': 'refs/heads/topic'}, {'repository': {'full_name': repo}},
                          {'repository': {'full_name': 'fork/other', 'private': False}}):
                path.write_text(json.dumps(public | wrong))
                verify(source, hosted | protected, 1)
                verify(source, admitted | protected, 1)
            path.write_text(json.dumps(public | {'repository': {'full_name': repo, 'private': True}}))
            verify(source, hosted | protected, 1)
            verify(source, admitted | protected, 0)
            verify(source, admitted | protected | {'RUNNER_ARCH': 'ARM64'}, 0)
            verify(source, admitted | protected | {'CAREOPS_PPG_ADMITTED_RUN': '8:1'}, 1)
            verify(local, admitted | protected, 0)
            verify(local, hosted | protected, 1)
            for head, base, ref, expected in [
                (repo, repo, 'main', 0), ('fork/other', repo, 'main', 1),
                (repo, 'fork/other', 'main', 1), (repo, repo, 'topic', 1),
            ]:
                path.write_text(json.dumps({
                    'repository': {'full_name': repo},
                    'pull_request': {'head': {'repo': {'full_name': head}},
                                     'base': {'repo': {'full_name': base}, 'ref': ref}},
                }))
                with self.subTest(head=head, base=base, ref=ref):
                    verify(source, hosted, expected)
                if expected == 0:
                    for changes in ({'RUNNER_ARCH': 'ARM64'}, {'RUNNER_OS': 'Windows'},
                                    {'RUNNER_ENVIRONMENT': 'self-hosted'}):
                        verify(source, hosted | changes, 1)
                    verify(local, hosted, 1)
        reviewed_event = (
            "github.repository == 'edithatogo/careops' && "
            "((github.event_name == 'pull_request' && "
            "github.event.pull_request.head.repo.full_name == github.repository && "
            "github.event.pull_request.base.repo.full_name == github.repository && "
            "github.event.pull_request.base.ref == 'main') || "
            "((github.event_name == 'push' || github.event_name == 'workflow_dispatch') && "
            "github.ref == 'refs/heads/main' && github.ref_protected))"
        )
        for name in ('atlas-python315', 'portable-content', 'tests'):
            self.assertEqual(' '.join(jobs[name]['if'].split()), reviewed_event)

    def test_ppg_candidate_outputs_cross_the_trusted_job_boundary(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/ppg-package.yml').read_text())
        self.assertEqual(workflow['permissions'], {'contents':'read'})
        jobs = workflow['jobs']
        build = jobs['deliver-main']
        producer = next(i for i,s in enumerate(build['steps']) if s.get('id') == 'built_digests')
        publisher = next(i for i,s in enumerate(build['steps']) if s.get('id') == 'private_candidate')
        self.assertLess(producer, publisher)
        self.assertNotIn('if', build['steps'][producer])
        self.assertIn('ppg_candidate_evidence.py freeze', build['steps'][producer]['run'])
        self.assertEqual(build['outputs']['built_hashes'], '${{ steps.built_digests.outputs.built_hashes }}')
        self.assertEqual(build['outputs']['built_assets'], '${{ steps.private_candidate.outputs.built_assets }}')
        self.assertEqual(build['steps'][publisher]['env']['BUILT_HASHES'], '${{ steps.built_digests.outputs.built_hashes }}')
        script = build['steps'][publisher]['run']
        self.assertLess(script.index('ppg_candidate_evidence.py check'), script.index('gh release create'))
        self.assertLess(script.index('gh release create'), script.index('ppg_candidate_evidence.py capture'))
        for name in ('attest-package', 'verify-main-candidate'):
            steps = jobs[name]['steps']
            bindings = [(i,s) for i,s in enumerate(steps) if 'ppg_candidate_evidence.py verify' in s.get('run','')]
            self.assertEqual(len(bindings), 1)
            index, step = bindings[0]
            self.assertNotIn('if', step)
            self.assertEqual(step['env']['BUILT_HASHES'], '${{ needs.deliver-main.outputs.built_hashes }}')
            self.assertEqual(step['env']['BUILT_ASSETS'], '${{ needs.deliver-main.outputs.built_assets }}')
            if name == 'attest-package':
                self.assertLess(index, next(i for i,s in enumerate(steps) if s.get('id') == 'provenance'))
        self.assertEqual(jobs['build'].get('permissions', {'contents':'read'}), {'contents':'read'})

    def test_called_workflow_commit_must_match_the_tooling_commit(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/reusable-source-security.yml').read_text())
        script = next(step for step in workflow['jobs']['baseline']['steps'] if step.get('id') == 'policy')['run'].replace('python3', shlex.quote(sys.executable), 1)
        commit = 'c' * 40
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'job-output'
            env = os.environ.copy()
            env.update(POLICY_REVISION=commit, GITHUB_OUTPUT=str(output))
            for identity, success in [({'workflow_sha': commit, 'workflow_repository': 'edithatogo/careops'}, True), ({'workflow_sha': 'd' * 40, 'workflow_repository': 'edithatogo/careops'}, False), ({'workflow_sha': commit, 'workflow_repository': 'other/repository'}, False), ({}, False), ({'workflow_sha': 'main', 'workflow_repository': 'edithatogo/careops'}, False)]:
                env['WORKFLOW_IDENTITY'] = json.dumps(identity)
                with self.subTest(identity=identity):
                    run = subprocess.run(['bash', '-euc', script], env=env, capture_output=True, text=True)
                    self.assertEqual(run.returncode == 0, success, run.stderr)
            self.assertEqual(output.read_text(), 'revision=' + commit + '\n')


class CommittedLock(unittest.TestCase):
    def test_actual_workflow_gate_rejects_an_uncommitted_generated_lock(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/lock-refresh.yml').read_text())
        steps = workflow['jobs']['lock']['steps']
        gate = next(s for s in steps if s.get('name') == 'Require qualified generated files in the source commit')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(['git', 'init', '-q', tmp], check=True)
            lock = root / 'requirements-ci.lock'
            lock.write_text('qualified exact versions and hashes\n')
            subprocess.run(['git', '-C', tmp, 'add', 'requirements-ci.lock'], check=True)
            subprocess.run(['git', '-C', tmp, '-c', 'user.name=CI', '-c', 'user.email=ci@example.invalid', 'commit', '-qm', 'baseline'], check=True)
            clean = subprocess.run(['bash', '-euc', gate['run']], cwd=tmp, capture_output=True)
            self.assertEqual(clean.returncode, 0)
            lock.write_text('new generated exact versions and hashes\n')
            stale = subprocess.run(['bash', '-euc', gate['run']], cwd=tmp, capture_output=True)
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn(b'new generated', stale.stdout)
        # Failed regeneration must still retain its repair candidate.
        self.assertIn('!cancelled()', steps[-1]['if'])


class ProtectedPushRouting(unittest.TestCase):
    def test_source_checks_select_hosted_ubuntu_and_pin_the_shared_policy(self):
        directory = ROOT / '.github/workflows'

        def jobs(filename):
            return yaml.safe_load((directory / filename).read_text())['jobs']

        security = jobs('security.yml')
        shared = security['security']
        workflow, revision = shared['uses'].rsplit('@', 1)
        self.assertTrue(workflow.endswith('/.github/workflows/reusable-source-security.yml'))
        self.assertRegex(revision, r'^[a-f0-9]{40}$')
        self.assertEqual(shared['with']['policy-revision'], revision)

        checks = [
            jobs('public-source.yml')['source'],
            jobs('reusable-source-security.yml')['baseline'],
            *(security[key] for key in ('fuzz', 'gate', 'source-security', 'dependency-review')),
        ]
        for job in checks:
            with self.subTest(job=job['name']):
                route = ' '.join(job['runs-on'].split())
                self.assertIn(
                    "(github.event_name == 'push' && github.ref == 'refs/heads/main' && "
                    "github.ref_protected && 'ubuntu-latest')",
                    route,
                )


class SecurityGate(unittest.TestCase):
    def test_consolidated_required_gate_refuses_failed_skipped_or_cancelled_children(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/security.yml').read_text())
        gate = workflow['jobs']['gate']
        self.assertEqual(set(gate['needs']), {'security', 'fuzz', 'source-security'})
        script = next(step['run'] for step in gate['steps']
                      if step.get('name') == 'Require all security jobs to succeed')
        for results, success in [('success,success,success', True), ('success,failure,success', False), ('skipped,success,success', False), ('success,success,cancelled', False)]:
            with self.subTest(results=results):
                result = subprocess.run(['bash', '-euc', script], env={**os.environ, 'RESULTS': results}, capture_output=True)
                self.assertEqual(result.returncode == 0, success)


class SharedCallerLock(unittest.TestCase):
    def test_parent_jobs_isolate_helpers_after_each_selected_runtime(self):
        for path in (ROOT / '.github/workflows').glob('*.yml'):
            if path.name == 'reusable-source-security.yml':
                continue
            workflow = yaml.safe_load(path.read_text())
            for job in workflow.get('jobs', {}).values():
                steps = job.get('steps', [])
                for index, step in enumerate(steps):
                    if not step.get('uses', '').startswith('actions/setup-python@'):
                        continue
                    with self.subTest(workflow=path.name, runtime=step.get('id')):
                        environment = steps[index + 1]
                        self.assertEqual(environment.get('name'), 'Select verified repository-local Python')
                        self.assertEqual(environment['env']['SELECTED_PYTHON'], '${{ steps.' + step['id'] + '.outputs.python-path }}')
                        self.assertEqual(environment['env']['EXPECTED_PYTHON'], step['with']['python-version'])
                        self.assertEqual(environment.get('if'), step.get('if'))
                        self.assertTrue(any(s.get('uses', '').startswith('actions/checkout@') for s in steps[:index]))

    def test_shared_bootstrap_refuses_caller_contents_and_symlink_targets(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/reusable-source-security.yml').read_text())
        bootstrap = next(s for s in workflow['jobs']['baseline']['steps'] if s.get('name') == 'Select and verify repository-local helper environment')
        for symlink in (False, True):
            with self.subTest(symlink=symlink), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                target = root / '.venv-careops-ci'
                if symlink:
                    target.symlink_to(root / 'missing-destination', target_is_directory=True)
                else:
                    payload = target / 'lib/python3.15/site-packages/sitecustomize.py'
                    payload.parent.mkdir(parents=True)
                    payload.write_text("raise RuntimeError('Caller payload must not run')\n")
                result = subprocess.run(['bash', '-euc', bootstrap['run']], env={**os.environ, 'GITHUB_WORKSPACE': tmp, 'SELECTED_PYTHON': sys.executable, 'GITHUB_PATH': str(root / 'github-path')}, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b'Refusing a pre-existing helper environment', result.stderr)
                self.assertFalse((root / 'github-path').exists())
                self.assertTrue(target.is_symlink() if symlink else payload.exists())

    def test_helper_environment_survives_checkout_and_selects_the_actual_interpreter(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/reusable-source-security.yml').read_text())
        steps = workflow['jobs']['baseline']['steps']
        bootstrap = next(s for s in steps if s.get('name') == 'Select and verify repository-local helper environment')
        checkout = next(s for s in steps if s.get('uses', '').startswith('actions/checkout@'))
        helper = next(s for s in steps if s.get('name') == 'Reject stale exact caller CI tool declarations')
        self.assertLess(steps.index(checkout), steps.index(bootstrap))
        self.assertLess(steps.index(bootstrap), steps.index(helper))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path_file = root / 'github-path'
            (root / 'venv.py').write_text("raise RuntimeError('Caller module must not run')\n")
            (root / 'sitecustomize.py').write_text("raise RuntimeError('Caller site hook must not run')\n")
            result = subprocess.run(['bash', '-euc', bootstrap['run']], cwd=tmp, env={**os.environ, 'GITHUB_WORKSPACE': tmp, 'SELECTED_PYTHON': sys.executable, 'GITHUB_PATH': str(path_file)}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            selected = path_file.read_text().strip()
            probe = subprocess.run(['python', '-c', 'import json,sys; print(json.dumps([list(sys.version_info[:3]),sys.prefix,sys.base_prefix]))'], env={**os.environ, 'PATH': selected + os.pathsep + os.environ.get('PATH', '')}, capture_output=True, text=True, check=True)
            version, prefix, base = json.loads(probe.stdout)
            self.assertEqual(version, [3, 15, 1])
            self.assertEqual(Path(prefix).resolve(), (root / '.venv-careops-ci').resolve())
            self.assertNotEqual(prefix, base)

    def test_actual_shared_step_accepts_absence_but_rejects_a_stale_caller_lock(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/reusable-source-security.yml').read_text())
        step = next(s for s in workflow['jobs']['baseline']['steps'] if s.get('name') == 'Reject stale exact caller CI tool declarations')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            helper = root / '.careops-ci-tools/portfolio-scripts/ci_delivery.py'
            helper.parent.mkdir(parents=True)
            helper.write_bytes((ROOT / 'portfolio-scripts/ci_delivery.py').read_bytes())
            def run():
                return subprocess.run(['bash', '-euc', step['run']], cwd=tmp, capture_output=True, env={**os.environ, 'PATH': str(Path(sys.executable).parent) + os.pathsep + os.environ.get('PATH', '')})
            self.assertEqual(run().returncode, 0)
            (root / 'requirements-ci.txt').write_text('ruff==0.17.1\n')
            (root / 'requirements-ci.lock').write_text('ruff==0.17.1\n')
            self.assertEqual(run().returncode, 0)
            (root / 'requirements-ci.lock').write_text('ruff==0.17.0\n')
            self.assertNotEqual(run().returncode, 0)


if __name__ == '__main__':
    unittest.main()
