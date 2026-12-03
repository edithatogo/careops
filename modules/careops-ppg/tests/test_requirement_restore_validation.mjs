import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {matchesRestoreSource, matchesRestoreTarget, verifyRestoreSnapshotBinding} from '../tools/accreditation/requirement-restore-validation.mjs';

test('snapshot binding rejects changed bytes and a different or duplicated cohort', () => {
  const snapshot = Buffer.from(JSON.stringify({snapshots:{source:{inventory:{rows:[{RequirementKey:'r'}]}}}}));
  const plan = {sourceSnapshotSha256:createHash('sha256').update(snapshot).digest('hex'),records:[{RequirementKey:'r'}]};
  assert.equal(verifyRestoreSnapshotBinding(plan,snapshot).get('r').RequirementKey,'r');
  assert.throws(()=>verifyRestoreSnapshotBinding(plan,Buffer.from(snapshot.toString()+' ')),/SNAPSHOT_CHANGED/);
  assert.throws(()=>verifyRestoreSnapshotBinding({...plan,records:[{RequirementKey:'other'}]},snapshot),/COHORT_INVALID/);
  assert.throws(()=>verifyRestoreSnapshotBinding({...plan,records:[{RequirementKey:'r'},{RequirementKey:'r'}]},snapshot),/COHORT_INVALID/);
});

test('source comparison rejects a changed original even when its page is unchanged', () => {
  const captured={RequirementKey:'r',Title:'Human edit',SourceCaptureLink:{Url:'https://example.test/source.pdf#page=10',Description:'source'}};
  const live=structuredClone(captured),expected={RequirementKey:'r',Title:'Human edit',SourceCaptureLink:{Url:'https://example.test/recovery.pdf#page=10',Description:'copy'}};
  assert.equal(matchesRestoreSource(live,expected,captured,['Title','RequirementKey']),true);
  live.SourceCaptureLink.Url='https://example.test/different.pdf#page=10';
  assert.equal(matchesRestoreSource(live,expected,captured,['Title','RequirementKey']),false);
  live.SourceCaptureLink.Url=captured.SourceCaptureLink.Url;live.Title='Changed';
  assert.equal(matchesRestoreSource(live,expected,captured,['Title','RequirementKey']),false);
  live.Title=captured.Title;live.SourceCaptureLink.Description='Changed';
  assert.equal(matchesRestoreSource(live,expected,captured,['Title','RequirementKey']),false);
});

test('target replay requires matching values and both exact link descriptions', () => {
  const expected={RequirementKey:'r',RequirementText:null,SourceCaptureLink:{Url:'https://example.test/copy#page=1',Description:'page'},RecoveryCopyURI:{Url:'https://example.test/copy',Description:'copy'}};
  const actual=structuredClone(expected);assert.equal(matchesRestoreTarget(actual,expected),true);
  actual.RequirementText='Human edit';assert.equal(matchesRestoreTarget(actual,expected),false);
  actual.RequirementText=null;actual.RecoveryCopyURI.Description='changed';assert.equal(matchesRestoreTarget(actual,expected),false);
});
