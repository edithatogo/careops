"""Provider-native metadata parsers. Fields not deposited remain missing.

These functions consume an already retrieved public response. They neither
search all literature nor decide that a work belongs to an institution.
Abstracts/full text and private ORCID record fields are deliberately omitted.
"""
from __future__ import annotations
import json, re, calendar
from xml.etree import ElementTree as ET
from xml.parsers import expat
from . import model
from .transport import safe_url

TYPE_MAP={'journal-article':'article','proceedings-article':'conference-paper','Dataset':'dataset',
          'Software':'software','Text':'text','Collection':'collection'}

def _ids(obj,**values):
    for key,val in values.items():
        v=model.identifier(key,val)
        if v is not None:obj['identifiers'][key]=v

def _date(o,value,role='publication'):
    if value is not None and value!='':
        d=model.date_item(value,role)
        if d and d not in o['dates']:o['dates'].append(d)

def _metric(o,name,value,definition):
    if value is not None:
        if isinstance(value,bool):raise ValueError('boolean supplied to numerical metric')
        try:value=float(value)
        except (ValueError,TypeError):raise ValueError('malformed metric '+name) from None
    o['metrics'].append({'name':name,'value':value,'definition':definition})

def _ref(o,scheme,value):
    v=model.identifier(scheme,value)
    if v:
        item={'scheme':scheme,'id':v}
        if item not in o['references']:o['references'].append(item)

def _author(orcid=None,affiliations=None,source_id=None,position=None):
    return {'orcid':model.identifier('orcid',orcid),'source_author_id':source_id,
            'position':position,'affiliations':affiliations or []}

def parse(provider: str, payload, observed_at: str, request_url: str) -> list[dict]:
    if provider not in PARSERS:raise ValueError('provider parser not implemented: '+provider)
    if isinstance(payload,bytes):
        raw=payload;data=payload.decode('utf-8') if provider=='pubmed' else json.loads(payload)
    elif isinstance(payload,str):
        raw=payload.encode();data=payload if provider=='pubmed' else json.loads(payload)
    else:raw=model.canonical_bytes(payload);data=payload
    if len(raw)>16_777_216:raise ValueError('source response exceeds maximum size')
    if isinstance(data,dict) and ('error' in data or 'errors' in data):raise ValueError('provider returned an error, not a record')
    def make(record_id,kind='work'):
        return model.observation(provider,record_id,observed_at,safe_url(request_url),raw,kind)
    results=PARSERS[provider](data,make)
    for r in results:model.validate(r)
    return results

def _openalex(p,make):
    rows=p.get('results',[p]);out=[]
    for r in rows:
        ident=model.identifier('openalex',r.get('id'))
        if not ident:raise ValueError('OpenAlex work ID missing')
        o=make(ident);_ids(o,openalex=ident,doi=r.get('doi'),pmid=(r.get('ids') or {}).get('pmid'),pmcid=(r.get('ids') or {}).get('pmcid'))
        o['title']=r.get('title') or r.get('display_name');o['work_type']=r.get('type')
        _date(o,r.get('publication_date') or r.get('publication_year'))
        for field,name in [('cited_by_count','citation_count'),('fwci','fwci')]:
            _metric(o,name,r.get(field),'OpenAlex '+field+' as observed; provider-normalised when applicable')
        pc=r.get('citation_normalized_percentile') or {}
        _metric(o,'citation_percentile',pc.get('value'),'OpenAlex citation_normalized_percentile value, 0–1')
        for a in r.get('authorships') or []:
            raw=a.get('raw_affiliation_strings') or ([a['raw_affiliation_string']] if a.get('raw_affiliation_string') else [])
            aff=[{'raw':x,'ror':None,'country_code':None} for x in raw]
            aff.extend({'raw':z.get('display_name'),'ror':model.identifier('ror',z.get('ror')),'country_code':z.get('country_code')} for z in a.get('institutions') or [])
            au=a.get('author') or {};o['authorships'].append(_author(au.get('orcid'),aff,au.get('id'),a.get('author_position')))
        for ref in r.get('referenced_works') or []:_ref(o,'openalex',ref)
        for t in r.get('topics') or ([r['primary_topic']] if r.get('primary_topic') else []):
            o['topics'].append({'id':t.get('id'),'label':t.get('display_name'),'taxonomy':'OpenAlex topics','taxonomy_version':'provider_snapshot'})
        out.append(o)
    return out

def _crossref(p,make):
    m=p.get('message',p);rows=m.get('items',[m]);out=[]
    for r in rows:
        doi=model.identifier('doi',r.get('DOI'))
        if not doi:raise ValueError('Crossref DOI missing')
        o=make(doi);_ids(o,doi=doi);o['title']=(r.get('title') or [None])[0];o['work_type']=TYPE_MAP.get(r.get('type'),r.get('type'))
        for key,role in [('published-print','print'),('published-online','online'),('published','publication'),('issued','publication')]:
            parts=(r.get(key) or {}).get('date-parts') or []
            if parts and parts[0]:_date(o,parts[0],role)
        for key,role in [('indexed','index'),('deposited','deposit'),('created','created')]:
            stamp=(r.get(key) or {}).get('date-time')
            if stamp:_date(o,stamp[:10],role)
        _metric(o,'citation_count',r.get('is-referenced-by-count'),'Crossref is-referenced-by-count; not additive with other providers')
        _metric(o,'reference_count',r.get('reference-count'),'Crossref deposited reference-count, not bibliography completeness')
        for a in r.get('author') or []:
            aff=[{'raw':z.get('name'),'ror':None,'country_code':None} for z in a.get('affiliation') or []]
            o['authorships'].append(_author(a.get('ORCID'),aff,position=a.get('sequence')))
        for ref in r.get('reference') or []:_ref(o,'doi',ref.get('DOI'))
        for relation,targets in (r.get('relation') or {}).items():
            for target in targets:
                doi=model.identifier('doi',target.get('id')) if target.get('id-type','').lower()=='doi' else None
                if doi:o['relations'].append({'relation':relation,'target_scheme':'doi','target_id':doi})
        for funder in r.get('funder') or []:
            for award in funder.get('award') or []:
                o['relations'].append({'relation':'funded_by','target_scheme':'award','target_id':str(award),'funder_doi':model.identifier('doi',funder.get('DOI'))})
        out.append(o)
    return out

def _pubmed_root(xml):
    """Read EFetch elements without loading its external DTD or declaring entities."""
    if not isinstance(xml, str):
        raise ValueError('PubMed input must be EFetch XML, not an ESummary substitute')
    tree = ET.TreeBuilder()
    parser = expat.ParserCreate(namespace_separator='}')
    parser.StartElementHandler = tree.start
    parser.EndElementHandler = tree.end
    parser.CharacterDataHandler = tree.data

    def reject_entities(*_):
        raise ValueError('PubMed XML entity declarations and external references are unsupported')

    parser.EntityDeclHandler = reject_entities
    parser.UnparsedEntityDeclHandler = reject_entities
    parser.ExternalEntityRefHandler = reject_entities
    parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    try:
        parser.Parse(xml, True)
    except expat.ExpatError as exc:
        raise ValueError('malformed PubMed XML response') from exc
    return tree.close()


def _pubmed(xml,make):
    root = _pubmed_root(xml)
    out=[]
    if root.tag not in {'PubmedArticleSet','PubmedArticle'}:raise ValueError('unexpected PubMed document root')
    records=[root] if root.tag=='PubmedArticle' else root.findall('PubmedArticle')
    for r in records:
        pmid=model.identifier('pmid',r.findtext('./MedlineCitation/PMID'))
        if not pmid:raise ValueError('PubMed PMID missing')
        o=make(pmid);_ids(o,pmid=pmid);o['work_type']='article'
        title=r.find('./MedlineCitation/Article/ArticleTitle');o['title']=''.join(title.itertext()) if title is not None else None
        for item in r.findall('./PubmedData/ArticleIdList/ArticleId'):
            k={'doi':'doi','pubmed':'pmid','pmc':'pmcid'}.get(item.get('IdType'))
            if k:_ids(o,**{k:item.text})
        pub=r.find('./MedlineCitation/Article/Journal/JournalIssue/PubDate')
        if pub is not None:
            yr=pub.findtext('Year')
            if yr:
                mo=pub.findtext('Month');day=pub.findtext('Day');parts=[int(yr)]
                if mo:
                    month=int(mo) if mo.isdigit() else {s.lower():i for i,s in enumerate(calendar.month_abbr) if s}.get(mo[:3].lower())
                    if month:parts.append(month)
                if day and len(parts)==2:parts.append(int(day))
                _date(o,parts)
            else:
                match=re.search(r'\b(1[89]\d{2}|20\d{2})\b',pub.findtext('MedlineDate',''))
                if match:_date(o,match.group())
        for date in r.findall('./MedlineCitation/Article/ArticleDate'):
            parts=[date.findtext(k) for k in ('Year','Month','Day')]
            if all(parts):_date(o,[int(x) for x in parts],'online')
        for a in r.findall('./MedlineCitation/Article/AuthorList/Author'):
            orcid=next((x.text for x in a.findall('Identifier') if x.get('Source','').lower()=='orcid'),None)
            aff=[{'raw':''.join(z.itertext()),'ror':None,'country_code':None} for z in a.findall('AffiliationInfo/Affiliation')]
            o['authorships'].append(_author(orcid,aff))
        for d in r.findall('./MedlineCitation/MeshHeadingList/MeshHeading/DescriptorName'):
            o['topics'].append({'id':d.get('UI'),'label':d.text,'taxonomy':'MeSH','taxonomy_version':'not_reported'})
        for g in r.findall('./MedlineCitation/Article/GrantList/Grant'):
            if g.findtext('GrantID'):o['relations'].append({'relation':'funded_by','target_scheme':'award','target_id':g.findtext('GrantID'),'agency':g.findtext('Agency')})
        for ref in r.findall('./PubmedData/ReferenceList/Reference/ArticleIdList/ArticleId'):
            ns={'doi':'doi','pubmed':'pmid'}.get(ref.get('IdType'))
            if ns:_ref(o,ns,ref.text)
        out.append(o)
    return out

def _europepmc(p,make):
    rows=(p.get('resultList') or {}).get('result',[p]);out=[]
    for r in rows:
        rid=r.get('id') or r.get('pmid')
        if not rid:raise ValueError('Europe PMC record ID missing')
        source=r.get('source','MED');o=make(source+':'+str(rid))
        _ids(o,doi=r.get('doi'),pmid=r.get('pmid') or (rid if source=='MED' else None),pmcid=r.get('pmcid'))
        o['title']=r.get('title');o['work_type']='preprint' if source=='PPR' else 'article'
        _date(o,r.get('firstPublicationDate') or r.get('pubYear'))
        _date(o,r.get('firstIndexDate'),'index')
        _metric(o,'citation_count',r.get('citedByCount'),'Europe PMC citedByCount, incomplete source citation graph')
        for a in (r.get('authorList') or {}).get('author',[]):
            aid=a.get('authorId') or {};orcid=aid.get('value') if aid.get('type','').lower()=='orcid' else None
            aff=[{'raw':z.get('affiliation'),'ror':None,'country_code':None} for z in (a.get('authorAffiliationDetailsList') or {}).get('authorAffiliation',[])]
            o['authorships'].append(_author(orcid,aff))
        for m in (r.get('meshHeadingList') or {}).get('meshHeading',[]):
            o['topics'].append({'id':None,'label':m.get('descriptorName'),'taxonomy':'MeSH','taxonomy_version':'not_reported'})
        out.append(o)
    return out

def _datacite(p,make):
    rows=p.get('data',p);rows=rows if isinstance(rows,list) else [rows];out=[]
    for item in rows:
        r=item.get('attributes',item);doi=model.identifier('doi',r.get('doi') or item.get('id'))
        if not doi:raise ValueError('DataCite DOI missing')
        o=make(doi);_ids(o,doi=doi);o['title']=next((t.get('title') for t in r.get('titles',[]) if t.get('title')),None)
        typ=(r.get('types') or {}).get('resourceTypeGeneral');o['work_type']=TYPE_MAP.get(typ,str(typ).lower() if typ else None)
        _date(o,r.get('publicationYear'))
        for a in r.get('creators') or []:
            orcid=next((n.get('nameIdentifier') for n in a.get('nameIdentifiers',[]) if n.get('nameIdentifierScheme','').lower()=='orcid'),None)
            aff=[{'raw':z if isinstance(z,str) else z.get('name'),'ror':None,'country_code':None} for z in a.get('affiliation') or []]
            o['authorships'].append(_author(orcid,aff))
        for rr in r.get('relatedIdentifiers') or []:
            if rr.get('relatedIdentifierType','').upper()=='DOI':
                target=model.identifier('doi',rr.get('relatedIdentifier'))
                if target:o['relations'].append({'relation':rr.get('relationType'),'target_scheme':'doi','target_id':target})
        out.append(o)
    return out

def _orcid(p,make):
    oid=model.identifier('orcid',(p.get('orcid-identifier') or {}).get('path'))
    if not oid:raise ValueError('ORCID public record required; a search hit is not a person profile')
    o=make(oid,'person');_ids(o,orcid=oid)
    for group in ((p.get('activities-summary') or {}).get('employments') or {}).get('affiliation-group',[]):
        for item in group.get('summaries',[]):
            r=item.get('employment-summary') or {};org=r.get('organization') or {};dis=org.get('disambiguated-organization') or {}
            o['authorships'].append(_author(oid,[{'raw':org.get('name'),'ror':model.identifier('ror',dis.get('disambiguated-organization-identifier')) if dis.get('disambiguation-source')=='ROR' else None,'country_code':(org.get('address') or {}).get('country')}]))
    return [o]

def _ror(p,make):
    rows=p.get('items',[p]);out=[]
    for r in rows:
        rid=model.identifier('ror',r.get('id'))
        if not rid:raise ValueError('ROR identifier missing')
        o=make(rid,'organisation');_ids(o,ror=rid)
        o['title']=next((n.get('value') for n in r.get('names',[]) if 'ror_display' in n.get('types',[])),None) or r.get('name')
        out.append(o)
    return out

def _icite(p,make):
    rows=p.get('data',[p]);out=[]
    for r in rows:
        pmid=model.identifier('pmid',r.get('pmid'))
        if not pmid:raise ValueError('iCite PMID missing')
        o=make(pmid);_ids(o,pmid=pmid,doi=r.get('doi'));o['title']=r.get('title');_date(o,r.get('year'))
        for field,name,definition in [('relative_citation_ratio','rcr','iCite field/year normalised to NIH-funded median reference'),('apt','apt','iCite approximate potential for later clinical citation; NOT clinical benefit'),('citation_count','citation_count','iCite observed citation count')]:
            _metric(o,name,r.get(field),definition)
        for v in r.get('references') or []:_ref(o,'pmid',v)
        for v in r.get('cited_by_clin') or []:
            pid=model.identifier('pmid',v)
            if pid:o['relations'].append({'relation':'cited_by_clinical_document','target_scheme':'pmid','target_id':pid})
        out.append(o)
    return out

def _unpaywall(r,make):
    doi=model.identifier('doi',r.get('doi'))
    if not doi:raise ValueError('Unpaywall DOI missing')
    o=make(doi);_ids(o,doi=doi);o['title']=r.get('title');_date(o,r.get('published_date') or r.get('year'))
    value=1 if r.get('is_oa') is True else 0 if r.get('is_oa') is False else None
    _metric(o,'open_access',value,'Unpaywall is_oa at observation time, not article reuse licence')
    return [o]

def _s2(p,make):
    rows=p.get('data',[p]);out=[]
    for r in rows:
        pid=model.identifier('s2',r.get('paperId'))
        if not pid:raise ValueError('Semantic Scholar paper ID missing')
        ext=r.get('externalIds') or {};o=make(pid);_ids(o,s2=pid,doi=ext.get('DOI'),pmid=ext.get('PubMed'));o['title']=r.get('title');_date(o,r.get('publicationDate') or r.get('year'))
        _metric(o,'citation_count',r.get('citationCount'),'Semantic Scholar citationCount')
        _metric(o,'reference_count',r.get('referenceCount'),'Semantic Scholar referenceCount')
        for ref in r.get('references') or []:
            ext=ref.get('externalIds') or {}
            if ext.get('DOI'):_ref(o,'doi',ext['DOI'])
            elif ref.get('paperId'):_ref(o,'s2',ref['paperId'])
        out.append(o)
    return out


def _dimensions_metrics(p,make):
    """October 2026 public GET metrics endpoint; not the licensed Analytics API."""
    if not isinstance(p,dict):raise ValueError('Dimensions Metrics response must be an object')
    required={'doi','times_cited','recent_citations','relative_citation_ratio','field_citation_ratio','license'}
    if not required.issubset(p) or not isinstance(p['license'],str) or not p['license'].strip():
        raise ValueError('Dimensions Metrics completeness/licence fields required')
    doi=model.identifier('doi',p['doi'])
    if not doi:raise ValueError('Dimensions Metrics canonical DOI required')
    for field in ('times_cited','recent_citations'):
        if type(p[field])!=int or p[field]<0:raise ValueError('Dimensions Metrics observed counts must be nonnegative integers')
    o=make(doi);_ids(o,doi=doi)
    o['rights']['metadata_redistribution']='restricted'
    for field,name,definition in (
        ('times_cited','citation_count','Dimensions indexed reference-based citation count'),
        ('recent_citations','recent_citations_2y','Dimensions moving two-calendar-year citation window'),
        ('relative_citation_ratio','rcr','Dimensions Relative Citation Ratio, missing is not zero'),
        ('field_citation_ratio','fcr','Dimensions Field Citation Ratio, not equivalent to OpenAlex FWCI')):
        _metric(o,name,p[field],definition)
    return [o]


PARSERS={'openalex':_openalex,'crossref':_crossref,'pubmed':_pubmed,'europepmc':_europepmc,
         'datacite':_datacite,'dimensions_metrics':_dimensions_metrics,'orcid':_orcid,'ror':_ror,'icite':_icite,'unpaywall':_unpaywall,'semanticscholar':_s2}

def _clinicaltrials(p,make):
    rows=p.get('studies',[p]);out=[]
    for r in rows:
        section=r.get('protocolSection') or {};ident=section.get('identificationModule') or {};nct=model.identifier('nct',ident.get('nctId'))
        if not nct:raise ValueError('ClinicalTrials.gov v2 NCT ID missing')
        o=make(nct,'trial');_ids(o,nct=nct);o['title']=ident.get('briefTitle');o['work_type']='registered-clinical-trial'
        status=section.get('statusModule') or {}
        _date(o,(status.get('lastUpdatePostDateStruct') or {}).get('date'),'modified')
        _date(o,status.get('studyFirstSubmitDate'),'created')
        for condition in (section.get('conditionsModule') or {}).get('conditions',[]):
            o['topics'].append({'id':None,'label':condition,'taxonomy':'ClinicalTrials.gov conditions','taxonomy_version':'v2'})
        for ref in (section.get('referencesModule') or {}).get('references',[]):
            pmid=model.identifier('pmid',ref.get('pmid'))
            if pmid and ref.get('type')=='RESULT':o['relations'].append({'relation':'has_result_publication','target_scheme':'pmid','target_id':pmid})
        out.append(o)
    return out
PARSERS['clinicaltrials']=_clinicaltrials
