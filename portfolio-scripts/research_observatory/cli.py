"""External-evidence observatory commands; read-only network is explicitly opt-in.

Run from the CareOps root with PYTHONPATH=portfolio-scripts and the repository's
qualified Python runtime. The `demo` command uses labelled synthetic fixtures.
"""
from __future__ import annotations
import argparse, json, os, sys
from pathlib import Path
from . import adapters, cohort, forecast, graph, harvest, metrics, model, needs, reconcile, transport, views

ENV_KEYS=('OPENALEX_API_KEY','NCBI_API_KEY','ORCID_TOKEN','CONTACT_EMAIL','UNPAYWALL_EMAIL','SEMANTIC_SCHOLAR_KEY','DIMENSIONS_METRICS_REGISTERED')

def load(path):
    path=Path(path)
    if path.stat().st_size>64*1024*1024:raise ValueError('input exceeds 64 MB command budget')
    return json.loads(path.read_text(encoding='utf-8-sig'))

def save(path,value,*,text=False):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    payload=value if text else json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
    with path.open('x',encoding='utf-8') as f:f.write(payload)

def figure(kind,title,cohort_id,snapshot,rows,*,denominator,interpretation,missing=0,provisional=None,status='observed'):
    return {'figure_id':kind,'type':kind,'title':title,'cohort_id':cohort_id,'source_snapshots':[snapshot],
      'numerator_definition':'Eligible observed records or edges shown in this figure',
      'denominator_definition':denominator,'unit':'works' if kind!='network' else 'works / observed citations',
      'interpretation':interpretation,
      'limitations':['Not independently adjudicated institutional research.','Source coverage and publication indexing vary.'],
      'status':status,'data':rows,'missing_count':missing,'provisional_periods':provisional or []}

def analyse(data,provider,snapshot,complete_through,*,decisions=None,allow_candidates=False):
    if decisions is None and not allow_candidates:raise ValueError('provide cohort decisions or explicitly select --allow-candidates')
    selection=cohort.select(data['works'],decisions or [],allowed_states={'candidate','source_supported','human_verified'} if allow_candidates else {'human_verified'})
    works=selection.pop('selected')
    cid='external-discovery-candidates' if allow_candidates else 'separately-reviewed-cohort'
    stamp=provider+' @ '+snapshot
    overlap=metrics.source_overlap(works)
    annual=metrics.annual_series(works,provider,complete_through=complete_through,date_roles=('publication','online','print'))
    metric=metrics.metric_summary(works,provider,'citation_count',snapshot)
    refs=graph.reference_graph(works,provider,snapshot)
    figures=[figure('coverage','Source coverage—not additive publication totals',cid,stamp,
        [{'label':p,'value':v} for p,v in overlap['provider_memberships'].items()],
        denominator=str(len(works))+' reconciled works; provider memberships overlap',interpretation=overlap['warning']),
      figure('timeseries','Publication-year observations',cid,stamp,
        [{'year':y,'value':v} for y,v in annual['counts'].items()],denominator=str(len(works))+' selected works',
        interpretation='Incomplete years are highlighted; source indexing is not a census.',
        missing=annual['missing_date_works']+annual['ambiguous_date_works'],provisional=[y for y in annual['counts'] if y>complete_through]),
      figure('impact_distribution','Provider-specific citation distribution',cid,stamp,
        [{'value':x['value']} for x in metric['values']],denominator=f"{metric['eligible']} eligible of {metric['denominator']}; missing is not zero",
        interpretation='Age and research field are not normalised in raw citation counts.',missing=metric['missing'])]
    # Never quietly truncate the graph: enforce the selected display budget and
    # retain the complete underlying edge product for analysis.
    if 0<len(works)<=500 and len(refs['edges'])<=5000:
        internal=[e for e in refs['edges'] if e['internal']]
        rows=[{'record_type':'node','id':w['work_id'],'label':next((o['title'] for o in w['observations'] if o['title']),w['work_id'])} for w in works]
        rows.extend({'record_type':'edge','source':e['source'],'target':e['target']} for e in internal)
        figures.append(figure('network','Observed internal citation network',cid,stamp,rows,
            denominator=f"{len(works)} selected works; {len(refs['external_nodes'])} external cited identities retained outside display",
            interpretation='Arrows run from citing to cited. Circular layout is schematic, not a detected community structure.',
            missing=refs['works_without_observed_reference_list']))
    return {'schema_version':'1.0.0','cohort':selection,'source_overlap':overlap,'annual':annual,
        'citation_metrics':metric,'reference_graph':refs,'figures':figures,
        'quarantined_identity_components':len(data.get('quarantine',[])),
        'network_display':'bounded full selected graph' if len(figures)==4 else 'withheld: empty or above display budget'}

def synthetic_demo(output):
    output=Path(output)
    if output.exists():raise FileExistsError('demo output directory must be new')
    now='2026-11-19T00:00:00Z';raw=[]
    for year in range(2015,2026):
        for j in range(2+(year-2015)//2):
            number=(year-2015)*10+j+1
            raw.append({'id':'https://openalex.org/W'+str(number),'doi':f'https://doi.org/10.1234/demo-{number}',
              'title':f'Synthetic research-method fixture {number}','publication_year':year,'cited_by_count':number%13,
              'referenced_works':['https://openalex.org/W1'] if number!=1 else []})
    obs=adapters.parse('openalex',{'results':raw},now,'https://api.openalex.org/works')
    reconciled=reconcile.resolve(obs);product=analyse(reconciled,'openalex','2026-11-19',2025,allow_candidates=True)
    for f in product['figures']:
        f['status']='synthetic_demonstration';f['source_snapshots']=['Synthetic parser fixtures — no live retrieval']
        f['cohort_id']='fictional-software-test-cohort'
    product['synthetic']=True
    product['forecast_diagnostics']=forecast.evaluate(product['annual']['counts'],complete_through=2025)
    output.mkdir(parents=True)
    save(output/'figures.json',product);save(output/'index.html',views.render(product['figures']),text=True)
    save(output/'observations.jsonl',''.join(model.canonical_bytes(x).decode()+'\n' for x in obs),text=True)
    return {'output_dir':str(output),'synthetic':True,'works':len(reconciled['works']),'figures':len(product['figures'])}

def parser():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('normalise');a.add_argument('--provider',required=True);a.add_argument('--input',type=Path,required=True)
    a.add_argument('--observed-at',required=True);a.add_argument('--request-url',required=True);a.add_argument('--output',type=Path,required=True)
    a=sub.add_parser('reconcile');a.add_argument('--inputs',type=Path,nargs='+',required=True);a.add_argument('--output',type=Path,required=True)
    a=sub.add_parser('analyse');a.add_argument('--input',type=Path,required=True);a.add_argument('--provider',required=True)
    a.add_argument('--snapshot',required=True);a.add_argument('--complete-through',type=int,required=True)
    a.add_argument('--decisions',type=Path);a.add_argument('--allow-candidates',action='store_true');a.add_argument('--output',type=Path,required=True)
    a=sub.add_parser('render');a.add_argument('--input',type=Path,required=True);a.add_argument('--output',type=Path,required=True)
    a=sub.add_parser('harvest');a.add_argument('--provider',required=True);a.add_argument('--selector',type=Path,required=True)
    a.add_argument('--live',action='store_true');a.add_argument('--max-pages',type=int,default=10);a.add_argument('--resume',action='store_true');a.add_argument('--output-dir',type=Path,required=True)
    a=sub.add_parser('needs');a.add_argument('--need',type=Path,required=True);a.add_argument('--research',type=Path,required=True);a.add_argument('--output',type=Path,required=True)
    a=sub.add_parser('forecast');a.add_argument('--input',type=Path,required=True);a.add_argument('--complete-through',type=int,required=True);a.add_argument('--output',type=Path,required=True)
    a=sub.add_parser('demo');a.add_argument('--output-dir',type=Path,required=True)
    return p

def main(argv=None):
    args=parser().parse_args(argv)
    try:
        if args.command=='normalise':
            if args.input.stat().st_size>64*1024*1024:raise ValueError('response too large')
            rows=adapters.parse(args.provider,args.input.read_bytes(),args.observed_at,args.request_url)
            save(args.output,''.join(model.canonical_bytes(x).decode()+'\n' for x in rows),text=True);result={'records':len(rows),'output':str(args.output)}
        elif args.command=='reconcile':
            rows=[]
            for path in args.inputs:
                if path.stat().st_size>64*1024*1024:raise ValueError('input budget exceeded')
                with path.open(encoding='utf-8-sig') as stream:
                    rows.extend(json.loads(line) for line in stream if line.strip())
            result=reconcile.resolve(rows);save(args.output,result)
            result={'works':len(result['works']),'quarantine':len(result['quarantine']),'other_entities':len(result['other_entities'])}
        elif args.command=='analyse':
            result=analyse(load(args.input),args.provider,args.snapshot,args.complete_through,
                decisions=load(args.decisions) if args.decisions else None,allow_candidates=args.allow_candidates)
            save(args.output,result);result={'selected':result['cohort']['selected_count'],'figures':len(result['figures'])}
        elif args.command=='render':
            obj=load(args.input);figures=obj['figures'] if isinstance(obj,dict) else obj
            save(args.output,views.render(figures),text=True);result={'output':str(args.output),'figures':len(figures)}
        elif args.command=='harvest':
            selector=load(args.selector);credentials={k:os.environ[k] for k in ENV_KEYS if os.environ.get(k)}
            if not args.live:
                plan=harvest.request(args.provider,selector,credentials)
                result={'dry_run':True,'provider':args.provider,'request_url':transport.safe_url(plan['url']),
                    'header_names':sorted(plan['headers']),'mode':plan['mode'],'max_pages':args.max_pages,'network_executed':False}
            else:
                result=harvest.run(args.provider,selector,args.output_dir,client=transport.Client(live=True),credentials=credentials,max_pages=args.max_pages,resume=args.resume)
                print(json.dumps({'complete':result['complete'],'stop_reason':result['stop_reason'],'records':result['normalised_records']},indent=2))
                return 0 if result['complete'] else 3
        elif args.command=='needs':
            result=needs.align(load(args.need),load(args.research));save(args.output,result);result={'topics':len(result['rows']),'clinical_effect':None}
        elif args.command=='forecast':
            obj=load(args.input);counts={int(k):v for k,v in obj['counts'].items()}
            result=forecast.evaluate(counts,complete_through=args.complete_through);save(args.output,result);result={'forecast_horizons':len(result['forecasts']),'validated_prospectively':False}
        else:result=synthetic_demo(args.output_dir)
        print(json.dumps(result,indent=2,allow_nan=False));return 0
    except (ValueError,TypeError,KeyError,OSError,transport.AccessBlocked,transport.RetryExhausted) as exc:
        # Do not echo untrusted payload values, raw URL credentials or environment.
        print('Command refused: '+type(exc).__name__+'. Check input contract, access configuration and output path; nothing is approved automatically.',file=sys.stderr)
        return 2

if __name__=='__main__':raise SystemExit(main())
