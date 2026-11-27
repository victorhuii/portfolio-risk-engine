"""One-step-ahead forecasts for fixed reset exposures; never a strategy backtest."""
from datetime import datetime,timezone
import hashlib
import json
import platform
from pathlib import Path
import numpy as np
from riskengine.core import matrix,exposures,confidence_value,covariance,historical_risk,gaussian_risk,volatility_risk,stress
from riskengine.backtests import coverage


def implementation_hash():
    digest=hashlib.sha256()
    for path in sorted(Path(__file__).parent.glob('*.py')):digest.update(path.name.encode()+b'\0'+path.read_bytes())
    return digest.hexdigest()


def forecasts(values,weights,window=252,confidence=.99,start=0,end=None):
    x=matrix(values);w=exposures(weights,x.shape[1]);confidence=confidence_value(confidence)
    if type(window) is not int or not 20<=window<=2000:raise ValueError('Window must be an integer from 20 to 2000')
    end=len(x) if end is None else end
    if type(start) is not int or type(end) is not int or not 0<=start<end<=len(x):raise ValueError('Invalid forecast interval')
    records=[]
    for t in range(max(start,window),end):
        training=x[t-window:t]
        # Every estimator sees the same strictly past window, before x[t] is scored.
        models=dict(historical=historical_risk(training,w,confidence),sample_gaussian=gaussian_risk(covariance(training),w,confidence),ewma_gaussian=gaussian_risk(covariance(training,'ewma'),w,confidence))
        loss=-float(x[t]@w)
        records.append(dict(outcome_index=t,training_start=t-window,training_end=t-1,loss=loss,models={name:dict(var=risk['var'],expected_shortfall=risk['expected_shortfall'],exception=bool(loss>risk['var'])) for name,risk in models.items()}))
    if len(records)<2:raise ValueError('Insufficient trailing history or evaluated observations')
    summary={}
    for name in records[0]['models']:
        risks=[r['models'][name] for r in records];summary[name]=coverage([int(r['exception']) for r in risks],confidence)
        summary[name].update(mean_var=float(np.mean([r['var'] for r in risks])),mean_expected_shortfall=float(np.mean([r['expected_shortfall'] for r in risks])),mean_quantile_loss=float(np.mean([(confidence-(r['loss']<p['var']))*(r['loss']-p['var']) for r,p in zip(records,risks)])))
    return records,summary


def snapshot(values,weights,confidence=.99):
    x=matrix(values);w=exposures(weights,x.shape[1]);result={}
    for method in ('sample','diagonal_shrinkage','ewma'):
        cov=covariance(x,method);risk=gaussian_risk(cov,w,confidence);risk['covariance']=cov.tolist();result[method]=risk
    result['historical']=historical_risk(x,w,confidence);return result


def report(dates,names,values,weights,provenance,window=252,confidence=.99,start_date='2019-01-01',end_date='2025-12-31'):
    indices=[i for i,d in enumerate(dates) if start_date<=d<=end_date]
    if not indices:raise ValueError('Requested dates are outside the panel')
    records,summaries=forecasts(values,weights,window,confidence,indices[0],indices[-1]+1)
    # One monthly representative forecast; raw provider return series stays local.
    monthly=[]
    for i,row in enumerate(records):
        d=dates[row['outcome_index']]
        if i==len(records)-1 or dates[records[i+1]['outcome_index']][:7]!=d[:7]:monthly.append(dict(date=d,models=row['models']))
    asof=records[-1]['outcome_index'];lookback=values[asof-window+1:asof+1]
    shocks={'uniform_minus_10_percent':{n:-.1 for n in names},'largest_exposure_minus_25_percent':{names[int(np.argmax(np.abs(weights)))]:-.25}}
    result=dict(schema_version=1,created_at=datetime.now(timezone.utc).isoformat(),code_sha256=implementation_hash(),environment=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform()),provenance=provenance,assets=list(names),weights=list(map(float,weights)),policy=dict(window=window,confidence=confidence,ewma_decay=.94,fixed_diagonal_shrinkage=.2,gaussian_mean_return=0.,exceedance='strict loss > VaR',forecast_timing='trailing observations [t-window,t), scored only after the forecast on t',exposure_convention='fixed exposures reset daily, no transaction costs or compounding; this is forecast evaluation, not an executable portfolio',units='fractional one-day arithmetic loss'),evaluation=dict(first_date=dates[records[0]['outcome_index']],last_date=dates[records[-1]['outcome_index']],observations=len(records),models=summaries),latest_snapshot=dict(asof_date=dates[asof],forecast_horizon='next observation, not a known calendar session',estimators=snapshot(lookback,weights,confidence)),hypothetical_stress=stress(weights,shocks,names),month_end_forecasts=monthly,limitations=['Current-vintage historical returns cannot establish point-in-time or live model quality.','Linear asset exposures only; nonlinear products, funding, liquidity and execution costs are not modeled.','Gaussian tails are an assumption; historical tails are limited to observed window mass.','99% tails in a 252-day window have only 2.52 effective observations.','VaR coverage diagnostics do not validate expected shortfall and may have low power with rare exceptions.','No model was selected or tuned based on evaluation-period coverage; all three prespecified models are reported.'])
    return result,records


def markdown(result):
    evaluation=result['evaluation'];rows=['# Risk forecast evaluation','',f"{evaluation['first_date']} through {evaluation['last_date']} · {evaluation['observations']} one-day outcomes · {result['policy']['confidence']:.0%} confidence.",'','| Model | Exceptions | Expected | Kupiec p | Independence p | Conditional coverage p |','| --- | ---: | ---: | ---: | ---: | ---: |']
    def fmt(x):return 'undefined' if x is None else f'{x:.4g}'
    for name,r in evaluation['models'].items():rows.append(f"| {name} | {r['exceptions']} | {r['expected_exceptions']:.2f} | {fmt(r['kupiec_asymptotic_p'])} | {fmt(r['independence_asymptotic_p'])} | {fmt(r['conditional_coverage_asymptotic_p'])} |")
    rows.extend(['','P-values use asymptotic likelihood-ratio reference distributions. They can be unreliable with sparse exceptions. Non-rejection is not evidence of a valid model. Expected-shortfall forecasts are reported, but no formal ES backtest is implemented.','','## Latest one-day snapshot','','| Estimator | VaR | Expected shortfall |','| --- | ---: | ---: |'])
    for name,r in result['latest_snapshot']['estimators'].items():rows.append(f"| {name} | {r['var']:.3%} | {r['expected_shortfall']:.3%} |")
    rows.extend(['','## Limits','',*['- '+s for s in result['limitations']],'','See `evaluation.json` for policy, source identity, exposures, transition counts, attribution and hypothetical stress scenarios.'])
    return '\n'.join(rows)+'\n'
