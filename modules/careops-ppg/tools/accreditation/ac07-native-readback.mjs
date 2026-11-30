/* Reconcile selected recovery bytes and preserve every pre-existing list item. */
import {createHash} from 'node:crypto';
import {planAc07EvidenceRecovery} from './ac07-evidence-recovery.mjs';

export function verifyAc07RecoveryReadback({source,capture,siteUrl,folder,copy,fileBytes,before,after}){
 if(!Buffer.isBuffer(fileBytes)||!Array.isArray(before)||!Array.isArray(after)||!copy||copy.nativeVersion!=='1.0'||!Number.isInteger(copy.itemId)||copy.itemId<1)throw Error('AC07_READBACK_INPUT_REQUIRED');
 const sha256=createHash('sha256').update(fileBytes).digest('hex');if(sha256!==capture.sha256||fileBytes.length!==capture.bytes)throw Error('AC07_RECOVERY_BYTES_DIFFER');
 const plan=planAc07EvidenceRecovery({source,capture,copy:{url:copy.url,sha256,bytes:fileBytes.length},siteUrl,folder,existing:after});if(plan.action!=='unchanged')throw Error('AC07_RECOVERED_RECORD_MISSING');
 if(new Set(before.map(r=>r.Id)).size!==before.length||new Set(after.map(r=>r.Id)).size!==after.length)throw Error('AC07_DUPLICATE_NATIVE_ITEMS');
 for(const old of before){const current=after.find(r=>r.Id===old.Id);if(!old.__metadata?.etag||!current||current.__metadata?.etag!==old.__metadata.etag)throw Error('AC07_EXISTING_ITEM_CHANGED');}
 const hadVersion=before.some(r=>r.EvidenceVersionKey===capture.evidenceVersionKey);if(after.length!==before.length+(hadVersion?0:1))throw Error('AC07_UNEXPECTED_ITEM_COUNT');
 return{verified:true,recordItemId:plan.itemId,fileItemId:copy.itemId,fileVersion:copy.nativeVersion,sha256,priorItemsPreserved:before.length,replay:hadVersion};
}
