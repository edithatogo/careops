// SPDX-License-Identifier: Apache-2.0
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {createRequire} = require('node:module');
const assert = require('node:assert/strict');
const ROOT = path.resolve(__dirname, '../..');
const VERSION = '5.0.0';
const PACKAGES = ['@microsoft/powerquery-parser', '@microsoft/powerquery-language-services'];
const GUIDE = 'modules/careops-incidents/powerbi/incidents_dashboard/power-query/incidents_mvp_queries_v1_20260428.pq';
const OWNER = /^modules\/careops-(finance|rims|incidents)\//;
const LIMIT = 1024 * 1024;

function select(paths) {
    assert.ok(Array.isArray(paths) && paths.length === new Set(paths).size, 'invalid inventory');
    const selected = paths.filter(p => typeof p === 'string' && /\.(m|pq)$/i.test(p));
    for (const p of selected) {
        assert.ok(OWNER.test(p) && !p.includes('\\') && p === path.posix.normalize(p) && !p.split('/').includes('..'), 'unexpected query path');
    }
    const files = selected.filter(p => p !== GUIDE).sort();
    assert.ok(files.length > 0 && files.length <= 256, 'query scope unavailable or oversized');
    return {files, excluded: selected.filter(p => p === GUIDE)};
}

function classify(api, result) {
    if (api.isParseStageOk(result)) return 'pass';
    if (api.isParseStageParseError(result)) return 'syntax-error';
    return 'blocked'; // lexer/common error does not establish parse acceptance
}

async function inspect(root, files, parse) {
    const results = [];
    for (const relative of files) {
        let status = 'blocked';
        try {
            const file = path.join(root, relative);
            assert.ok(fs.realpathSync(file) === file && fs.statSync(file).isFile() && fs.statSync(file).size <= LIMIT);
            status = await parse(new TextDecoder('utf-8', {fatal: true}).decode(fs.readFileSync(file)));
            assert.ok(['pass', 'syntax-error', 'blocked'].includes(status));
        } catch { status = 'blocked'; }
        results.push({path: relative, status});
    }
    return results;
}

function loadPackages(directory) {
    const root = fs.realpathSync(directory);
    const req = createRequire(path.join(root, 'package.json'));
    const lock = JSON.parse(fs.readFileSync(path.join(root, 'package-lock.json'), 'utf8'));
    assert.equal(lock.lockfileVersion, 3);
    for (const [location, record] of Object.entries(lock.packages)) {
        if (location === '') continue;
        assert.ok(location.startsWith('node_modules/') && location === path.posix.normalize(location) && !location.includes('\\') && !location.split('/').includes('..'));
        assert.ok(!record.link && /^https:\/\/registry\.npmjs\.org\//.test(record.resolved ?? '') && /^sha512-[A-Za-z0-9+/]+={0,2}$/.test(record.integrity ?? ''), 'incomplete package integrity');
        const packageDir = path.join(root, location);
        assert.equal(fs.realpathSync(packageDir), packageDir);
        assert.equal(JSON.parse(fs.readFileSync(path.join(packageDir, 'package.json'), 'utf8')).version, record.version);
    }
    return PACKAGES.map(name => {
        const packageDir = path.join(root, 'node_modules', name);
        assert.equal(lock.packages['node_modules/' + name]?.version, VERSION);
        const resolved = req.resolve(name);
        assert.ok(fs.realpathSync(resolved).startsWith(packageDir + path.sep));
        return req(name);
    });
}

async function main() {
    assert.equal(process.argv.length, 4, 'Supply reviewed installed package directory and exact Node version');
    assert.equal(process.versions.node, process.argv[3]);
    const scope = select(JSON.parse(fs.readFileSync(path.join(ROOT, 'PUBLIC_SOURCE_FILES.json'), 'utf8')).files);
    const [parser, services] = loadPackages(process.argv[2]);
    const parse = async text => classify(parser.TaskUtils, await parser.TaskUtils.tryLexParse(parser.DefaultSettings, text));
    assert.equal(await parse('let x = 1 in x'), 'pass');
    assert.equal(await parse('let x = 1 in'), 'syntax-error');
    const settings = {inspectionSettings: {...parser.DefaultSettings, isWorkspaceCacheAllowed: false, library: services.Library.NoOpLibrary, eachScopeById: undefined, typeStrategy: services.TypeStrategy.Extended}, isWorkspaceCacheAllowed: false, initialCorrelationId: undefined, traceManager: parser.DefaultSettings.traceManager};
    const analysis = services.AnalysisUtils.analysis(services.textDocument('file:///fixture.pq', 1, 'let answer = 42 in answer'), settings);
    try {
        const symbols = parser.ResultUtils.assertOk(await analysis.getDocumentSymbols());
        assert.ok(Array.isArray(symbols) && symbols.some(x => x.name === 'answer'), 'language service positive control failed');
    } finally { analysis.dispose(); }
    const results = await inspect(ROOT, scope.files, parse);
    console.log(JSON.stringify({node: process.versions.node, version: VERSION, excluded: scope.excluded, results, nativeOperationsExecuted: false}));
    return results.every(x => x.status === 'pass') ? 0 : 1;
}

module.exports = {select, inspect, classify};
if (require.main === module) main().then(code => { process.exitCode = code; }).catch(() => { console.error('Power Query qualification refused; raw diagnostics withheld.'); process.exitCode = 1; });
