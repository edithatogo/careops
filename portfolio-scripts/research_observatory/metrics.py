"""Provider/vintage-qualified metrics with visible missingness and cohort limits."""
from __future__ import annotations
from collections import Counter
from statistics import median,fmean
from datetime import timezone,date
from .model import instant

def unique_works(works):
    ids=[w['work_id'] for w in works]
    if len(ids)!=len(set(ids)):raise ValueError('duplicate canonical work in metric denominator')

def in_snapshot(timestamp,snapshot):
    if len(snapshot)==10:
        day=date.fromisoformat(snapshot)
        return instant(timestamp).astimezone(timezone.utc).date()==day
    return instant(timestamp)==instant(snapshot)

def metric_summary(works,provider,name,snapshot):
    unique_works(works);values=[];definitions=set();raw=[]
    for work in works:
        candidates=[]
        for obs in work['observations']:
            if obs['provider']!=provider or not in_snapshot(obs['observed_at'],snapshot):continue
            for m in obs['metrics']:
                if m['name']==name:
                    definitions.add(m['definition'])
                    if m['value'] is not None:candidates.append(m['value'])
        if len(set(candidates))>1:raise ValueError('conflicting same-source work metric in selected snapshot')
        if candidates:values.append(candidates[0]);raw.append({'work_id':work['work_id'],'value':candidates[0]})
    if len(definitions)>1:raise ValueError('incompatible metric definitions')
    if name in {'apt','citation_percentile','open_access'} and any(v>1 for v in values):raise ValueError('proportion-valued metric outside [0,1]')
    return {'provider':provider,'metric':name,'snapshot':snapshot,'denominator':len(works),'eligible':len(values),
            'missing':len(works)-len(values),'coverage':len(values)/len(works) if works else None,
            'mean':fmean(values) if values else None,'median':median(values) if values else None,
            'zero_count':sum(v==0 for v in values),'values':raw,
            'definition':next(iter(definitions),None),'attribution':'cohort decision separate from provider metrics',
            'caveat':'Conditional on source eligibility; no mixing providers or metric definitions.'}

def source_overlap(works):
    unique_works(works);counts=Counter();combos=Counter()
    for work in works:
        providers=sorted({o['provider'] for o in work['observations']});counts.update(providers);combos[' & '.join(providers)]+=1
    return {'unique_works':len(works),'provider_memberships':dict(sorted(counts.items())),
            'exclusive_membership_combinations':dict(sorted(combos.items())),
            'warning':'Provider memberships overlap and sources can share upstream metadata; not independent capture samples.'}

def annual_series(works,provider,*,complete_through,date_roles=('publication',)):
    unique_works(works);counts=Counter();missing=0;ambiguous=0;provisional=0
    if not isinstance(complete_through,int) or isinstance(complete_through,bool):raise ValueError('complete year required')
    for work in works:
        years=set()
        matching=[o for o in work['observations'] if o['provider']==provider]
        # Priority is explicit role order, not minimum year across conflicting date types.
        for role in date_roles:
            years={int(d['value'][:4]) for o in matching for d in o['dates'] if d['role']==role}
            if years:break
        if not years:missing+=1
        elif len(years)>1:ambiguous+=1
        else:
            y=next(iter(years));counts[y]+=1
            if y>complete_through:provisional+=1
    return {'provider':provider,'date_roles':list(date_roles),'complete_through':complete_through,
            'counts':dict(sorted(counts.items())),'eligible':sum(counts.values()),'denominator':len(works),
            'missing_date_works':missing,'ambiguous_date_works':ambiguous,'provisional_count':provisional,
            'snapshot_mode':'latest observation per provider source record',
            'warning':'Counts of the selected external-data cohort, not institutional completeness or employment.'}


def _average_ranks(values):
    """One-based average ranks for tied values; deterministic and distribution-free."""
    result=[0.]*len(values)
    order=sorted(range(len(values)),key=lambda i:(values[i],i))
    start=0
    while start<len(values):
        end=start+1
        while end<len(values) and values[order[end]]==values[order[start]]:end+=1
        rank=((start+1)+end)/2
        for pos in order[start:end]:result[pos]=rank
        start=end
    return result


def _pearson(left,right):
    if len(left)<3:return None
    x=fmean(left);y=fmean(right)
    numerator=sum((a-x)*(b-y) for a,b in zip(left,right))
    dx=sum((a-x)**2 for a in left);dy=sum((b-y)**2 for b in right)
    return numerator/(dx*dy)**.5 if dx>0 and dy>0 else None


def paired_concordance(works,left_provider,right_provider,name,snapshot):
    """Paired source disagreement, not averaged citations nor a provider truth ranking.

    Only the same canonical work in the same UTC snapshot day contributes a
    pair. Differing provider definitions remain separate, including ranking
    effects from different citation indexing populations.
    """
    import math
    if not isinstance(left_provider,str) or not isinstance(right_provider,str) or not left_provider or not right_provider or left_provider==right_provider:
        raise ValueError('distinct source providers are required')
    unique_works(works)
    names=(left_provider,right_provider)
    total={n:0 for n in names};pairs=[];definitions={n:set() for n in names}
    for work in works:
        found={n:[] for n in names}
        for obs in work['observations']:
            p=obs['provider']
            if p not in found or not in_snapshot(obs['observed_at'],snapshot):continue
            for m in obs['metrics']:
                if m['name']!=name:continue
                definitions[p].add(m['definition'])
                if m['value'] is not None:
                    v=m['value']
                    if isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or v<0:
                        raise ValueError('nonfinite or invalid cross-provider metric')
                    found[p].append(v)
        for p in names:
            if len(set(found[p]))>1:raise ValueError('conflicting source values in same snapshot')
            total[p]+=bool(found[p])
        if found[left_provider] and found[right_provider]:
            pairs.append((work['work_id'],found[left_provider][0],found[right_provider][0]))
    if any(len(x)>1 for x in definitions.values()):raise ValueError('inconsistent definition within a provider')
    differences=[a-b for _,a,b in pairs]
    xs=[a for _,a,_ in pairs];ys=[b for _,_,b in pairs]
    return {'metric':name,'snapshot':snapshot,'left_provider':left_provider,'right_provider':right_provider,
        'definitions':{p:next(iter(definitions[p]),None) for p in names},
        'denominator':len(works),'provider_eligible':total,'paired_eligible':len(pairs),
        'unpaired':len(works)-len(pairs),'paired_coverage':len(pairs)/len(works) if works else None,
        'mean_signed_difference_left_minus_right':fmean(differences) if differences else None,
        'median_signed_difference_left_minus_right':median(differences) if differences else None,
        'median_absolute_difference':median([abs(d) for d in differences]) if differences else None,
        'spearman_rank_correlation':_pearson(_average_ranks(xs),_average_ranks(ys)),
        'interpretation':'Different citation indexes are not additive, interchangeable or gold-standard truth; paired differences are descriptive only.',
        'source_comparison_not_independent_capture':True}
