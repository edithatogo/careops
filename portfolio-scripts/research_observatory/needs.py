"""Compare aggregate research/need compositions only when their scopes align.

No patient-level input, causal estimate or automatic investment priority score.
"""
from __future__ import annotations
import math
from urllib.parse import urlsplit
from .model import instant
FIELDS={'dataset_id','version','geography','population','period_start','period_end','unit',
 'standardisation','crosswalk_version','source_url','observed_at','rows','missing_topics','counting','denominator_value'}

def validate(dataset):
    if set(dataset)!=FIELDS:raise ValueError('only the aggregate need/research dataset contract is accepted')
    for k in ['dataset_id','version','geography','population','unit','standardisation','crosswalk_version']:
        if not isinstance(dataset[k],str) or not dataset[k].strip():raise ValueError('missing comparability field '+k)
    for k in ['period_start','period_end']:
        if type(dataset[k])!=int:raise ValueError('integer period required')
    if dataset['period_end']<dataset['period_start']:raise ValueError('reversed period')
    instant(dataset['observed_at']);u=urlsplit(dataset['source_url'])
    if u.scheme!='https' or not u.hostname:raise ValueError('source evidence URL required')
    if dataset['counting'] not in {'exclusive','fractional'}:raise ValueError('overlapping full counts cannot form a compositional denominator')
    if dataset['missing_topics']:raise ValueError('missing need categories cannot be treated as zero')
    topics=set();total=0.
    for row in dataset['rows']:
        if set(row)!={'topic','value'} or not isinstance(row['topic'],str) or not row['topic'].strip() or row['topic'] in topics:raise ValueError('invalid or repeated topic')
        value=row['value']
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0:raise ValueError('invalid aggregate measure')
        topics.add(row['topic']);total+=value
    denom=dataset['denominator_value']
    if isinstance(denom,bool) or not isinstance(denom,(int,float)) or not math.isfinite(denom) or denom<=0 or not math.isclose(total,denom,rel_tol=1e-8,abs_tol=1e-8):
        raise ValueError('declared denominator does not reconcile to nonoverlapping topic totals')
    return total

def align(need,research):
    nt=validate(need);rt=validate(research)
    for k in ['geography','population','period_start','period_end','crosswalk_version']:
        if need[k]!=research[k]:raise ValueError('incompatible comparison scope: '+k)
    n={r['topic']:r['value'] for r in need['rows']};r={x['topic']:x['value'] for x in research['rows']}
    if set(n)!=set(r):raise ValueError('topic crosswalk incomplete; absent categories are unknown, not zero')
    rows=[]
    for topic in sorted(n):
        ns=n[topic]/nt;rs=r[topic]/rt
        rows.append({'topic':topic,'need_value':n[topic],'research_value':r[topic],
                     'need_share':ns,'research_share':rs,'share_gap':ns-rs,
                     'research_to_need_ratio':rs/ns if ns else None})
    return {'schema_version':'1.0.0','need_dataset':need['dataset_id'],'research_dataset':research['dataset_id'],
      'scope':{k:need[k] for k in ['geography','population','period_start','period_end','crosswalk_version']},
      'need_unit':need['unit'],'research_unit':research['unit'],
      'standardisation':{'need':need['standardisation'],'research':research['standardisation']},
      'rows':rows,'investment_priority_score':None,'clinical_effect':None,
      'limitation':'Compositional descriptive comparison only; low output share does not establish unmet evidence need, research feasibility or investment return.'}


def project_topics(source_rows,mappings,*,crosswalk_version,mapping_review):
    """Conserve aggregate measures through an explicit fractional topic mapping.

    Does not infer mappings, estimate disease burden, or authenticate human
    review. Unknown categories and incompletely allocated weights fail closed.
    """
    from collections import defaultdict
    if not isinstance(crosswalk_version,str) or not crosswalk_version.strip() or mapping_review not in {'pending','reviewed'}:
        raise ValueError('versioned crosswalk and explicit review state required')
    codes={};allocation=defaultdict(list)
    for row in source_rows:
        if not isinstance(row,dict) or set(row)!={'code','value'} or not isinstance(row['code'],str) or not row['code'].strip() or row['code'] in codes:
            raise ValueError('unique nonempty source classification codes required')
        value=row['value']
        if not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value) or value<0:
            raise ValueError('known nonnegative aggregate measurement required')
        codes[row['code']]=value
    if not codes:raise ValueError('empty source classification cohort')
    seen=set()
    for row in mappings:
        if not isinstance(row,dict) or set(row)!={'code','topic','weight'}:
            raise ValueError('exact source-code-to-target-topic weight required')
        code=row['code'];topic=row['topic'];weight=row['weight']
        if not isinstance(code,str) or code not in codes or not isinstance(topic,str) or not topic.strip() or (code,topic) in seen:
            raise ValueError('unknown source code or duplicate target mapping')
        if not isinstance(weight,(int,float)) or isinstance(weight,bool) or not math.isfinite(weight) or weight<=0 or weight>1:
            raise ValueError('fractional weights must be finite and positive')
        seen.add((code,topic));allocation[code].append((topic,weight))
    if set(allocation)!=set(codes) or any(not math.isclose(sum(w for _,w in parts),1,abs_tol=1e-9,rel_tol=1e-9) for parts in allocation.values()):
        raise ValueError('crosswalk must completely allocate every observed category')
    totals=defaultdict(float)
    for code,value in codes.items():
        for topic,weight in allocation[code]:totals[topic]+=value*weight
    expected=sum(codes.values())
    if not math.isclose(sum(totals.values()),expected,abs_tol=1e-8,rel_tol=1e-8):
        raise ValueError('crosswalk does not conserve denominator')
    return {'schema_version':'1.0.0','crosswalk_version':crosswalk_version,'mapping_review':mapping_review,
        'source_total':expected,'rows':[{'topic':topic,'value':totals[topic]} for topic in sorted(totals)],
        'counting':'fractional','authoritatively_adjudicated':False,'investment_priority_score':None,
        'limitation':'Category weights are explicit source assertions; reviewed label alone does not authenticate reviewer authority.'}
