"""Rolling-origin count benchmarks; horizon-specific uncertainty is never assumed."""
from __future__ import annotations
from statistics import fmean
from math import isfinite,ceil,sqrt

METHODS=('last','mean3','drift','linear')

def predict(years,values,target,method):
    if not years or len(years)!=len(values) or target<=years[-1] or method not in METHODS:raise ValueError('invalid forecast inputs')
    if method=='last':p=values[-1]
    elif method=='mean3':p=fmean(values[-3:])
    elif method=='drift':p=values[-1]+(values[-1]-values[0])/(years[-1]-years[0])*(target-years[-1]) if len(years)>1 else values[-1]
    else:
        xbar=fmean(years);ybar=fmean(values);den=sum((x-xbar)**2 for x in years)
        slope=sum((x-xbar)*(y-ybar) for x,y in zip(years,values))/den if den else 0
        p=ybar+slope*(target-xbar)
    return max(0.0,float(p))

def evaluate(counts,*,complete_through,horizons=(1,2,3),min_train=5,interval_level=.8,min_interval_errors=8):
    if min_train<3 or not 0<interval_level<1 or min_interval_errors<3 or not horizons or any(type(h)!=int or h<1 for h in horizons):raise ValueError('invalid forecast protocol')
    if type(complete_through)!=int or any(type(y)!=int for y in counts):raise ValueError('integer years required')
    data={y:v for y,v in counts.items() if y<=complete_through}
    years=sorted(data)
    if not years or years[-1]!=complete_through or years!=list(range(years[0],complete_through+1)):
        raise ValueError('contiguous observed year series required; missing is not zero')
    values=[data[y] for y in years]
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not isfinite(v) or v<0 or int(v)!=v for v in values):raise ValueError('finite nonnegative annual integer counts required')
    if len(years)<min_train+3:raise ValueError('at least three holdout years required')
    records=[];scores={};forecasts=[]
    for h in sorted(set(horizons)):
        bymodel={name:[] for name in METHODS}
        for origin_i in range(min_train-1,len(years)-h):
            origin=years[origin_i];target=origin+h;tx=years[:origin_i+1];ty=values[:origin_i+1]
            for name in METHODS:
                p=predict(tx,ty,target,name);error=data[target]-p;bymodel[name].append(error)
                records.append({'origin':origin,'target':target,'horizon':h,'method':name,'prediction':p,'actual':data[target],'error':error})
        score={name:{'n':len(e),'mae':fmean(abs(x) for x in e) if e else None,'rmse':sqrt(fmean(x*x for x in e)) if e else None} for name,e in bymodel.items()}
        scores[str(h)]=score
        eligible=[name for name in METHODS if len(bymodel[name])>=3]
        winner=min(eligible,key=lambda name:(score[name]['mae'],METHODS.index(name))) if eligible else 'last'
        p=predict(years,values,complete_through+h,winner);errors=sorted(abs(e) for e in bymodel[winner]);interval=None
        rank=ceil((len(errors)+1)*interval_level)
        if len(errors)>=min_interval_errors and 1<=rank<=len(errors):
            radius=errors[rank-1];interval=[max(0.,p-radius),p+radius]
        forecasts.append({'year':complete_through+h,'horizon':h,'method':winner,'prediction':p,'interval':interval,
                          'interval_level':interval_level,'calibration_errors':len(errors),'selection_evaluations':score[winner]['n'],
                          'interval_status':'retrospective_empirical_not_prospectively_calibrated' if interval else 'withheld_insufficient_horizon_evidence'})
    return {'complete_through':complete_through,'training_years':years,'backtests':records,'scores':scores,'forecasts':forecasts,
            'limitations':['Frozen-source retrospective counts, not historical data vintages','Model selection and reported test scores share evaluation data; not unbiased post-selection performance',
                          'Intervals do not include indexing drift, attribution or structural investment changes','No causal productivity or clinical impact claim']}
