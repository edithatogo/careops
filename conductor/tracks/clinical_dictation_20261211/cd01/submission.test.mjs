// SPDX-License-Identifier: Apache-2.0
// Synthetic test data only. No actual patient or tenant records.
import test from 'node:test';
import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { SubmissionModel, SubmissionError } from './submission.mjs';

const media = (mime, bytes) => JSON.stringify(`data:${mime};base64,${bytes.toString('base64')}`);
// Container-header fixtures are intentionally NOT decodable audio.
const ogg = Buffer.concat([Buffer.from('OggS'), Buffer.alloc(100, 7)]);
const mp4 = Buffer.concat([Buffer.from([0, 0, 0, 24]), Buffer.from('ftypM4A '), Buffer.alloc(100, 7)]);
const policy = () => new Map([
  ['writer-a', { submit: ['alpha'], receive: [] }],
  ['writer-b', { submit: ['alpha'], receive: [] }],
  ['reader-a', { submit: [], receive: ['alpha'] }],
  ['reader-b', { submit: [], receive: ['beta'] }],
]);
const model = (maxBytes = 1048576) => new SubmissionModel({ roles: policy(), maxBytes });
const request = (overrides = {}) => ({ jobKey: randomUUID(), service: 'alpha',
  subjectRef: 'SYNTHETIC-A', encounterRef: 'VISIT-A', documentType: 'letter',
  priority: 'routine', audioJson: media('audio/ogg', ogg), ...overrides });
const rejects = (fn, code) => assert.throws(fn, (e) => e instanceof SubmissionError && e.code === code);

test('malformed current role scope cannot authorize a substring service', () => {
  for (const submit of ['not-alpha', 1, ['alpha', null]]) {
    const m = model(), q = request();
    m.roles.set('writer-a', {submit});
    rejects(() => m.submit('writer-a', q), 'denied');
    rejects(() => m.status('writer-a', q.jobKey), 'denied');
    assert.equal(m.jobs.size, 0);
    assert.equal(m.files.size, 0);
  }
});

test('malformed receiving scope cannot disclose committed audio', () => {
  const m = model(), q = request();
  m.submit('writer-a', q);
  m.roles.set('reader-a', {receive: 'not-alpha'});
  rejects(() => m.playback('reader-a', q.jobKey), 'denied');
});

test('first submit confirms matching immutable file and owner receipt', () => {
  const m = model(), q = request(); const r = m.submit('writer-a', q);
  assert.equal(r.outcome, 'Submitted'); assert.equal(r.jobKey, q.jobKey);
  assert.deepEqual(Object.keys(r).sort(), ['jobKey','outcome','submittedAt']);
  assert.deepEqual(m.status('writer-a', q.jobKey), r);
  assert.deepEqual(m.playback('reader-a', q.jobKey), ogg);
  assert.equal(m.jobs.size, 1); assert.equal(m.files.size, 1);
  assert.equal(m.jobs.get(q.jobKey).fileName, `${q.jobKey}.ogg`);
});
test('same request is idempotent, including receipt timestamp', () => {
  const m = model(), q = request(); const r = m.submit('writer-a', q);
  assert.deepEqual(m.submit('writer-a', q), r); assert.equal(m.files.size, 1);
});
for (const fault of ['afterStage','afterFile','afterReadback','afterCommit']) {
  test(`reconcile ${fault} interruption without duplicate`, () => {
    const m = model(), q = request(); rejects(() => m.submit('writer-a', q, fault), 'unknown');
    const before = m.status('writer-a', q.jobKey);
    assert.equal(before.outcome, fault === 'afterCommit' ? 'Submitted' : 'Pending');
    if (fault !== 'afterCommit') rejects(() => m.playback('reader-a', q.jobKey), 'not_ready');
    const result = m.submit('writer-a', q); assert.equal(result.outcome, 'Submitted');
    assert.equal(m.jobs.size, 1); assert.equal(m.files.size, 1);
    assert.deepEqual(m.playback('reader-a', q.jobKey), ogg);
  });
}
test('unknown key does not look accepted', () => {
  const m = model(); assert.equal(m.status('writer-a', randomUUID()).outcome, 'NotFound');
});
test('stale job version blocks finalization', () => {
  const m = model(), q = request(); rejects(() => m.submit('writer-a', q, 'staleVersion'), 'conflict');
  assert.equal(m.status('writer-a', q.jobKey).outcome, 'Pending');
  assert.equal(m.submit('writer-a', q).outcome, 'Submitted');
});
test('metadata change after staging is rejected, even before any audio exists', () => {
  const m = model(), q = request(); rejects(() => m.submit('writer-a', q, 'afterStage'), 'unknown');
  rejects(() => m.submit('writer-a', {...q, subjectRef:'SYNTHETIC-B'}), 'conflict');
  assert.equal(m.files.size, 0); assert.equal(m.submit('writer-a', q).outcome, 'Submitted');
});
test('audio change after first durable file write is rejected', () => {
  const m = model(), q = request(); rejects(() => m.submit('writer-a', q, 'afterFile'), 'unknown');
  const other = Buffer.from(ogg); other[other.length - 1] = 8;
  rejects(() => m.submit('writer-a', {...q, audioJson:media('audio/ogg', other)}), 'conflict');
  assert.equal(m.status('writer-a', q.jobKey).outcome, 'Pending');
  assert.equal(m.submit('writer-a', q).outcome, 'Submitted');
});
test('changed format or length after staging is rejected', () => {
  const m = model(), q = request(); rejects(() => m.submit('writer-a', q, 'afterStage'), 'unknown');
  rejects(() => m.submit('writer-a', {...q,audioJson:media('audio/mp4',mp4)}), 'conflict');
  rejects(() => m.submit('writer-a', {...q,audioJson:media('audio/ogg',Buffer.concat([ogg,Buffer.from('a')]))}), 'conflict');
});
test('corrupt staged file is not overwritten on retry', () => {
  const m = model(), q = request(); rejects(() => m.submit('writer-a',q,'afterFile'),'unknown');
  m.files.get(`${q.jobKey}.ogg`).bytes[20] ^= 1;
  rejects(() => m.submit('writer-a',q),'integrity');
  assert.equal(m.status('writer-a',q.jobKey).outcome,'Hold');
});
test('missing committed file yields Hold, not success or automatic replacement', () => {
  const m = model(), q = request(); m.submit('writer-a', q); m.files.delete(`${q.jobKey}.ogg`);
  assert.equal(m.status('writer-a', q.jobKey).outcome, 'Hold');
  rejects(() => m.submit('writer-a', q), 'integrity');
  rejects(() => m.playback('reader-a', q.jobKey), 'integrity');
  assert.equal(m.files.size, 0);
});
test('changed committed bytes yield Hold even with same file length', () => {
  const m = model(), q = request(); m.submit('writer-a', q); m.files.get(`${q.jobKey}.ogg`).bytes[30] ^= 1;
  assert.equal(m.status('writer-a', q.jobKey).outcome, 'Hold');
  rejects(() => m.playback('writer-a', q.jobKey), 'integrity');
});
test('mutating returned audio does not modify source file', () => {
  const m = model(), q = request(); m.submit('writer-a', q); m.playback('reader-a',q.jobKey).fill(0);
  assert.deepEqual(m.playback('reader-a',q.jobKey),ogg);
});
test('cross-clinician, cross-service, unknown and revoked roles denied', () => {
  const m = model(), q = request(); m.submit('writer-a', q);
  rejects(() => m.status('writer-b',q.jobKey), 'denied');
  rejects(() => m.playback('writer-b',q.jobKey), 'denied');
  rejects(() => m.submit('writer-b',q), 'denied');
  rejects(() => m.playback('reader-b',q.jobKey), 'denied');
  rejects(() => m.submit('reader-a',request()), 'denied');
  rejects(() => m.submit('unknown',request()), 'denied');
  rejects(() => m.submit('writer-a',request({service:'beta'})), 'denied');
  m.roles.delete('reader-a'); rejects(() => m.playback('reader-a',q.jobKey), 'denied');
  m.roles.delete('writer-a'); rejects(() => m.status('writer-a',q.jobKey), 'denied');
});
test('untrusted extra authority, path, status fields rejected', () => {
  for (const fields of [{actor:'writer-b'}, {role:'admin'}, {status:'Submitted'}, {fileName:'../private'}, {assignee:'reader-a'}]) {
    const m = model(); rejects(() => m.submit('writer-a',request(fields)), 'invalid'); assert.equal(m.jobs.size,0);
  }
});
for (const [label, overrides, code] of [
  ['invalid key', {jobKey:'../outside'}, 'invalid'],
  ['key with trailing newline', {jobKey:randomUUID()+'\n'}, 'invalid'],
  ['subject with trailing newline', {subjectRef:'SYNTHETIC-A\n'}, 'invalid'],
  ['overlong reference', {encounterRef:'A'.repeat(81)}, 'invalid'],
  ['media with trailing newline', {audioJson:JSON.stringify(JSON.parse(media('audio/ogg',ogg))+'\n')}, 'invalid'],
  ['blank subject', {subjectRef:''}, 'invalid'],
  ['invalid encounter', {encounterRef:'   '}, 'invalid'],
  ['bad priority', {priority:'other'}, 'invalid'],
  ['bad type', {documentType:'unrecognised'}, 'invalid'],
  ['bad JSON', {audioJson:'not-json'}, 'invalid'],
  ['URL instead of media', {audioJson:JSON.stringify('https://example.invalid/audio')}, 'invalid'],
  ['noncanonical base64', {audioJson:JSON.stringify('data:audio/ogg;base64,TQ===')}, 'invalid'],
  ['invalid MIME', {audioJson:media('text/plain',ogg)}, 'invalid'],
  ['mismatched container', {audioJson:media('audio/mp4',ogg)}, 'invalid'],
  ['empty audio', {audioJson:media('audio/ogg',Buffer.alloc(0))}, 'invalid'],
]) test(label, () => { const m = model(); rejects(() => m.submit('writer-a',request(overrides)),code); assert.equal(m.jobs.size,0); });
test('candidate size bound rejects oversize audio before write', () => {
  const m = model(32); rejects(() => m.submit('writer-a',request()),'invalid'); assert.equal(m.jobs.size,0);
});
test('actual synthetic audio is byte identical and decodes after submission', () => {
  const codecs = [ ['audio/ogg','libopus','ogg'], ['audio/mp4','aac','mp4'], ['audio/3gpp','aac','3gp'] ];
  for (const [mime,codec,format] of codecs) {
    const args = ['-hide_banner','-loglevel','error','-f','lavfi','-i','sine=frequency=440:sample_rate=16000','-t','0.5','-c:a',codec];
    if (format !== 'ogg') args.push('-movflags','frag_keyframe+empty_moov');
    args.push('-f',format,'pipe:1');
    const encoded = spawnSync('ffmpeg',args,{timeout:10000,maxBuffer:1048576});
    assert.equal(encoded.status,0,encoded.stderr?.toString());
    const m = model(), q = request({audioJson:media(mime,encoded.stdout)});
    assert.equal(m.submit('writer-a',q).outcome,'Submitted');
    const played = m.playback('reader-a',q.jobKey); assert.deepEqual(played,encoded.stdout);
    const decoded = spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-i','pipe:0','-map','0:a:0','-f','null','-'],{input:played,timeout:10000,maxBuffer:1048576});
    assert.equal(decoded.status,0,decoded.stderr?.toString());
  }
});
