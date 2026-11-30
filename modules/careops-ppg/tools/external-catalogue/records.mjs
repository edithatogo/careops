/* External-publication rows: inject a qualified, exactly-once native transport. */
import {createHash} from 'node:crypto';
import {officialSourceURL} from './source-urls.mjs';
export const fields = ['Title','RecordKey','RecordKind','PublicationKey','EditionKey','Issuer',
 'ReferringDocumentUID','SourceStatus','SourceRole','TrancheKey','RecordJSON','PayloadSHA256','ReviewState','OfficialURL','EvidenceURL','RelatedRecordsURL'];
export function checkRows(rows,site) {
 if (!Array.isArray(rows) || !rows.length || new Set(rows.map(r=>r.RecordKey)).size!==rows.length) throw Error('UNIQUE_NONEMPTY_RECORDS_REQUIRED');
 for (const row of rows) {
  if (Object.keys(row).some(k=>!fields.includes(k)) || fields.some(k=>!(k in row)) ||
      row.ReviewState!=='Proposed' || !/^[a-z0-9][a-z0-9:._-]{0,199}$/.test(row.RecordKey) ||
      !/^[a-f0-9]{64}$/.test(row.PayloadSHA256)) throw Error('INVALID_EXTERNAL_PAYLOAD');
  const record=JSON.parse(row.RecordJSON);
  if (typeof record.title!=='string' || !record.title || [...record.title].slice(0,255).join('')!==row.Title ||
      typeof record.issuer!=='string' || !record.issuer || record.issuer!==row.Issuer ||
      !['Published','Draft','FutureEffective','Superseded','Withdrawn','Unknown','Conflicting'].includes(record.sourceStatus) || record.sourceStatus!==row.SourceStatus ||
      !['Normative','Advisory','Assessment','Supporting','Historical','Development','Unclassified'].includes(record.role) || record.role!==row.SourceRole) throw Error('PAYLOAD_DISPLAY_DRIFT');
  if (record.key!==row.RecordKey || record.kind!==row.RecordKind ||
      (record.publicationKey??null)!==(row.PublicationKey??null) ||
      (record.editionKey??null)!==(row.EditionKey??null) ||
      !['Publication','Edition','Capture','Reference','Resolution','Collection'].includes(record.kind) ||
      record.data?.clinicalApplicabilityAccepted===true ||
      createHash('sha256').update(row.RecordJSON).digest('hex')!==row.PayloadSHA256) throw Error('PAYLOAD_IDENTITY_DRIFT');
  if(row.RecordKind==='Reference') {
   if(row.OfficialURL!==null||!row.ReferringDocumentUID||row.ReferringDocumentUID!==record.data?.referringDocumentUID)throw Error('REFERENCE_PROVENANCE_REQUIRED');
  } else if(row.RecordKind==='Resolution') {
   if(row.OfficialURL!==null||!row.ReferringDocumentUID||row.ReferringDocumentUID!==record.data?.referringDocumentUID||
      !record.data?.referenceKey||!['publication','edition','action'].includes(record.data?.level))throw Error('RESOLUTION_PROVENANCE_REQUIRED');
   if(record.data.level==='publication'&&(row.EditionKey!==null||row.PublicationKey!==record.data.targetKey||
      record.data.targetType!=='Publication'||record.data.publicationCandidateKey!==row.PublicationKey||record.data.editionCandidateKey!==null))throw Error('PUBLICATION_RESOLUTION_IDENTITY_MISMATCH');
   if(record.data.level==='edition'&&(row.EditionKey!==record.data.targetKey||row.EditionKey!==record.data.editionCandidateKey||
      row.PublicationKey!==record.data.publicationCandidateKey||record.data.targetType!=='Publication'))throw Error('EDITION_RESOLUTION_IDENTITY_MISMATCH');
   if(record.data.level==='action'&&(row.EditionKey!==null||row.PublicationKey!==null||record.data.targetType!=='Action'||
      !/^[a-z0-9][a-z0-9:._-]{0,199}$/.test(record.data.targetKey||'')||record.data.publicationCandidateKey!==null||record.data.editionCandidateKey!==null))throw Error('ACTION_RESOLUTION_IDENTITY_MISMATCH');
  } else {
   officialSourceURL(row.OfficialURL);
   if(row.ReferringDocumentUID!==null)throw Error('UNEXPECTED_LOCAL_DOCUMENT_LINK');
  }
  for(const key of ['EvidenceURL','RelatedRecordsURL']){
   if(row[key]===null)continue;
   const target=new URL(row[key]);
   if(target.protocol!=='https:'||!target.hostname.endsWith('.sharepoint.com')||target.username||target.password||target.hash)throw Error('STABLE_NATIVE_LINK_REQUIRED');
   if(site){const bound=new URL(site);if(target.origin!==bound.origin||!target.pathname.startsWith(bound.pathname+'/'))throw Error('BOUND_NATIVE_LINK_REQUIRED');}
   const exactDocumentFilter=key==='EvidenceURL'&&['Reference','Resolution'].includes(row.RecordKind)&&target.pathname.includes('/Lists/')&&target.pathname.endsWith('.aspx')&&target.searchParams.get('FilterField1')==='DocumentUID'&&target.searchParams.get('FilterValue1')===row.ReferringDocumentUID&&[...target.searchParams].length===2;
   if(key==='EvidenceURL'&&target.search&&!exactDocumentFilter)throw Error('STABLE_NATIVE_LINK_REQUIRED');
   if(key==='RelatedRecordsURL'&&(!target.pathname.includes('/Lists/')||!target.pathname.endsWith('.aspx')||target.searchParams.get('FilterField1')!=='PublicationKey'||target.searchParams.get('FilterValue1')!==row.PublicationKey||[...target.searchParams].length!==2))throw Error('EXACT_PUBLICATION_NAVIGATION_REQUIRED');
  }
 }
}
export function difference(rows,existing,site) {
 checkRows(rows,site);
 if (new Set(existing.map(r=>r.RecordKey)).size!==existing.length) throw Error('AMBIGUOUS_NATIVE_KEYS');
 const index=new Map(existing.map(r=>[r.RecordKey,r]));
 // Validate the complete difference before creating the first item.
 const pending=[];
 for (const row of rows) {
  const old=index.get(row.RecordKey);
  if (!old) pending.push(row);
  else if (fields.some(k=>(old[k]??null)!==(row[k]??null))) throw Error('PRESERVE_CHANGED_NATIVE_RECORD');
 }
 return {expected:rows.length,pending,preserved:rows.length-pending.length};
}
export async function persist({rows,read,readOne,create,journal,site}) {
 const {pending,preserved}=difference(rows,await read(),site);
 await journal({phase:'difference-verified',expected:rows.length,pending:pending.map(r=>r.RecordKey),preserved});
 let created=0;
 for (const row of pending) {
  await journal({phase:'intent',key:row.RecordKey,hash:row.PayloadSHA256});
  await create(row); // No mutation retry. Uncertain effects require a new read/reconcile.
  const actual=(readOne?await readOne(row.RecordKey):await read()).filter(r=>r.RecordKey===row.RecordKey);
  if (actual.length!==1 || fields.some(k=>(actual[0][k]??null)!==(row[k]??null))) throw Error('NATIVE_READBACK_MISMATCH');
  await journal({phase:'verified',key:row.RecordKey,id:actual[0].Id,hash:row.PayloadSHA256});
  created++;
 }
 return {expected:rows.length,created,preserved:rows.length-pending.length};
}
