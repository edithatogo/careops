import test from 'node:test';import assert from 'node:assert/strict';
import {officialSourceURL} from '../tools/external-catalogue/source-urls.mjs';
test('exact official hosts pass and unsafe equivalent-looking routes fail',()=>{
 for(const host of ['www.safetyandquality.gov.au','www.health.qld.gov.au'])for(const suffix of ['/index',':443/index'])assert.equal(officialSourceURL('https://'+host+suffix),'https://'+host+suffix);
 for(const url of ['http://www.health.qld.gov.au/a','https://health.qld.gov.au/a','https://www.health.qld.gov.au.evil.example/a','https://user'+'@'+'www.health.qld.gov.au/a','https://www.health.qld.gov.au:444/a','https://www.health.qld.gov.au/a#x',' https://www.health.qld.gov.au/a','https://www.health.qld.gov.au/a b','https://www.health.qld.gov.au/\nfoo','https://www.health.qld.gov.au\\foo'])assert.throws(()=>officialSourceURL(url));
});
test('qualified Board origins are exact and opaque document queries stay distinct',()=>{
 for(const host of ['www.ahpra.gov.au','www.medicalboard.gov.au'])assert.equal(officialSourceURL('https://'+host+'/index'),'https://'+host+'/index');
 for(const url of ['https://www.dentalboard.gov.au/index','https://evil.medicalboard.gov.au/a','https://www.ahpra.gov.au.evil.example/a','https://user@www.medicalboard.gov.au/a'])assert.throws(()=>officialSourceURL(url));
 const a='https://www.ahpra.gov.au/documents/default.aspx?record=fictional-A&dbid=AP',b=a.replace('fictional-A','fictional-B');assert.equal(officialSourceURL(a),a);assert.equal(officialSourceURL(b),b);assert.notEqual(a,b);
});

test('METEOR registry source is exact',()=>{assert.equal(officialSourceURL('https://meteor.aihw.gov.au/content/123/Print'),'https://meteor.aihw.gov.au/content/123/Print');for(const u of ['https://meteor.aihw.gov.au.evil.test/content/123','https://aihw.gov.au/content/123','https://user@meteor.aihw.gov.au/content/123'])assert.throws(()=>officialSourceURL(u));});

test('observed public-careers redirect origin is exact and keeps opaque queries',()=>{
 const u='https://www.careers.health.qld.gov.au/resources/fictional.pdf?revision=1%2F2';
 assert.equal(officialSourceURL(u),u);
 for(const bad of ['https://www.careers.health.qld.gov.au.evil.test/a',
  'https://user'+'@'+'www.careers.health.qld.gov.au/a','https://other.careers.health.qld.gov.au/a'])assert.throws(()=>officialSourceURL(bad));
});
