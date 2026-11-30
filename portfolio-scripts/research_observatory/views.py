"""Portable CHHHS-coloured annotated figures. No CDN, no executable source content."""
from __future__ import annotations
from html import escape
import math,json
from collections import Counter
from statistics import median
from .graph import audit

REQUIRED={'figure_id','type','title','cohort_id','source_snapshots','numerator_definition','denominator_definition',
          'unit','interpretation','limitations','status','data','missing_count','provisional_periods'}
TYPES={'timeseries','impact_distribution','network','coverage','theme_evolution','needs_alignment','translation','forecast_fan'}
STATUSES={'observed','exploratory_model','synthetic_demonstration','planned'}
PALETTE=['#247e85','#e3ac46','#527fbd','#a36f98','#62a17b','#d36c58','#627882','#b7a163']

def _number(x):
    return not isinstance(x,bool) and isinstance(x,(int,float)) and math.isfinite(x)

def validate_figure(f):
    if set(f)!=REQUIRED:raise ValueError('figure fields must match annotated-figure contract')
    if f['type'] not in TYPES or f['status'] not in STATUSES:raise ValueError('unknown figure family or evidence state')
    for k in ['figure_id','title','cohort_id','numerator_definition','denominator_definition','unit','interpretation']:
        if not isinstance(f[k],str) or not f[k].strip():raise ValueError('missing figure annotation '+k)
    if not f['source_snapshots'] or not f['limitations'] or not all(isinstance(x,str) and x.strip() for x in f['source_snapshots']+f['limitations']):
        raise ValueError('source snapshot and scientific limitation required')
    if f['missing_count'] is not None and (not isinstance(f['missing_count'],int) or isinstance(f['missing_count'],bool) or f['missing_count']<0):raise ValueError('invalid missing count')
    if not isinstance(f['provisional_periods'],list) or any(type(y)!=int for y in f['provisional_periods']):raise ValueError('provisional periods must be integer years')
    if not isinstance(f['data'],list) or len(f['data'])>10000:raise ValueError('view data budget exceeded')
    if f['status']=='planned' and f['data']:raise ValueError('planned view cannot contain purported observations')
    if f['type']=='network':
        nodes=[x.get('id') for x in f['data'] if x.get('record_type')=='node']
        edges=[(x.get('source'),x.get('target')) for x in f['data'] if x.get('record_type')=='edge']
        if len(nodes)>500 or len(edges)>5000:raise ValueError('network display budget; use a documented selected subgraph')
        if any(not isinstance(n,str) or not n for n in nodes):raise ValueError('missing graph node ID')
        if nodes:audit(nodes,edges)
        elif edges:raise ValueError('edges without nodes')
        if len(nodes)+len(edges)!=len(f['data']):raise ValueError('unknown graph row type')
    elif f['type'] in {'timeseries','impact_distribution','coverage'}:
        for row in f['data']:
            if not isinstance(row,dict) or not _number(row.get('value')) or row['value']<0:raise ValueError('invalid plot value')
            if f['type']=='timeseries' and (type(row.get('year'))!=int):raise ValueError('integer plot year required')
        if f['type']=='timeseries':
            ys=[r['year'] for r in f['data']]
            if len(ys)!=len(set(ys)):raise ValueError('duplicate annual observation')
    else:_validate_advanced(f)
    json.dumps(f,allow_nan=False)

def _text(x,y,text,size=15,anchor='start',fill='#183f4b',extra=''):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" {extra}>{escape(str(text))}</text>'

def _empty():return _text(500,185,'No eligible observations',20,'middle')

def _line(f):
    rows=sorted(f['data'],key=lambda r:r['year'])
    if not rows:return _empty()
    lo,hi=rows[0]['year'],rows[-1]['year'];peak=max(1,max(r['value'] for r in rows))*1.15
    xy=lambda r:(70+850*(r['year']-lo)/max(1,hi-lo),315-250*r['value']/peak)
    parts=[]
    for tick in range(5):
        value=peak*tick/4;y=315-250*tick/4
        parts.append(f'<line x1="70" x2="930" y1="{y}" y2="{y}" stroke="#dce7e6"/>');parts.append(_text(58,y+5,f'{value:.0f}',13,'end'))
    parts.append('<polyline points="'+' '.join(f'{xy(r)[0]:.2f},{xy(r)[1]:.2f}' for r in rows)+'" fill="none" stroke="#247e85" stroke-width="3"/>')
    for i,r in enumerate(rows):
        x,y=xy(r);color='#e3ac46' if r['year'] in f['provisional_periods'] else '#247e85'
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="{color}"><title>{r["year"]}: {r["value"]}</title></circle>')
        if i==0 or i==len(rows)-1 or i%max(1,len(rows)//8)==0:parts.append(_text(x,345,r['year'],13,'middle'))
    x,y=xy(rows[-1]);parts.append(_text(x,y-15,f'{rows[-1]["value"]:g}',17,'middle'))
    return ''.join(parts)

def _bars(f):
    rows=f['data']
    if not rows:return _empty()
    peak=max(1,max(r['value'] for r in rows));height=260/max(1,len(rows));parts=[]
    for i,r in enumerate(rows):
        y=40+i*height;w=570*r['value']/peak
        parts.extend([_text(320,y+height*.55,str(r.get('label',''))[:45],14,'end'),
          f'<rect x="335" y="{y:.2f}" width="{w:.2f}" height="{height*.7:.2f}" rx="3" fill="#247e85"/>',
          _text(345+w,y+height*.55,f'{r["value"]:g}',14)])
    return ''.join(parts)

def _hist(f):
    values=[r['value'] for r in f['data']]
    if not values:return _empty()
    high=max(values) or 1;bins=10;counts=[0]*bins
    for v in values:counts[min(bins-1,int(v/high*bins))]+=1
    top=max(counts);parts=[]
    for i,count in enumerate(counts):
        x=75+i*83;h=230*count/top;y=310-h
        parts.append(f'<rect x="{x}" y="{y:.2f}" width="72" height="{h:.2f}" fill="#247e85"><title>{count} observations</title></rect>')
        parts.append(_text(x+36,y-7,count,13,'middle'));parts.append(_text(x,339,f'{high*i/bins:.2g}',12))
    parts.append(_text(500,27,f'Median {median(values):.3g} · eligible n={len(values)} · missing n={f["missing_count"]}',17,'middle'))
    return ''.join(parts)

def _network(f):
    nodes=sorted((x for x in f['data'] if x.get('record_type')=='node'),key=lambda r:r['id'])
    edges=[x for x in f['data'] if x.get('record_type')=='edge']
    if not nodes:return _empty()
    positions={};have=all(_number(x.get('x')) and _number(x.get('y')) for x in nodes)
    if have:
        xs=[x['x'] for x in nodes];ys=[x['y'] for x in nodes]
        for n in nodes:positions[n['id']]=(55+890*(n['x']-min(xs))/max(1e-9,max(xs)-min(xs)),35+290*(n['y']-min(ys))/max(1e-9,max(ys)-min(ys)))
    else:
        for i,n in enumerate(nodes):positions[n['id']]=(500+400*math.cos(2*math.pi*i/len(nodes)),185+140*math.sin(2*math.pi*i/len(nodes)))
    inc=Counter(e['target'] for e in edges);parts=['<g class="graph-layer">']
    for e in edges:
        x,y=positions[e['source']];xx,yy=positions[e['target']]
        parts.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{xx:.2f}" y2="{yy:.2f}" stroke="#496a74" stroke-opacity=".24" marker-end="url(#arrow)"/>')
    for n in nodes:
        x,y=positions[n['id']];r=min(18,4+math.sqrt(inc[n['id']])*2);group=str(n.get('community','0'))
        color=PALETTE[sum(group.encode())%len(PALETTE)]
        title=escape(str(n.get('label') or n['id']))+' · selected-view incoming citations: '+str(inc[n['id']])
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{color}" stroke="white" stroke-width="1"><title>{title}</title></circle>')
    parts.append('</g>');parts.append(_text(30,365,f'{len(nodes)} nodes · {len(edges)} observed directed links · hover to inspect',14))
    return ''.join(parts)


def _validate_advanced(f):
    rows=f['data'];kind=f['type']
    if not rows:return
    if kind=='theme_evolution':
        if len(rows)>50:raise ValueError('theme alluvial flow budget exceeded')
        pairs=set();identities=set();source=set();target=set()
        for r in rows:
            if set(r)!={'source_period','target_period','source_theme','target_theme','value'} or type(r['source_period'])!=int or type(r['target_period'])!=int or r['source_period']>=r['target_period']:
                raise ValueError('explicit historical theme transition required')
            if any(not isinstance(r[k],str) or not r[k].strip() for k in ('source_theme','target_theme')) or not _number(r['value']) or r['value']<=0:
                raise ValueError('theme flow must have distinct valid categories and positive observed weight')
            pairs.add((r['source_period'],r['target_period']))
            ident=(r['source_theme'],r['target_theme'])
            if ident in identities:raise ValueError('duplicated theme flow would be double counted')
            identities.add(ident);source.add(r['source_theme']);target.add(r['target_theme'])
        if len(pairs)!=1 or len(source)>10 or len(target)>10:raise ValueError('one bounded documented period transition per figure')
    elif kind=='forecast_fan':
        if f['status'] not in {'exploratory_model','synthetic_demonstration'}:
            raise ValueError('uncalibrated predictions must never appear as observed')
        years=set()
        for r in rows:
            if set(r)!={'year','median','lo80','hi80','lo95','hi95'} or type(r['year'])!=int or r['year'] in years:
                raise ValueError('forecast year must be unique')
            years.add(r['year'])
            if not all(_number(r[k]) for k in ('median','lo80','hi80','lo95','hi95')) or not (0<=r['lo95']<=r['lo80']<=r['median']<=r['hi80']<=r['hi95']):
                raise ValueError('forecast quantiles must be nonnegative, nested and ordered')
        if len(rows)>50:raise ValueError('forecast display budget exceeded')
    elif kind=='needs_alignment':
        if len(rows)>16:raise ValueError('topic display budget exceeded')
        topics=set()
        for r in rows:
            if set(r)!={'topic','need_share','research_share'} or not isinstance(r['topic'],str) or not r['topic'].strip() or r['topic'] in topics:
                raise ValueError('each comparable topic needs one unique label')
            topics.add(r['topic'])
            if any(not _number(r[k]) or not 0<=r[k]<=1 for k in ('need_share','research_share')):
                raise ValueError('topic composition must be finite fractional shares')
        if any(not math.isclose(sum(r[k] for r in rows),1,rel_tol=1e-7,abs_tol=1e-7) for k in ('need_share','research_share')):
            raise ValueError('need and research share compositions must each sum to one')
    elif kind=='translation':
        labels=set()
        for r in rows:
            if set(r)!={'label','value'} or not isinstance(r['label'],str) or not r['label'].strip() or r['label'] in labels or type(r['value'])!=int or r['value']<0:
                raise ValueError('translation visualisation requires unique nonnegative linked-evidence counts')
            labels.add(r['label'])
        if len(rows)>20:raise ValueError('translation display budget exceeded')
    else:raise ValueError('unknown future view family')


def _theme_alluvial(f):
    rows=f['data']
    if not rows:return _empty()
    source=Counter();target=Counter()
    for r in rows:source[r['source_theme']]+=r['value'];target[r['target_theme']]+=r['value']
    total=sum(source.values());names_left=sorted(source,key=lambda k:(-source[k],k));names_right=sorted(target,key=lambda k:(-target[k],k))
    scale=(270-8*(max(len(source),len(target))-1))/total
    def positions(names,values):
        out={};y=43.
        for name in names:out[name]=[y,y+values[name]*scale];y+=values[name]*scale+8
        return out
    left=positions(names_left,source);right=positions(names_right,target)
    from_offset={k:left[k][0] for k in left};to_offset={k:right[k][0] for k in right}
    parts=[]
    for row in sorted(rows,key=lambda r:(names_left.index(r['source_theme']),names_right.index(r['target_theme']))):
        a=row['source_theme'];b=row['target_theme'];h=row['value']*scale
        ya=from_offset[a];yb=to_offset[b]
        from_offset[a]+=h;to_offset[b]+=h
        color=PALETTE[names_left.index(a)%len(PALETTE)]
        d=(f'M 295 {ya:.2f} C 440 {ya:.2f},560 {yb:.2f},705 {yb:.2f} '
           f'L 705 {yb+h:.2f} C 560 {yb+h:.2f},440 {ya+h:.2f},295 {ya+h:.2f} Z')
        parts.append(f'<path class="theme-flow" d="{d}" fill="{color}" fill-opacity=".34" stroke="{color}" stroke-opacity=".32"/>')
    for i,name in enumerate(names_left):
        a,b=left[name];parts.append(f'<rect x="280" y="{a:.2f}" width="15" height="{b-a:.2f}" fill="{PALETTE[i%len(PALETTE)]}"/>')
        parts.append(_text(266,(a+b)/2+4,name[:31],13,'end'))
    for name in names_right:
        a,b=right[name];parts.append(f'<rect x="705" y="{a:.2f}" width="15" height="{b-a:.2f}" fill="#3c7080"/>')
        parts.append(_text(726,(a+b)/2+4,name[:30],13))
    parts.append(_text(280,26,str(rows[0]['source_period']),16,'middle'))
    parts.append(_text(715,26,str(rows[0]['target_period']),16,'middle'))
    parts.append(_text(30,364,f'{len(rows)} observed source-to-target theme flows · total flow weight {total:g}',14))
    return ''.join(parts)


def _needs_dumbbells(f):
    rows=sorted(f['data'],key=lambda x:x['topic'])
    if not rows:return _empty()
    parts=[];h=258/len(rows)
    for i,r in enumerate(rows):
        y=46+(i+.5)*h
        xa=300+560*r['need_share'];xb=300+560*r['research_share']
        parts.append(_text(280,y+4,r['topic'][:35],13,'end'))
        parts.append(f'<line x1="{min(xa,xb):.2f}" x2="{max(xa,xb):.2f}" y1="{y:.2f}" y2="{y:.2f}" stroke="#b4c5c5" stroke-width="4"/>')
        parts.append(f'<circle class="need-marker" cx="{xa:.2f}" cy="{y:.2f}" r="6" fill="#e3ac46"/>')
        parts.append(f'<rect class="research-marker" x="{xb-5:.2f}" y="{y-5:.2f}" width="10" height="10" fill="#247e85"/>')
    for p in (0,.25,.5,.75,1):
        x=300+560*p;parts.append(_text(x,340,f'{p:.0%}',12,'middle'))
    parts.append(_text(315,23,'● Health-need share',13,fill='#977220'))
    parts.append(_text(535,23,'■ Research share',13,fill='#247e85'))
    return ''.join(parts)


def _fan(f):
    rows=sorted(f['data'],key=lambda x:x['year'])
    if not rows:return _empty()
    miny=min(r['lo95'] for r in rows);maxy=max(r['hi95'] for r in rows)
    lo=0 if miny<=.2*maxy else miny*.85;hi=max(1,maxy*1.1)
    x=lambda r:75+840*(r['year']-rows[0]['year'])/max(1,rows[-1]['year']-rows[0]['year'])
    y=lambda value:320-250*(value-lo)/max(1e-9,hi-lo)
    def polygon(low,high,name,color):
        pts=[(x(r),y(r[high])) for r in rows]+[(x(r),y(r[low])) for r in reversed(rows)]
        return '<polygon class="'+name+'" points="'+' '.join(f'{a:.2f},{b:.2f}' for a,b in pts)+'" fill="'+color+'"/>'
    parts=[polygon('lo95','hi95','uncertainty-band-95','#dae3e6'),polygon('lo80','hi80','uncertainty-band-80','#a8ced0')]
    parts.append('<polyline fill="none" stroke="#247e85" stroke-width="3" points="'+' '.join(f'{x(r):.2f},{y(r["median"]):.2f}' for r in rows)+'"/>')
    for r in rows:
        parts.append(_text(x(r),349,r['year'],12,'middle'))
        parts.append(f'<circle cx="{x(r):.2f}" cy="{y(r["median"]):.2f}" r="4.5" fill="#247e85"/>')
    parts.append(_text(75,22,'95% interval (light) · 80% interval (dark) · forecast, not observed',15))
    return ''.join(parts)


CSS='''body{font-family:Arial,sans-serif;background:#f2f6f5;color:#183f4b;margin:0}header{padding:28px 5vw 20px;background:#174c56;color:white;border-bottom:6px solid #e3ac46}h1{font-size:30px;margin:8px 0}.eyebrow{letter-spacing:.16em;font-size:12px}main{max-width:1280px;margin:auto;padding:20px}nav{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:18px}button{cursor:pointer;border:1px solid #a8bcbd;border-radius:5px;background:white;color:#183f4b;padding:9px 13px;font:inherit}button:focus{outline:3px solid #e3ac46}figure{margin:0 0 22px;background:white;border:1px solid #d9e5e4;border-radius:12px;overflow:hidden;box-shadow:0 4px 16px #173e4910}h2{font-size:23px;margin:22px 26px 12px}.interpretation{font-size:16px;border-left:4px solid #e3ac46;padding:5px 16px;margin:0 26px 10px}.badge{font-size:11px;font-weight:bold;color:#645000;background:#fff1cc;padding:5px 8px;display:inline-block;margin-left:26px}svg{display:block;width:100%;height:auto}.meta{padding:15px 26px;background:#f9fbfb;font-size:12px;line-height:1.6}.meta b{color:#174c56}.notice{background:#fff1cc;color:#584600;padding:12px;border-radius:5px;margin-bottom:20px}footer{padding:15px 0;font-size:12px;color:#617579}@media print{header{padding:12px}main{padding:0}nav{display:none}figure{break-inside:avoid;box-shadow:none}button{display:none}}'''
SCRIPT="""document.querySelectorAll('[data-filter]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('figure').forEach(f=>{f.hidden=b.dataset.filter!=='all'&&f.dataset.type!==b.dataset.filter;});}));document.querySelectorAll('[data-expand]').forEach(b=>b.addEventListener('click',()=>{const f=b.closest('figure');if(f.requestFullscreen)f.requestFullscreen();}));"""

def render(figures,title='CHHHS Research Intelligence Observatory'):
    for f in figures:validate_figure(f)
    ids=[f['figure_id'] for f in figures]
    if len(ids)!=len(set(ids)):raise ValueError('duplicate figure identity')
    sections=[]
    for f in figures:
        if f['status']=='planned':continue
        drawer={'timeseries':_line,'coverage':_bars,'impact_distribution':_hist,'network':_network,'theme_evolution':_theme_alluvial,'needs_alignment':_needs_dumbbells,'translation':_bars,'forecast_fan':_fan}.get(f['type'])
        content=drawer(f) if drawer else _empty()
        marker='arrow-'+str(len(sections))
        content=content.replace('url(#arrow)','url(#'+marker+')')
        svg=f'<svg viewBox="0 0 1000 390" role="img" aria-label="{escape(f["title"],quote=True)}"><defs><marker id="{marker}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="3" markerHeight="3" orient="auto"><path d="M0,0 L10,5 L0,10" fill="#496a74"/></marker></defs>{content}</svg>'
        sections.append('<figure data-type="'+escape(f['type'])+'"><h2>'+escape(f['title'])+'</h2><div class="interpretation">'+escape(f['interpretation'])+'</div><span class="badge">'+escape(f['status'].replace('_',' ').upper())+'</span>'+svg+
          '<figcaption class="meta"><b>Source:</b> '+escape('; '.join(f['source_snapshots']))+'<br><b>Cohort:</b> '+escape(f['cohort_id'])+' · <b>Unit:</b> '+escape(f['unit'])+
          '<br><b>Numerator:</b> '+escape(f['numerator_definition'])+' · <b>Denominator:</b> '+escape(f['denominator_definition'])+
          '<br><b>Missing:</b> '+('not assessed' if f['missing_count'] is None else str(f['missing_count']))+' · <b>Limitations:</b> '+escape('; '.join(f['limitations']))+'<br><button data-expand>Expand figure</button></figcaption></figure>')
    synthetic=any(f['status']=='synthetic_demonstration' for f in figures)
    notice='<div class="notice">SYNTHETIC DEMONSTRATION: fixture values test software behaviour; they are not CHHHS research findings.</div>' if synthetic else ''
    return '<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; img-src data:; base-uri \'none\'"><title>'+escape(title)+'</title><style>'+CSS+'</style></head><body><header><div class="eyebrow">CAIRNS AND HINTERLAND · RESEARCH INTELLIGENCE</div><h1>'+escape(title)+'</h1>External evidence · source-qualified analysis · explicit uncertainty</header><main>'+notice+'<nav aria-label="Figure filters">'+''.join('<button data-filter="'+x+'">'+label+'</button>' for x,label in [('all','All figures'),('timeseries','Time series'),('network','Networks'),('impact_distribution','Influence'),('coverage','Coverage'),('theme_evolution','Themes'),('needs_alignment','Health need'),('translation','Translation'),('forecast_fan','Forecasts')])+'</nav>'+''.join(sections)+'<footer>Portable local view · no external scripts or telemetry · institutional approval and controlled brand currency are not implied.</footer></main><script>'+SCRIPT+'</script></body></html>'
