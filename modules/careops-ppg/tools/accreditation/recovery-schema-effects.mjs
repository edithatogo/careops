/* Existing platform web hooks: named recovery lists and one field extension. */
const platform='Microsoft.SharePoint, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c';
const publishing='Microsoft.SharePoint.Publishing, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c';
const sharing='Microsoft.SharePoint.Internal.SitePages.Sharing.PageSharingEventReceiver';
const asyncSharing='Microsoft.SharePoint.Publishing.SitePageSharingAsyncSecurityEventReceiver';
const spec=[
 ...[309,310,311,312].map(event=>[sharing,platform,sharing,event,1]),
 ['',platform,'Microsoft.SharePoint.Applications.HierarchyTasksList.SPHierarchyTaskListEventReceiver',10104,2],
 ...[10105,10106].map(event=>['','Microsoft.SharePoint.Taxonomy, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c','Microsoft.SharePoint.Taxonomy.ContentTypeSync.Internal.SPContentTypesUsageListEventReciever',event,2]),
 ['Auto-Follow New Site Event receiver','Microsoft.Office.Server.UserProfiles, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c','Microsoft.Office.Server.UserProfiles.ContentFollowingWebEventReceiver',10204,2],
 ...[10309,10310,10311,10312].map(event=>[asyncSharing,publishing,asyncSharing,event,2]),
 ['','Microsoft.SharePoint.Core, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c','Microsoft.SharePoint.AccessRequestsSecurityEventReceiver',10312,2]
];
export function validateRecoverySchemaWebEffects({receivers,title,operation,baseTemplate,observedAt,now=Date.now()}){
 const existingRequirements=['PPG NSQHS Recovery Requirements 20261025','PPG Framework Editions','PPG Recovery Framework Editions'].includes(title);
 if((!existingRequirements&&!['PPG NSQHS Recovery External Decisions 20261028','PPG NSQHS Recovery Decision Events 20261028','PPG NSQHS Independent Recovery Requirements 20261029','PPG NSQHS Ordered History Recovery 20261029','PPG Standard Indicator Definitions','PPG Recovery Guidance References','PPG Source Update Leads','PPG Hospital Dataset Captures','PPG Hospital Facilities','PPG Hospital Current Metrics','PPG Hospital Busyness Trends'].includes(title))||!['create-list','create-field'].includes(operation)||existingRequirements&&operation!=='create-field'||baseTemplate!==100)throw Error('EXACT_RECOVERY_SCHEMA_SCOPE_REQUIRED');
 const age=now-Date.parse(observedAt);if(!Number.isFinite(age)||age<0||age>3600000)throw Error('FRESH_WEB_EFFECTS_REQUIRED');
 if(!Array.isArray(receivers)||receivers.length!==spec.length||new Set(receivers.map(r=>r.ReceiverId?.toLowerCase())).size!==spec.length)throw Error('EXACT_WEB_PLATFORM_BASELINE_REQUIRED');
 for(const[name,assembly,klass,event,sync]of spec){const found=receivers.filter(r=>r.ReceiverName===name&&r.ReceiverAssembly===assembly&&r.ReceiverClass===klass&&r.EventType===event&&r.Synchronization===sync&&r.SequenceNumber===10000&&r.ReceiverUrl===null&&/^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i.test(r.ReceiverId??''));if(found.length!==1)throw Error('WEB_PLATFORM_HANDLER_CHANGED');}
 return{qualified:true,scope:'selected-generic-recovery-list-schema-only',platformHandlers:spec.length,permissionsChangesAllowed:false,sharingAllowed:false,notificationsAllowed:false,deleteAllowed:false};
}
