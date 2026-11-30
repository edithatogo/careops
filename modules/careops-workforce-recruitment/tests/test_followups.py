"""Synthetic draft-only queue checks."""
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'automation'))
from offline_rules import plan_followups

TASK = '00000000-0000-4000-8000-000000000011'
APP = '00000000-0000-4000-8000-000000000012'
DAY = '2027-02-02'


class Followups(unittest.TestCase):
    def setUp(self):
        self.task = dict(jmow_key=TASK, ApplicationKey=APP, TaskState='Open',
                         DueDate='2027-02-01', TaskOwner='fixture-role')

    def plan(self, tasks=None, queue=None, **kwargs):
        return plan_followups([self.task] if tasks is None else tasks,
                              [] if queue is None else queue, DAY,
                              **{'mode':'Publish','complete':True, **kwargs})

    def test_off_and_observe_do_not_prepare_drafts(self):
        self.assertEqual(plan_followups([self.task], [], DAY)['status'], 'Off')
        observed = self.plan(mode='Observe')
        self.assertEqual(observed['counts']['create'], 1)
        self.assertEqual(observed['drafts'], [])

    def test_only_overdue_open_waiting_tasks_get_drafts(self):
        for status,due,expected in [('Open','2027-02-01',1),('Waiting','2027-02-01',1),
                ('Complete','2027-02-01',0),('Held','2027-02-01',0),('Not applicable','2027-02-01',0),
                ('Open',DAY,0),('Open',None,0)]:
            with self.subTest(status=status,due=due):
                self.assertEqual(self.plan(tasks=[{**self.task,'TaskState':status,'DueDate':due}])['counts']['create'],expected)

    def test_replay_does_not_duplicate_or_reopen(self):
        result = self.plan()
        draft = result['drafts'][0]
        self.assertEqual(draft['jmow_key'], 'R-'+TASK+'-20270202')
        self.assertEqual(draft['ReviewState'], 'Pending review')
        self.assertEqual(self.plan(queue=[{**draft,'ReviewState':'Dismissed'}])['drafts'],[])
        self.assertEqual(self.plan(queue=[draft])['counts']['unchanged'],1)

    def test_completed_or_changed_task_requires_manual_queue_review(self):
        draft = self.plan()['drafts'][0]
        completed = self.plan(tasks=[{**self.task,'TaskState':'Complete'}],queue=[draft])
        self.assertEqual(completed['counts']['review_required'],1)
        self.assertEqual(completed['drafts'],[])
        changed = self.plan(tasks=[{**self.task,'TaskOwner':'other-role'}],queue=[draft])
        self.assertEqual(changed['status'],'Hold')
        self.assertEqual(changed['drafts'],[])

    def test_missing_coverage_duplicate_and_invalid_keys_fail_closed(self):
        for result in [self.plan(complete=False),self.plan(tasks=[self.task,self.task]),
                       self.plan(tasks=[{**self.task,'jmow_key':'invalid'}]),
                       self.plan(tasks=[{**self.task,'TaskOwner':''}])]:
            self.assertEqual(result['status'],'Hold')
            self.assertEqual(result['drafts'],[])


if __name__=='__main__': unittest.main()
