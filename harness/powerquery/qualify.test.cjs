// SPDX-License-Identifier: Apache-2.0
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {select, inspect, classify} = require('./qualify.cjs');
const m = 'modules/careops-finance/example.m';
const pq = 'modules/careops-incidents/powerbi/incidents_dashboard/power-query/incidents_mvp_queries_v1_20260428.pq';

test('selects maintained documents and records the known multi-query guide', () => {
    assert.deepEqual(select([pq, 'README.md', m]), {files: [m], excluded: [pq]});
});
test('rejects duplicate, traversal, empty and unexpected source scope', () => {
    for (const paths of [[m, m], ['modules/careops-finance/../example.m'], ['README.md'], [m, 'other/example.m']]) {
        assert.throws(() => select(paths));
    }
});
test('distinguishes syntax rejection from infrastructure failure', () => {
    const api = {isParseStageOk: x => x === 'ok', isParseStageParseError: x => x === 'syntax', isLexStageError: x => x === 'lex'};
    assert.equal(classify(api, 'ok'), 'pass');
    assert.equal(classify(api, 'syntax'), 'syntax-error');
    assert.equal(classify(api, 'other'), 'blocked');
});
test('reports actual parser outcome and refuses missing or linked input', async () => {
    const root = fs.mkdtempSync(path.join(os.tmpdir(), 'alm-pq-'));
    try {
        const file = path.join(root, m);
        fs.mkdirSync(path.dirname(file), {recursive: true});
        fs.writeFileSync(file, 'fictional');
        assert.deepEqual(await inspect(root, [m], async x => x === 'fictional' ? 'syntax-error' : 'pass'), [{path: m, status: 'syntax-error'}]);
        fs.unlinkSync(file);
        assert.deepEqual(await inspect(root, [m], async () => 'pass'), [{path: m, status: 'blocked'}]);
        fs.symlinkSync(path.join(root, 'outside'), file);
        assert.deepEqual(await inspect(root, [m], async () => 'pass'), [{path: m, status: 'blocked'}]);
    } finally { fs.rmSync(root, {recursive: true, force: true}); }
});
