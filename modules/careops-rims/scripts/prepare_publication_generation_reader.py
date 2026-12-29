"""Promote frozen collector inputs into the existing retained source readers.

No acquisition, canonical registry writes, refresh or schedule changes.
SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import hashlib
import json
import re
import zlib
from defusedxml import ElementTree as ET

from scripts.capture_report_bound_source_union import project_current_pubmed_efetch
from scripts.publication_xml_metadata import article_metadata
from scripts.prepare_record_discovery import literal
from scripts.deploy_report_definition import fingerprint


def packed(value):
    raw = json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()
    text = base64.b64encode(zlib.compress(raw)[2:-4]).decode()
    chunks = ','.join(literal(text[i:i+16000]) for i in range(0, len(text), 16000))
    return 'Json.Document(Binary.Decompress(Binary.FromText(Text.Combine({' + chunks + '}),BinaryEncoding.Base64),Compression.Deflate))'


def pubmed(manifest, files):
    """Validate the complete frozen hedge and retain every XML element."""
    if (manifest.get('format') != 'rims-pubmed-full-hedge-commit-v1'
            or manifest.get('complete') is not True or manifest.get('source') != 'pubmed'):
        raise ValueError('Complete PubMed collector manifest required')
    expected = manifest['pmids']
    if (not expected or any(not isinstance(k,str) or not re.fullmatch(r'[1-9][0-9]*',k) for k in expected)
            or len(expected) != len(set(expected)) or len(expected) != manifest['count']
            or manifest.get('archive_folder') != '/Documents/CHHHS Research System - DEV/01 Source archive/pubmed-acquisition-'+manifest.get('run','')
            or any(not re.fullmatch(r'pmid-[1-9][0-9]*\.xml',f['file']) for f in manifest['files'])):
        raise ValueError('PubMed manifest membership differs')
    if set(files) != {f['file'] for f in manifest['files']}:
        raise ValueError('Exact full XML inventory required')
    rows, metadata, hashes = [], [], {}
    for entry in manifest['files']:
        name = entry['file']; raw = files[name]
        if b'<!ENTITY' in raw.upper():
            raise ValueError('XML entity declarations are unsupported')
        projected = project_current_pubmed_efetch(raw)
        if set(projected) != set(entry['ids']) or len(projected) != len(entry['ids']):
            raise ValueError('XML page membership differs')
        hashes[name] = hashlib.sha256(raw).hexdigest()
        for article in ET.fromstring(raw):
            key = article.findtext('MedlineCitation/PMID')
            fields = dict(projected[key], PMID=key, PubMedURL=f'https://pubmed.ncbi.nlm.nih.gov/{key}/')
            doi = sorted({''.join(n.itertext()).strip().lower() for n in article.findall('PubmedData/ArticleIdList/ArticleId') if n.get('IdType') == 'doi' and ''.join(n.itertext()).strip()})
            fields['DOI'] = doi[0] if len(doi) == 1 else None
            fields['DOIValuesJSON'] = json.dumps(doi, separators=(',', ':'))
            fields['SourceFile'] = name
            rows.append(fields)
            metadata.append(dict(Source='PubMed', SourceID=key, MetadataJSON=article_metadata(article)['MetadataJSON']))
    keys = [r['PMID'] for r in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(expected):
        raise ValueError('Full PubMed generation membership differs')
    return dict(rows=rows, metadata=metadata, file_sha256=hashes)


def prepare(model, *, expected_sha256, pubmed_manifest, xml_files, prior_pubmed, dora_manifest, site):
    if fingerprint(model) != expected_sha256:
        raise ValueError('Exact native model preimage required')
    if (dora_manifest.get('format') != 'rims-dora-publication-raw-commit-v1'
            or dora_manifest.get('complete') is not True or dora_manifest.get('source') != 'dora'
            or dora_manifest['count'] != len(dora_manifest['keys'])
            or len(set(dora_manifest['keys'])) != dora_manifest['count']
            or len(dora_manifest['record_files']) != dora_manifest['count']
            or {f['key'] for f in dora_manifest['record_files']} != set(dora_manifest['keys'])
            or dora_manifest.get('archive_folder') != '/Documents/CHHHS Research System - DEV/01 Source archive/dora-publications-'+dora_manifest.get('run','')
            or any(not isinstance(k,str) or not re.fullmatch(r'[1-9][0-9]*',k) for k in dora_manifest['keys'])
            or any(f.get('saved_readback_equal') is not True or f['name'] != 'handle-1-'+f['key']+'.html' for f in dora_manifest['record_files'])):
        raise ValueError('Complete saved DoRA full-HTML generation required')
    from urllib.parse import urlsplit
    u = urlsplit(site)
    if u.scheme != 'https' or u.query or u.fragment or u.username or not u.path.startswith('/personal/'):
        raise ValueError('Exact existing personal SharePoint site required')
    snapshot = pubmed(pubmed_manifest, xml_files)
    prior = [{re.sub(r'^RetainedPubMedPublications\[([^]]+)\]$', r'\1', k): v for k,v in row.items()} for row in prior_pubmed]
    if len({r['PMID'] for r in prior}) != len(prior):
        raise ValueError('Duplicate retained source preimage')
    result = copy.deepcopy(model)
    parts = {p['path']: p for p in result['definition']['parts']}
    expression_path = 'definition/expressions.tmdl'
    expressions = base64.b64decode(parts[expression_path]['payload']).decode()
    if 'SharePoint.Contents('+literal(site) not in expressions:
        raise ValueError('Preserve the existing native archive site binding')
    start = expressions.index('expression RetainedPubMedFullMetadata =')
    end = expressions.index('\nexpression ', start+1)
    # This changes only the source reader. Canonical identities/review/metadata
    # and the independently accepted relationship generation remain untouched.
    raw_reader = '''let
    Root=SharePoint.Contents(SITE,[ApiVersion=15]),
    Folder=List.Accumulate(FOLDERS,Root,(T,N)=>let X=Table.SelectRows(T,each [Name]=N) in if Table.RowCount(X)=1 and Value.Is(X{0}[Content],type table) then X{0}[Content] else error "Missing or duplicate frozen PubMed archive folder"),
    Read=(N as text) as binary=>let X=Table.SelectRows(Folder,each [Name]=N) in if Table.RowCount(X)=1 then Binary.Buffer(X{0}[Content]) else error "Missing or duplicate PubMed source file",
    Expected=MANIFEST,
    Manifest=if Json.Document(Read("manifest.json"))=Expected then Expected else error "Frozen PubMed manifest drift",
    History=List.Combine(List.Transform(Manifest[files],(F)=>let
        Document=Xml.Document(Read(F[file])),
        Roots=Table.SelectRows(Document,each [Name]="PubmedArticleSet"),
        Articles=if Table.RowCount(Roots)=1 then Roots{0}[Value] else error "PubMed root differs",
        Rows=List.Transform(Table.ToRecords(Articles),(A)=>let
            V=if A[Name]="PubmedArticle" then A[Value] else error "Unsupported PubMed article shape",
            Citation=Table.SelectRows(V,each [Name]="MedlineCitation"),
            IDs=if Table.RowCount(Citation)=1 then Table.SelectRows(Citation{0}[Value],each [Name]="PMID") else error "PubMed citation identity differs",
            ID=if Table.RowCount(IDs)=1 then Text.From(IDs{0}[Value]) else error "PubMed PMID differs"
            in [Source="PubMed",SourceID=ID,MetadataJSON=Text.FromBinary(Json.FromValue(V),TextEncoding.Utf8)]),
        Checked=if List.Sort(List.Transform(Rows,each [SourceID]))=List.Sort(F[ids]) then Rows else error "PubMed source page membership differs"
        in Checked)),
    Result=fnParseRetainedPubMedMetadata(Table.FromRecords(History))
in Result'''
    pm_folders=['Documents']+pubmed_manifest['archive_folder'].split('/Documents/',1)[1].split('/')
    raw_reader=raw_reader.replace('SITE',literal(site)).replace('FOLDERS','{'+','.join(literal(v) for v in pm_folders)+'}').replace('MANIFEST',packed(pubmed_manifest))
    replacement = 'expression RetainedPubMedFullMetadata =\n'+'\n'.join('\t\t'+line for line in raw_reader.splitlines())+'\n'
    expressions = expressions[:start] + replacement + expressions[end:]
    parts[expression_path]['payload'] = base64.b64encode(expressions.encode()).decode()
    pm = '''let
    Prior=Table.FromRecords(PRIOR), Current=Table.FromRecords(CURRENT),
    Full=Table.Buffer(RetainedPubMedFullMetadata),
    Expected=KEYS,
    Joined=Table.NestedJoin(Current,{"PMID"},Full,{"PMID"},"Full",JoinKind.LeftOuter),
    Verified=if Table.RowCount(Joined)=List.Count(Expected) and List.Sort(Joined[PMID])=List.Sort(Expected) and List.AllTrue(List.Transform(Joined[Full],each Table.RowCount(_)=1)) then Joined else error "PubMed typed generation membership differs",
    Records=List.Transform(Table.ToRecords(Verified),(R)=>let
        Old=Table.SelectRows(Prior,each [PMID]=R[PMID]),
        F=R[Full]{0}, P=fnParsePubDate(F[IssueDateRaw]), D=if P[Date]<>null and Date.Year(P[Date])>=1900 then P[Date] else null,
        Context=if Table.RowCount(Old)=1 then Old{0} else [PublicationClass="Unclassified",IsClinicalTrial=null,IsEvidenceSynthesis=null,MatchedFacilities=null,AttributionStatus="Needs Review",PublicationNotice=null,FacilityMatchCount=0,RefreshedAtUTC=null],
        Values=[PMID=R[PMID],Title=F[FullTitle],Journal=F[FullJournal],Authors=F[FullAuthors],DOI=R[DOI],PubMedURL=R[PubMedURL],PublicationDate=D,PublicationDateRaw=F[IssueDateRaw],PublicationDatePrecision=if P[Date]<>null and D=null then "outside-model-range" else P[Precision],PublicationMonth=if D<>null and List.Contains({"day","month"},P[Precision]) then Date.ToText(D,"yyyy-MM") else null,PublicationYear=P[Year],OnlineDate=if R[OnlineDateRaw]="" then null else Date.FromText(R[OnlineDateRaw]),OnlineDateRaw=R[OnlineDateRaw],AuthorCount=F[FullAuthorCount],PublicationTypes=F[FullPublicationTypes],AttributionEvidence="Frozen collector XML; complete author-level statements retained; attribution and canonical metadata are not overwritten.",Abstract=F[FullAbstract]]
        in Record.Combine({Context,Values})),
    Result=Table.FromRecords(Records,COLUMNS,MissingField.UseNull),
    Typed=Table.TransformColumnTypes(Result,TYPES,"en-US")
in Typed'''
    context_fields={'PMID','PublicationClass','IsClinicalTrial','IsEvidenceSynthesis','MatchedFacilities','AttributionStatus','PublicationNotice','FacilityMatchCount','RefreshedAtUTC'}
    prior=[{k:v for k,v in row.items() if k in context_fields} for row in prior]
    current=[{k:v for k,v in row.items() if k in {'PMID','DOI','PubMedURL','OnlineDateRaw'}} for row in snapshot['rows']]
    pm = pm.replace('PRIOR',packed(prior)).replace('CURRENT',packed(current)).replace('KEYS',packed(pubmed_manifest['pmids']))
    path = 'definition/tables/RetainedPubMedPublications.tmdl'
    text = base64.b64decode(parts[path]['payload']).decode()
    cols = re.findall(r'^\tcolumn ([^\n]+)\n\t\tdataType: (\w+)',text,re.M)
    types = {'string':'type text','dateTime':'type datetime','int64':'Int64.Type','boolean':'type logical','double':'type number'}
    pm=pm.replace('COLUMNS','{'+','.join(literal(c) for c,t in cols)+'}').replace('TYPES','{'+','.join('{'+literal(c)+','+types[t]+'}' for c,t in cols)+'}')
    dora = '''let
    Root=SharePoint.Contents(SITE,[ApiVersion=15]),
    Folder=List.Accumulate(FOLDERS,Root,(T,N)=>let X=Table.SelectRows(T,each [Name]=N) in if Table.RowCount(X)=1 and Value.Is(X{0}[Content],type table) then X{0}[Content] else error "Missing or duplicate frozen DoRA archive folder"),
    Read=(N as text) as binary=>let X=Table.SelectRows(Folder,each [Name]=N) in if Table.RowCount(X)=1 then Binary.Buffer(X{0}[Content]) else error "Missing or duplicate DoRA source file",
    Expected=MANIFEST,
    Manifest=Json.Document(Read("manifest.json")),
    Bound=if Manifest=Expected then Manifest else error "Frozen DoRA manifest drift",
    Records=List.Transform(Bound[record_files],(F)=>let
        HTML=Text.FromBinary(Read(F[name]),TextEncoding.Utf8),
        Fields0=Html.Table(HTML,{{"Field","td:nth-child(1)"},{"Value","td:nth-child(2)"},{"Language","td:nth-child(3)"}},[RowSelector="table.itemDisplayTable tr"]),
        Fields=Table.SelectRows(Fields0,each [Field]<>null and Text.StartsWith([Field],"dc.")),
        URI=Table.SelectRows(Fields,each [Field]="dc.identifier.uri"), Title=Table.SelectRows(Fields,each [Field]="dc.title"),
        URL="https://dora.health.qld.gov.au/qldresearchjspui/handle/1/"&F[key],
        Valid=List.Count(Text.Split(HTML,"itemDisplayTable"))=2 and Table.RowCount(URI)=1 and List.Contains({URL,Text.Replace(URL,"https://","http://")},URI{0}[Value]) and Table.RowCount(Title)=1 and Text.Trim(Title{0}[Value])<>"",
        Metadata=if Valid then Text.FromBinary(Json.FromValue(Table.ToRecords(Fields)),TextEncoding.Utf8) else error "DoRA full metadata identity/title differs"
        in [Source="DORA",SourceID="DORA:"&URL,MetadataJSON=Metadata]),
    History=Table.FromRecords(Records),
    Parsed=fnParseRetainedDoraMetadata(History),
    Result=if Table.RowCount(Parsed)=Bound[count] and List.Sort(Parsed[DORAKey])=List.Sort(List.Transform(Bound[keys],each "DORA:https://dora.health.qld.gov.au/qldresearchjspui/handle/1/"&_)) then Parsed else error "DoRA typed generation membership differs"
in Result'''
    folders=['Documents']+dora_manifest['archive_folder'].split('/Documents/',1)[1].split('/')
    dora=dora.replace('SITE',literal(site)).replace('FOLDERS','{'+','.join(literal(v) for v in folders)+'}').replace('MANIFEST',packed(dora_manifest))
    for path,source in [('definition/tables/RetainedPubMedPublications.tmdl',pm),('definition/tables/RetainedDoraPublications.tmdl',dora)]:
        text=base64.b64decode(parts[path]['payload']).decode(); marker='\t\tsource ='; index=text.index(marker,text.index('partition '))
        parts[path]['payload']=base64.b64encode((text[:index]+marker+'\n'+'\n'.join('\t\t\t'+line for line in source.splitlines())+'\n').encode()).decode()
    return result,dict(pubmed_count=len(snapshot['rows']),dora_count=dora_manifest['count'],pubmed_file_sha256=snapshot['file_sha256'],changed_parts=[expression_path,'definition/tables/RetainedPubMedPublications.tmdl','definition/tables/RetainedDoraPublications.tmdl'],canonical_metadata_overwrite=False,relationship_generation_changed=False)


def append_registered_pubmed(model, *, expected_sha256, publications, pmids, registry, promoted_pubmed):
    """Append only exact already-registered PMIDs, freezing existing source fields.

    The existing registry enrichment/crosswalk remains intact. No new alias,
    DOI deduplication, removal, metadata overwrite or relationship admission.
    """
    if fingerprint(model) != expected_sha256:
        raise ValueError('Exact saved model preimage required')
    if (not publications or not pmids or len(set(pmids)) != len(pmids)
            or any(not isinstance(p,str) or not re.fullmatch(r'[1-9][0-9]*',p) for p in pmids)):
        raise ValueError('Explicit existing bibliography and unique PMID additions required')
    rows = [{re.sub(r'^Publication\[([^]]+)\]$',r'\1',k):v for k,v in r.items()} for r in publications]
    old_keys = [r['CanonicalKey'] for r in rows]
    if len(set(old_keys)) != len(rows) or any('PMID:'+p in old_keys for p in pmids):
        raise ValueError('Duplicate or existing canonical identity in append packet')
    for pmid in pmids:
        matches = [r for r in registry if r.get('field_10') == pmid or r.get('field_1') == 'pubmed:'+pmid or r.get('field_2') == 'PMID:'+pmid]
        if (len(matches) != 1 or matches[0].get('field_10') != pmid
                or matches[0].get('field_1') != 'pubmed:'+pmid or matches[0].get('field_2') != 'PMID:'+pmid):
            raise ValueError('Exact unique already-registered PMID binding required')
    source = [{re.sub(r'^RetainedPubMedPublications\[([^]]+)\]$',r'\1',k):v for k,v in r.items()} for r in promoted_pubmed]
    if len({r['PMID'] for r in source}) != len(source):
        raise ValueError('Unique promoted source PMID rows required')
    selected = []
    for pmid in pmids:
        matches = [r for r in source if r['PMID']==pmid]
        if len(matches)!=1:
            raise ValueError('Every appended PMID must exist in the verified typed source')
        record = dict(matches[0],CanonicalKey='PMID:'+pmid,SourceSet='PubMed',DORAURL=None,CHHHSAffiliatedAuthors=None,DedupMethod='Exact registered PMID; no inferred cross-source merge')
        selected.append(record)
    result = copy.deepcopy(model)
    parts = {p['path']:p for p in result['definition']['parts']}
    expressions = base64.b64decode(parts['definition/expressions.tmdl']['payload']).decode()
    canonical = expressions.split('expression CanonicalPublications =',1)[1].split('],',1)[0]
    schema = re.findall(r'^\s+(\w+) = nullable (text|date|datetime|number|logical)',canonical,re.M)
    if not schema or {n for n,t in schema} - set(rows[0]):
        raise ValueError('Complete canonical source-field preimage required')
    frozen = [{n:r[n] for n,t in schema} for r in rows]
    selected = [{n:r.get(n) for n,t in schema} for r in selected]
    names = '{'+','.join(literal(n) for n,t in schema)+'}'
    additions = ['PMID:'+p for p in pmids]
    path = 'definition/tables/Publication.tmdl'
    text = base64.b64decode(parts[path]['payload']).decode()
    old_line = 'Canonical = Table.Buffer(CanonicalPublications[Publications]),'
    if text.count(old_line) != 1:
        raise ValueError('Expected guarded existing canonical projection required')
    indent = next(line[:len(line)-len(line.lstrip())] for line in text.splitlines() if old_line in line)
    replacement = '''Prior0=Table.FromRecords(FROZEN,COLUMNS,MissingField.Error),
NewKeys=NEWKEYS,
Additions=Table.FromRecords(NEWROWS,COLUMNS,MissingField.Error),
CheckedAdditions=if List.Sort(Additions[CanonicalKey])=List.Sort(NewKeys) then Additions else error "Selected new PMID canonical generation differs",
Combined=Table.Combine({Prior0,CheckedAdditions}),
Canonical=Table.Buffer(Table.TransformColumns(Combined,{{"PublicationDate",each if _=null then null else Date.From(DateTime.FromText(_,"en-US")),type nullable date},{"OnlineDate",each if _=null then null else Date.From(DateTime.FromText(_,"en-US")),type nullable date},{"RefreshedAtUTC",each if _=null then null else DateTime.FromText(_,"en-US"),type nullable datetime}})),'''
    replacement=replacement.replace('FROZEN',packed(frozen)).replace('COLUMNS',names).replace('NEWKEYS',packed(additions)).replace('NEWROWS',packed(selected))
    text=text.replace(old_line,('\n'+indent).join(replacement.splitlines()))
    text,n=re.subn(r'ExpectedKeys = \{[^\n]+', 'ExpectedKeys = {'+','.join(literal(k) for k in sorted(old_keys+additions))+'},',text,count=1)
    if n != 1:
        raise ValueError('Existing explicit membership guard required')
    parts[path]['payload']=base64.b64encode(text.encode()).decode()
    return result,dict(existing_count=len(rows),appended_count=len(pmids),expected_count=len(rows)+len(pmids),appended_keys=additions,existing_source_fields_preserved=True,existing_metadata_overwrite=False,registry_writes=0)


_AUDIT_TABLE_TMDL = """table PublicationMembershipAudit
\tlineageTag: 8c8d4a7a-5d2c-4f2c-9a0b-3c8e7f1b4e21

\tmeasure 'Unmatched Canonical Publications' = COUNTROWS(FILTER(PublicationMembershipAudit, PublicationMembershipAudit[MembershipStatus] = "Unmatched in Publication Registry"))
\t\tformatString: #,0
\t\tlineageTag: 4e1c2b3a-7f8e-4d9c-a1b2-5c6d7e8f9a01

\tcolumn CanonicalKey
\t\tdataType: string
\t\tlineageTag: 1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d
\t\tsummarizeBy: none
\t\tisNameInferred
\t\tsourceColumn: Publication[CanonicalKey]

\tcolumn SourceSet
\t\tdataType: string
\t\tlineageTag: 2b3c4d5e-6f7a-4b8c-9d0e-1f2a3b4c5d6e
\t\tsummarizeBy: none
\t\tisNameInferred
\t\tsourceColumn: Publication[SourceSet]

\tcolumn MembershipStatus
\t\tdataType: string
\t\tlineageTag: 3c4d5e6f-7a8b-4c9d-0e1f-2a3b4c5d6e7f
\t\tsummarizeBy: none
\t\tisNameInferred
\t\tsourceColumn: [MembershipStatus]

\tpartition PublicationMembershipAudit = calculated
\t\tmode: import
\t\tsource =
\t\t\tSELECTCOLUMNS(
\t\t\t    Publication,
\t\t\t    "CanonicalKey", Publication[CanonicalKey],
\t\t\t    "SourceSet", Publication[SourceSet],
\t\t\t    "MembershipStatus", IF(ISBLANK(Publication[RegisterSourceKey]), "Unmatched in Publication Registry", "Matched in Publication Registry")
\t\t\t)
"""


def unfreeze_publication_membership(model, *, expected_sha256):
    """Remove the hardcoded ExpectedKeys freeze gate while preserving duplicate-identity guards."""
    if fingerprint(model) != expected_sha256:
        raise ValueError('Exact saved model preimage required')
    result = copy.deepcopy(model)
    parts_list = result.get('definition', {}).get('parts', [])
    parts = {p.get('path'): p for p in parts_list}
    pub_path = 'definition/tables/Publication.tmdl'
    if pub_path not in parts:
        raise ValueError('Publication.tmdl required in model preimage')
    pub_text = base64.b64decode(parts[pub_path]['payload']).decode()

    freeze_pattern = re.compile(
        r'([ \t]*)ExpectedKeys = \{([^}]*)\},\s*\n'
        r'[ \t]*ActualKeys = Canonical\[CanonicalKey\],\s*\n'
        r'[ \t]*Frozen = if .*?else error "Canonical membership changed; reconcile source generation before enrichment\.",',
        re.S,
    )
    match = freeze_pattern.search(pub_text)
    if not match:
        raise ValueError('Expected static ExpectedKeys membership freeze guard')
    indent = match.group(1)
    removed_count = len(re.findall(r'"[^"]+"', match.group(2)))
    replacement = (
        f'{indent}ActualKeys = Canonical[CanonicalKey],\n'
        f'{indent}Frozen = if List.Count(List.Distinct(ActualKeys)) = List.Count(ActualKeys) then Canonical\n'
        f'{indent}    else error "Duplicate canonical publication identity in source generation.",'
    )
    pub_text = pub_text[:match.start()] + replacement + pub_text[match.end():]

    strict_relaxed = False
    exact_universe_re = re.compile(
        r'([ \t]*)ExactUniverse = Table\.RowCount\(Matched\) = List\.Count\(CanonicalKeys\)\s*\n'
        r'[ \t]*and List\.Count\(List\.Distinct\(Matched\[TypedKey\]\)\) = List\.Count\(CanonicalKeys\),',
    )
    eu_match = exact_universe_re.search(pub_text)
    err_target = 'else if not ExactUniverse then error "Incomplete or ambiguous canonical analytics crosswalk."'
    if eu_match and err_target in pub_text:
        eu_indent = eu_match.group(1)
        pub_text = (
            pub_text[:eu_match.start()]
            + f'{eu_indent}UniqueMatchedKeys = List.Count(List.Distinct(Matched[TypedKey])) = Table.RowCount(Matched),'
            + pub_text[eu_match.end():]
        )
        pub_text = pub_text.replace(
            err_target,
            'else if not UniqueMatchedKeys then error "Ambiguous canonical analytics crosswalk."',
            1,
        )
        pub_text = pub_text.replace(
            'CanonicalRows = Table.RowCount(Rows),',
            'CanonicalRows = Table.RowCount(Rows),\n                UnmatchedCanonicalRows = List.Count(CanonicalKeys) - Table.RowCount(Rows),',
            1,
        )
        strict_relaxed = True

    parts[pub_path]['payload'] = base64.b64encode(pub_text.encode()).decode()
    changed_parts = [pub_path]

    audit_path = 'definition/tables/PublicationMembershipAudit.tmdl'
    audit_part = {
        'path': audit_path,
        'payload': base64.b64encode(_AUDIT_TABLE_TMDL.encode()).decode(),
        'payloadType': 'InlineBase64',
    }
    if audit_path in parts:
        parts[audit_path]['payload'] = audit_part['payload']
    else:
        parts_list.append(audit_part)
    changed_parts.append(audit_path)

    model_path = 'definition/model.tmdl'
    if model_path in parts:
        model_text = base64.b64decode(parts[model_path]['payload']).decode()
        if not re.search(r'(?m)^ref table PublicationMembershipAudit$', model_text):
            decls = list(re.finditer(r'(?m)^ref table .+$', model_text))
            if decls:
                pos = decls[-1].end()
                model_text = model_text[:pos] + '\nref table PublicationMembershipAudit' + model_text[pos:]
            else:
                model_text = model_text.rstrip() + '\nref table PublicationMembershipAudit\n'
            parts[model_path]['payload'] = base64.b64encode(model_text.encode()).decode()
            changed_parts.append(model_path)

    return result, {
        'removed_expected_keys_count': removed_count,
        'strict_exact_universe_relaxed': strict_relaxed,
        'duplicate_guard_preserved': True,
        'audit_table': 'PublicationMembershipAudit',
        'changed_parts': changed_parts,
        'native_acceptance': False,
    }
