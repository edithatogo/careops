"""Archival and extended lane metadata must not manufacture readiness."""
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from check_setup import active_track_directories, dependency_metadata, quick_win_tags, recorded_eligibility, startup_word_count, STARTUP_CONTEXT, sensitive_text_paths
import json

class SetupLifecycle(unittest.TestCase):
    def test_active_tracks_exclude_archived_compatibility_symlinks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); tracks = root / "tracks"; archive = root / "archive"
            tracks.mkdir(); archive.mkdir(); (tracks / "active").mkdir(); (archive / "done").mkdir()
            (tracks / "done").symlink_to(archive / "done", target_is_directory=True)
            self.assertEqual([p.name for p in active_track_directories(tracks)], ["active"])

    def test_quick_wins_remain_counted_after_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);active={'one':{'track_id':'one','quick_win':'QW1'}}
            for n in range(2,5):
                p=root/'archive'/str(n);p.mkdir(parents=True)
                (p/'metadata.json').write_text(json.dumps(dict(track_id=str(n),quick_win='QW'+str(n))))
            all_tracks=dependency_metadata(root,active)
            self.assertEqual(sorted(quick_win_tags(all_tracks)),['QW1','QW2','QW3','QW4'])

    def test_rich_in_progress_disposition_does_not_pass_without_open_acceptance(self):
        lane=dict(status='in_progress',implementation_started=True,full_track_acceptance_achieved=False,
                  execution_eligibility='held_exact_source_binding',next_action='Requalify exact binding')
        self.assertTrue(recorded_eligibility(lane))
        for changes in [dict(full_track_acceptance_achieved=True),dict(implementation_started=False),
                        dict(next_action=''),dict(status='completed')]:
            with self.subTest(changes=changes):
                self.assertFalse(recorded_eligibility(dict(lane,**changes)))
        self.assertEqual(lane['execution_eligibility'],'held_exact_source_binding')

    def test_startup_budget_excludes_on_demand_history(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in STARTUP_CONTEXT:
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('two words')
            (root/'conductor/handoff.md').write_text('history '*5000)
            self.assertEqual(startup_word_count(root),8)

    def test_sensitive_diagnostics_return_paths_without_matched_values(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            secret = 'ghp_' + 'x' * 30
            (root / 'unsafe.md').write_text('example ' + secret)
            (root / 'safe.md').write_text('No sensitive binding')
            (root / 'native.md').write_text('https://example-owned' + '.sharepoint.com')
            (root / 'example.md').write_text('https://example.sharepoint.com/sites/test')
            result = sensitive_text_paths(root, ['unsafe.md', 'safe.md', 'absent.md', 'native.md', 'example.md'])
            self.assertEqual(result, ['unsafe.md', 'native.md'])
            self.assertNotIn(secret, repr(result))
