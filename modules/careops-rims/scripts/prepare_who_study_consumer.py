"""Annotate existing WHO discovery rows with exact, unconfirmed study targets.

No native I/O or canonical relationship mutation. SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json
import re
import zlib
from scripts.deploy_report_definition import fingerprint, parts
PATH='definition/tables/DiscoveryRecords.tmdl'
OLD='Assertions = Project(AssertionItems, "source-assertions", "SourceKey", {"Title","Source","ContextKind","__unknown__","SourceURL","__unknown__"}, "Candidate source assertion; not a confirmed identity or relationship"),'


def contract(rows):
    if not isinstance(rows,list) or not rows:
        raise ValueError('Explicit complete selected source crosswalk required')
    seen=set()
    for r in rows:
        if set(r)!={'source_key','target_source_key','target_payload_sha256','secondary_registration','canonical_admission','confirmed_relationship'}:
            raise ValueError('Exact source-registration contract fields required')
        ident=r['source_key'].removeprefix('who-ictrp:')
        ns='anzctr' if ident.startswith('ACTRN') else 'clinicaltrials.gov'
        if (not re.fullmatch(r'(?:ACTRN[0-9]{14}|NCT[0-9]{8})',ident)
                or r['source_key']!='who-ictrp:'+ident or r['target_source_key']!=ns+':'+ident
                or not re.fullmatch('[0-9a-f]{64}',r['target_payload_sha256'])
                or r['source_key'] in seen or r['canonical_admission'] is not False
                or r['confirmed_relationship'] is not False
                or r['secondary_registration'] is not None and not re.fullmatch(r'ISRCTN[0-9]{8}',r['secondary_registration'])):
            raise ValueError('Exact unique unconfirmed registration identity required')
        seen.add(r['source_key'])
    return sorted(rows,key=lambda r:r['source_key'])


def prepare(model,rows,*,expected_sha256):
    if fingerprint(model)!=expected_sha256:raise ValueError('Exact complete model preimage required')
    rows=contract(rows);old=parts(model);text=old[PATH].decode()
    if text.count(OLD)!=1 or 'WHOStudyTargetContract=' in text:
        raise ValueError('Reconcile existing WHO consumer before editing')
    if 'definition/tables/Study register.tmdl' not in old:
        raise ValueError('Existing typed study register required')
    raw=json.dumps(rows,separators=(',',':'),ensure_ascii=False).encode();c=zlib.compressobj(wbits=-15);encoded=base64.b64encode(c.compress(raw)+c.flush()).decode()
    replacement='''WHOStudyTargetContract=Json.Document(Binary.Decompress(Binary.FromText("PAYLOAD",BinaryEncoding.Base64),Compression.Deflate)),
AssertionsBase = BASE
WHOStudyTargetRows=Table.Buffer(Table.SelectColumns(#"Study register",{"SourceKey","SourcePayloadSHA256"})),
WHOStudySourceKeys=List.Select(AssertionsBase[RecordKey],each List.Contains(List.Transform(WHOStudyTargetContract,each _[source_key]),_)),
WHOStudyContractPresent=List.Count(WHOStudySourceKeys)=List.Count(WHOStudyTargetContract) and List.Count(List.Distinct(WHOStudySourceKeys))=List.Count(WHOStudySourceKeys),
WHOStudyAnnotated=Table.AddColumn(AssertionsBase,"__WHOStudyVerification",(R)=>
    let Matches=List.Select(WHOStudyTargetContract,each _[source_key]=R[RecordKey]),C=if List.Count(Matches)=1 then Matches{0} else null,
        Targets=if C=null then null else Table.SelectRows(WHOStudyTargetRows,each [SourceKey]=C[target_source_key])
    in if not WHOStudyContractPresent then error "Selected WHO source generation missing or duplicated"
       else if C=null then R[Verification]
       else if Table.RowCount(Targets)<>1 then error "Exact WHO target missing or duplicated"
       else if Targets{0}[SourcePayloadSHA256]<>C[target_payload_sha256] then error "WHO target payload changed; reconcile source generation"
       else "Exact retained registration target: " & C[target_source_key] &
            (if C[secondary_registration]=null then "" else "; corroborated source registration: " & C[secondary_registration]) &
            "; source identifier and payload verified; no canonical study merge or confirmed business relationship",type text),
Assertions=Table.RenameColumns(Table.RemoveColumns(WHOStudyAnnotated,{"Verification"}),{{"__WHOStudyVerification","Verification"}}),'''.replace('PAYLOAD',encoded).replace('BASE',OLD.removeprefix('Assertions = '))
    line=text[text.rfind('\n',0,text.index(OLD))+1:text.index(OLD)]
    if line.strip():raise ValueError('Standalone M expression required')
    replacement=replacement.replace('\n','\n'+line)
    candidate=copy.deepcopy(model)
    for p in candidate['definition']['parts']:
        if p['path']==PATH:p['payload']=base64.b64encode(text.replace(OLD,replacement,1).encode()).decode()
    if any(parts(candidate)[p]!=v for p,v in old.items() if p!=PATH):raise ValueError('Unrelated model part changed')
    return {'candidate':candidate,'recovery':model,'changed_paths':[PATH],
            'source_registration_targets':len(rows),'confirmed_relationships_created':0,'native_verified':False}
