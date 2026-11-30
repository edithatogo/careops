/* Plan a single synthetic evidence-version recovery without replacing records. */
const fields=['Title','EvidenceKey','EvidenceVersionKey','SourceSystem','SourceItemKey','ExactVersion','SourceURI','OData__x0053_HA256','ObservedAt'];
const nonempty=x=>typeof x==='string'&&x.trim().length>0;

export function planAc07EvidenceRecovery({source,capture,copy,siteUrl,folder,existing}){
 if(!source||!capture||!copy||!Array.isArray(existing)||fields.some(k=>!nonempty(source[k])))throw Error('COMPLETE_SOURCE_REQUIRED');
 if(source.SourceSystem!=='SharePoint'||source.EvidenceVersionKey!==capture.evidenceVersionKey||source.OData__x0053_HA256!==capture.sha256||copy.sha256!==capture.sha256||copy.bytes!==capture.bytes||!Number.isSafeInteger(capture.bytes)||capture.bytes<1||!/^\w+:/.test(source.EvidenceVersionKey)||!/^[a-f0-9]{64}$/.test(capture.sha256)||!/^[a-f0-9-]{36}$/i.test(capture.fileUniqueId??'')||!nonempty(capture.nativeVersion)||!source.SourceItemKey.toLowerCase().includes(capture.fileUniqueId.toLowerCase())||!source.ExactVersion.includes(capture.nativeVersion)||!source.ExactVersion.toLowerCase().includes(capture.sha256))throw Error('SOURCE_CAPTURE_MISMATCH');
 const site=new URL(siteUrl),uri=new URL(copy.url);if(site.protocol!=='https:'||uri.origin!==site.origin||uri.username||uri.password||uri.search||uri.hash||typeof folder!=='string'||!folder.startsWith(site.pathname+'/')||decodeURIComponent(uri.pathname)!==folder+'/NSQHS-SYNTHETIC-EVIDENCE-AC07-V2.txt')throw Error('RECOVERY_COPY_TARGET_MISMATCH');
 const payload=Object.fromEntries(fields.map(k=>[k,source[k]]));payload.RecoveryCopyURI={__metadata:{type:'SP.FieldUrlValue'},Url:uri.href,Description:'Synthetic AC-07 evidence version 2.0 recovery copy'};
 const matches=existing.filter(r=>r.EvidenceVersionKey===payload.EvidenceVersionKey);if(matches.length>1)throw Error('DUPLICATE_EVIDENCE_VERSION');
 if(matches.length===0)return{action:'create',payload};
 const row=matches[0];for(const key of fields)if(row[key]!==payload[key])throw Error('EXISTING_EVIDENCE_CONFLICT:'+key);
 if(row.RecoveryCopyURI?.Url!==payload.RecoveryCopyURI.Url||row.RecoveryCopyURI?.Description!==payload.RecoveryCopyURI.Description)throw Error('EXISTING_RECOVERY_COPY_CONFLICT');
 return{action:'unchanged',payload,itemId:row.Id};
}
