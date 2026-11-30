/* Read-only selected-artifact integrity checks; no substantive evidence review. */
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {checkedReadUrl, connectEvidenceReader, qualifiedSdkVersion} from '../cited-evidence/cli-read.mjs';

const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const uuid = /^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i;
function requireValue(ok) { if (!ok) throw Error('INVALID_ARTIFACT_MANIFEST'); }
function decoded(bytes) { const value=JSON.parse(bytes.toString('utf8')); return value.d??value; }
function byteCount(value) {
 if((typeof value!=='number' && !(typeof value==='string' && /^\d+$/.test(value))) ||
  !Number.isSafeInteger(Number(value)) || Number(value)<0) throw Error('metadata');
 return Number(value);
}

export function validateManifest(manifest) {
 requireValue(manifest?.schemaVersion===1 && Array.isArray(manifest.artifacts) &&
  manifest.artifacts.length>0 && manifest.artifacts.length<=20);
 const keys=new Set();
 for(const row of manifest.artifacts) {
  requireValue(row && typeof row.key==='string' && /^[a-z0-9][a-z0-9:._-]{0,199}$/i.test(row.key) &&
   !keys.has(row.key) && typeof row.fileUniqueId==='string' && uuid.test(row.fileUniqueId) && !/^0{8}-0{4}-0{4}-0{4}-0{12}$/.test(row.fileUniqueId) &&
   typeof row.sha256==='string' && /^[a-f0-9]{64}$/.test(row.sha256) &&
   Number.isSafeInteger(row.bytes) && row.bytes>=0 && row.bytes<=2000000 &&
   typeof row.versionLabel==='string' && /^\d+\.\d+$/.test(row.versionLabel) &&
   (row.mode==='current' || row.mode==='historical' && Number.isSafeInteger(row.versionId) && row.versionId>0));
  keys.add(row.key);
 }
 return manifest;
}

export async function checkArtifacts({siteUrl, manifest, reader}) {
 validateManifest(manifest);
 checkedReadUrl(siteUrl,siteUrl+'/_api/web/currentuser');
 const results=[];
 for(const row of manifest.artifacts) {
  const base=siteUrl+"/_api/web/GetFileById(guid'"+row.fileUniqueId+"')";
  const metadata=base+'?$select=UniqueId,ETag,UIVersionLabel,Length';
  try {
   const before=decoded(await reader.get(metadata));
   if(before.UniqueId?.toLowerCase()!==row.fileUniqueId.toLowerCase()) throw Error('identity');
   // The current file ETag and version are observations, not publisher editions.
   if(typeof before.ETag!=='string' || !before.ETag || typeof before.UIVersionLabel!=='string' ||
    !/^\d+\.\d+$/.test(before.UIVersionLabel)) throw Error('metadata');
   byteCount(before.Length);
   let target=base, historyBefore;
   if(row.mode==='historical') {
    target=base+'/Versions('+row.versionId+')';
    historyBefore=decoded(await reader.get(target+'?$select=ID,VersionLabel,Size'));
    if(historyBefore.ID!==row.versionId || historyBefore.VersionLabel!==row.versionLabel ||
      byteCount(historyBefore.Size)!==row.bytes) throw Error('version');
   } else if(before.UIVersionLabel!==row.versionLabel || byteCount(before.Length)!==row.bytes) throw Error('version');
   const bytes=await reader.get(target+'/$value',{binary:true});
   if(!Buffer.isBuffer(bytes) || bytes.length!==row.bytes || sha(bytes)!==row.sha256) throw Error('bytes');
   if(historyBefore) {
    const after=decoded(await reader.get(target+'?$select=ID,VersionLabel,Size'));
    if(after.ID!==historyBefore.ID || after.VersionLabel!==historyBefore.VersionLabel || after.Size!==historyBefore.Size) throw Error('changed');
   }
   const after=decoded(await reader.get(metadata));
   if(['UniqueId','ETag','UIVersionLabel','Length'].some(k=>after[k]!==before[k])) throw Error('changed');
   results.push({key:row.key,status:'verified',selectedVersion:row.versionLabel,
    currentVersion:before.UIVersionLabel,bytes:bytes.length,sha256:sha(bytes)});
  } catch(error) {
   const status=error.response?.status??error.status;
   const reason=status===404?'missing':status===401||status===403?'unavailable':
    ['identity','version','bytes','changed','metadata'].includes(error.message)?'changed-or-invalid':'read-failed';
   results.push({key:row.key,status:'held',reason});
  }
 }
 return {schemaVersion:1,observedAt:new Date().toISOString(),results,
  complete:results.every(r=>r.status==='verified'),nativeWrites:0,
  applicability:'unassessed',accreditationAcceptance:false};
}

export function renderStatus(report) {
 const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 return '<!doctype html><html lang="en"><meta charset="utf-8"><title>Selected evidence integrity</title>'+
  '<h1>Selected evidence integrity</h1><p>As of '+escape(report.observedAt)+
  '. Integrity only. Applicability is unassessed; no accreditation acceptance.</p><table><tr><th>Selected key</th><th>State</th><th>Detail</th></tr>'+
  report.results.map(r=>'<tr><td>'+escape(r.key)+'</td><td>'+escape(r.status)+'</td><td>'+
   escape(r.status==='verified'?'Exact selected version '+r.selectedVersion+' verified; current file version '+r.currentVersion:
    r.reason+'; retain the frozen reference and resolve the evidence gap')+'</td></tr>').join('')+'</table></html>\n';
}

async function main() {
 try {
  if(process.argv.length!==6) throw Error('USAGE: config manifest independent-sha256 new-output-directory');
  const [configPath,manifestPath,pin,output]=process.argv.slice(2),raw=fs.readFileSync(manifestPath);
  if(!/^[a-f0-9]{64}$/.test(pin) || sha(raw)!==pin) throw Error('MANIFEST_PIN_MISMATCH');
  const manifest=validateManifest(JSON.parse(raw)),config=JSON.parse(fs.readFileSync(configPath));
  if(typeof config.sdkDirectory!=='string'||!path.isAbsolute(config.sdkDirectory))throw Error('SDK_VERSION_UNQUALIFIED');
  const sdk=fs.realpathSync(config.sdkDirectory),pkg=JSON.parse(fs.readFileSync(path.join(sdk,'../package.json')));
  if(pkg.name!=='@pnp/cli-microsoft365'||pkg.version!==qualifiedSdkVersion)throw Error('SDK_VERSION_UNQUALIFIED');
  checkedReadUrl(config.siteUrl,config.siteUrl+'/_api/web/currentuser');
  fs.mkdirSync(output,{mode:0o700});
  const [{default:auth},{default:request}]=await Promise.all(['Auth.js','request.js'].map(n=>import(pathToFileURL(path.join(sdk,n)))));
  const reader=await connectEvidenceReader(config,{auth,request});
  const report=await checkArtifacts({siteUrl:config.siteUrl,manifest,reader});
  report.manifestSHA256=pin;
  for(const[name,content]of [['receipt.json',JSON.stringify(report,null,2)+'\n'],['status.html',renderStatus(report)]])
   fs.writeFileSync(path.join(output,name),content,{flag:'wx',mode:0o600});
  console.log(JSON.stringify({complete:report.complete,checked:report.results.length,nativeWrites:0}));
  if(!report.complete)process.exitCode=2;
 }catch(error){console.log(JSON.stringify({status:'held',reason:['MANIFEST_PIN_MISMATCH','INVALID_ARTIFACT_MANIFEST','SDK_VERSION_UNQUALIFIED'].includes(error.message)?error.message:'qualified-read-or-output-unavailable',nativeWrites:0}));process.exitCode=1;}
}
if(process.argv[1]&&path.resolve(process.argv[1])===path.resolve(new URL(import.meta.url).pathname))await main();
