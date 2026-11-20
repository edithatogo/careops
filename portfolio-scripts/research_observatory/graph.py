"""Observed directed citations, explicit external nodes, bounded projections."""
from __future__ import annotations
from collections import defaultdict,Counter
from itertools import combinations
from math import sqrt
from .metrics import unique_works,in_snapshot

def reference_graph(works,provider,snapshot):
    unique_works(works);index={};known={w['work_id'] for w in works};edges={};missing_lists=0
    for w in works:
        for k,v in w['identifiers'].items():
            if (k,v) in index and index[(k,v)]!=w['work_id']:raise ValueError('ambiguous graph endpoint identity')
            index[(k,v)]=w['work_id']
    for w in works:
        observations=[o for o in w['observations'] if o['provider']==provider and in_snapshot(o['observed_at'],snapshot)]
        if not observations or not any(o['references'] for o in observations):missing_lists+=1
        for o in observations:
            for r in o['references']:
                target=index.get((r['scheme'],r['id']),r['scheme']+':'+r['id'])
                if target==w['work_id']:raise ValueError('same-work reference requires investigation')
                key=(w['work_id'],target)
                if key not in edges:edges[key]={'source':key[0],'target':target,'internal':target in known,'provider':provider,'snapshot':snapshot,'assertions':0}
                edges[key]['assertions']+=1
    return {'provider':provider,'snapshot':snapshot,'nodes':sorted(known),
            'external_nodes':sorted({e['target'] for e in edges.values() if not e['internal']}),
            'edges':[edges[k] for k in sorted(edges)],'works_without_observed_reference_list':missing_lists,
            'claim':'Observed source edges; missing bibliography is unknown, not proof of zero references.'}

def audit(nodes,edges):
    if len(nodes)!=len(set(nodes)) or not nodes:raise ValueError('node universe must be unique and nonempty')
    n=set(nodes);seen=set();inc=Counter();out=Counter();adj={x:set() for x in n}
    for a,b in edges:
        if a not in n or b not in n or a==b or (a,b) in seen:raise ValueError('invalid, duplicate, loop or dangling edge')
        seen.add((a,b));inc[b]+=1;out[a]+=1;adj[a].add(b);adj[b].add(a)
    visited=set();sizes=[]
    for node in sorted(n):
        if node in visited:continue
        stack=[node];visited.add(node);size=0
        while stack:
            current=stack.pop();size+=1
            for x in adj[current]-visited:visited.add(x);stack.append(x)
        sizes.append(size)
    return {'nodes':len(n),'edges':len(seen),'in_degree':dict(inc),'out_degree':dict(out),
            'weak_components':len(sizes),'largest_weak_component':max(sizes),'isolated_nodes':sum(not adj[x] for x in n),
            'claim':'Topology of selected observed graph, not research quality.'}

def projection(edges,mode,*,minimum=1,max_pair_operations=1_000_000):
    if mode not in {'coupling','cocitation'} or minimum<1 or max_pair_operations<1:raise ValueError('invalid projection request')
    if len(edges)!=len(set(edges)) or any(a==b for a,b in edges):raise ValueError('duplicate or self citation')
    groups=defaultdict(set);degrees=Counter()
    for a,b in edges:
        key,member=(b,a) if mode=='coupling' else (a,b)
        groups[key].add(member);degrees[member]+=1
    operations=sum(len(g)*(len(g)-1)//2 for g in groups.values())
    if operations>max_pair_operations:raise ValueError('projection pair budget exceeded')
    counts=Counter()
    for g in groups.values():counts.update(combinations(sorted(g),2))
    pairs=[{'a':a,'b':b,'weight':v,'cosine':v/sqrt(degrees[a]*degrees[b])} for (a,b),v in counts.items() if v>=minimum]
    return {'mode':mode,'minimum':minimum,'pairs':sorted(pairs,key=lambda r:(-r['weight'],r['a'],r['b'])),
            'all_pairs':len(counts),'pair_operations':operations,'scope':'in_corpus_only',
            'definition':'Shared reference targets' if mode=='coupling' else 'Joint appearances in a citing reference list'}
