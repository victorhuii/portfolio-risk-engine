"""Asymptotic VaR diagnostics; no formal expected-shortfall test is claimed."""
import math
import numpy as np
from riskengine.core import confidence_value


def bernoulli_log(success,total,p):
    if not 0<=success<=total or not 0<=p<=1:raise ValueError('Invalid binomial likelihood inputs')
    result=0.
    if success:
        if p==0:return -math.inf
        result+=success*math.log(p)
    if total-success:
        if p==1:return -math.inf
        result+=(total-success)*math.log1p(-p)
    return result


def coverage(exceptions,confidence=.99):
    confidence=confidence_value(confidence);raw=np.asarray(exceptions)
    if raw.ndim!=1 or len(raw)<2 or raw.dtype.kind not in 'biu' or not np.isin(raw,[0,1]).all():raise ValueError('Expected binary exception sequence')
    hit=raw.astype(int);n=len(hit);count=int(hit.sum());p=1-confidence
    uc=max(0.,2*(bernoulli_log(count,n,count/n)-bernoulli_log(count,n,p)))
    table=np.zeros((2,2),dtype=int)
    for before,after in zip(hit[:-1],hit[1:]):table[before,after]+=1
    row0=int(table[0].sum());row1=int(table[1].sum());ind=None;indp=None;cc=None;ccp=None;reason=None
    if not row0 or not row1:reason='Both previous-state classes are required; independence and conditional coverage are undefined.'
    else:
        total=n-1;ones=int(table[:,1].sum());pooled=ones/total
        unrestricted=bernoulli_log(int(table[0,1]),row0,float(table[0,1]/row0))+bernoulli_log(int(table[1,1]),row1,float(table[1,1]/row1))
        null=bernoulli_log(ones,total,pooled);ind=max(0.,2*(unrestricted-null));indp=math.erfc(math.sqrt(ind/2));cc=uc+ind;ccp=math.exp(-cc/2)
    return dict(observations=n,exceptions=count,expected_exceptions=n*p,exception_rate=count/n,confidence=confidence,kupiec_lr=uc,kupiec_asymptotic_p=math.erfc(math.sqrt(uc/2)),transition_counts=table.tolist(),christoffersen_independence_lr=ind,independence_asymptotic_p=indp,conditional_coverage_lr=cc,conditional_coverage_asymptotic_p=ccp,undefined_reason=reason,limits='Asymptotic chi-square diagnostics may be unreliable for sparse hits; non-rejection does not validate a model. Ties are not exceptions (strict loss > VaR). No ES backtest is performed.')
