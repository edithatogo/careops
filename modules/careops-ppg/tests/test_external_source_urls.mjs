import {mkdtempSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {after} from 'node:test';

import test from 'node:test';import assert from 'node:assert/strict';
import {officialSourceURL} from '../tools/external-catalogue/source-urls.mjs';

const profileDir = mkdtempSync(join(tmpdir(), 'ppg-source-profile-'));
const profileFile = join(profileDir, 'sources.json');
writeFileSync(profileFile, JSON.stringify({
    schemaVersion: 1, officialHosts: ['www.policy.example', 'careers.policy.example']
}));
const setting = 'PPG_OFFICIAL_SOURCE_PROFILE';
const originalProfile = process.env[setting];
process.env[setting] = profileFile;
after(() => {
    if (originalProfile === undefined) delete process.env[setting];
    else process.env[setting] = originalProfile;
    rmSync(profileDir, {recursive: true});
});
test('deployment origins require an exact private profile', () => {
    delete process.env[setting];
    try {
        assert.throws(() => officialSourceURL('https://www.policy.example/a'));
        assert.equal(officialSourceURL('https://www.safetyandquality.gov.au/a'),
            'https://www.safetyandquality.gov.au/a');
    } finally {
        process.env[setting] = profileFile;
    }
});

test('exact official hosts pass and unsafe equivalent-looking routes fail',()=>{
 for(const host of ['www.safetyandquality.gov.au','www.policy.example'])for(const suffix of ['/index',':443/index'])assert.equal(officialSourceURL('https://'+host+suffix),'https://'+host+suffix);
 for(const url of ['http://www.policy.example/a','https://policy.example/a','https://www.policy.example.evil.example/a','https://user'+'@'+'www.policy.example/a','https://www.policy.example:444/a','https://www.policy.example/a#x',' https://www.policy.example/a','https://www.policy.example/a b','https://www.policy.example/\nfoo','https://www.policy.example\\foo'])assert.throws(()=>officialSourceURL(url));
});
test('qualified Board origins are exact and opaque document queries stay distinct',()=>{
 for(const host of ['www.ahpra.gov.au','www.medicalboard.gov.au'])assert.equal(officialSourceURL('https://'+host+'/index'),'https://'+host+'/index');
 for(const url of ['https://www.dentalboard.gov.au/index','https://evil.medicalboard.gov.au/a','https://www.ahpra.gov.au.evil.example/a','https://user@www.medicalboard.gov.au/a'])assert.throws(()=>officialSourceURL(url));
 const a='https://www.ahpra.gov.au/documents/default.aspx?record=fictional-A&dbid=AP',b=a.replace('fictional-A','fictional-B');assert.equal(officialSourceURL(a),a);assert.equal(officialSourceURL(b),b);assert.notEqual(a,b);
});

test('METEOR registry source is exact',()=>{assert.equal(officialSourceURL('https://meteor.aihw.gov.au/content/123/Print'),'https://meteor.aihw.gov.au/content/123/Print');for(const u of ['https://meteor.aihw.gov.au.evil.test/content/123','https://aihw.gov.au/content/123','https://user@meteor.aihw.gov.au/content/123'])assert.throws(()=>officialSourceURL(u));});

test('observed public-careers redirect origin is exact and keeps opaque queries',()=>{
 const u='https://careers.policy.example/resources/fictional.pdf?revision=1%2F2';
 assert.equal(officialSourceURL(u),u);
 for(const bad of ['https://careers.policy.example.evil.test/a',
  'https://user'+'@'+'careers.policy.example/a','https://other.careers.policy.example/a'])assert.throws(()=>officialSourceURL(bad));
});
