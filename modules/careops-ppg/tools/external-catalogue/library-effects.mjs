/* Apache-2.0. Exact document-library platform baseline, not a generic allowlist.
   No transport, credentials, subscription edits or email authority. */
import {effectsDigest,validateAssessmentEffects} from '../review-intelligence/assessment-effects.mjs';
const taxonomy='Microsoft.SharePoint.Taxonomy, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c';
const oneNote='Microsoft.SharePoint,Version=16.0.0.0,Culture=neutral,PublicKeyToken=71e9bce111e9429c';
const following='Microsoft.Office.Server.UserProfiles, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c';
const tuples=[
 ['TaxonomyItemSynchronousAddedEventReceiver',taxonomy,'Microsoft.SharePoint.Taxonomy.TaxonomyItemEventReceiver',1,1],
 ['TaxonomyItemUpdatingEventReceiver',taxonomy,'Microsoft.SharePoint.Taxonomy.TaxonomyItemEventReceiver',2,1],
 ['OneNoteItemAddedEventReceiver',oneNote,'Microsoft.SharePoint.OneNote.SPOneNoteItemEventReceiver',10001,2],
 ['OneNoteItemUpdatedEventReceiver',oneNote,'Microsoft.SharePoint.OneNote.SPOneNoteItemEventReceiver',10002,2],
 ['OneNoteItemDeletedEventReceiver',oneNote,'Microsoft.SharePoint.OneNote.SPOneNoteItemEventReceiver',10003,2],
 ['Content Following Item Updated Event Receiver 101',following,'Microsoft.Office.Server.UserProfiles.ContentFollowingItemEventReceiver',10002,2],
];
const guid=/^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i;
export function validateLibraryEffects(input,expected){
 const {binding,effects,qualification:q}=input,list=binding?.list;
 if(!expected||!guid.test(expected.id||'')||list?.Id!==expected.id||list?.Title!==expected.title||list?.BaseTemplate!==101||list?.EnableVersioning!==true||list?.RootFolder?.ServerRelativeUrl!==expected.folder)throw Error('EXACT_VERSIONED_DOCUMENT_LIBRARY_REQUIRED');
 if(!effects||!Array.isArray(effects.receivers)||effects.receivers.length!==17||!q)throw Error('EXACT_LIBRARY_EFFECTS_REQUIRED');
 // Bind all seventeen native definitions before deriving the unchanged List core.
 if(effectsDigest(effects)!==q.nativeEffectsSHA256)throw Error('EFFECTS_CHANGED_REQUALIFY');
 const ids=new Set();
 for(const r of effects.receivers){
  if(!guid.test(r.ReceiverId||'')||ids.has(r.ReceiverId.toLowerCase()))throw Error('UNIQUE_NATIVE_RECEIVER_IDS_REQUIRED');
  ids.add(r.ReceiverId.toLowerCase());
 }
 if((input.alerts||[]).some(a=>!guid.test(a.listId||'')||a.listId.toLowerCase()===list.Id.toLowerCase()))throw Error('ALERT_TARGET_UNQUALIFIED');
 const remaining=[...effects.receivers];
 for(const [name,assembly,receiverClass,event,sync] of tuples){
  const matches=remaining.filter(r=>r.ReceiverName===name&&r.ReceiverAssembly===assembly&&r.ReceiverClass===receiverClass&&r.EventType===event&&r.Synchronization===sync&&r.SequenceNumber===10000&&r.ReceiverUrl===null);
  if(matches.length!==1)throw Error('UNKNOWN_OR_CHANGED_LIBRARY_HANDLER');
  remaining.splice(remaining.indexOf(matches[0]),1);
 }
 const core={...effects,receivers:remaining};
 const result=validateAssessmentEffects({...input,effects:core,qualification:{...q,nativeEffectsSHA256:effectsDigest(core)}});
 return {...result,kind:'exact-document-library-platform-and-realtime',effectsSHA256:q.nativeEffectsSHA256,platformHandlers:6,realtimeHandlers:11,emailAllowed:false,
  scope:'Exact versioned document library and six observed internal platform definitions, plus unchanged List realtime/alert/flow checks; no tenant-wide or platform-implementation audit'};
}
