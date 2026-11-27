"""Finite-sample linear portfolio risk, with explicit units and conventions."""
from statistics import NormalDist
import math
import numpy as np


def matrix(values, minimum=2):
    x=np.asarray(values,dtype=float)
    if x.ndim!=2 or x.shape[0]<minimum or not 1<=x.shape[1]<=100 or not np.isfinite(x).all():raise ValueError('Expected finite observation-by-asset matrix')
    return x


def exposures(values,assets):
    w=np.asarray(values,dtype=float)
    if w.shape!=(assets,) or not np.isfinite(w).all() or np.abs(w).sum()>10:raise ValueError('Expected aligned finite exposures with gross exposure at most 10')
    return w


def confidence_value(value):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not .5<float(value)<1:raise ValueError('Confidence must be strictly between .5 and 1')
    return float(value)


def covariance(values,method='sample',shrinkage=.2,decay=.94):
    x=matrix(values);n=len(x)
    if method=='ewma':
        if not 0<decay<1:raise ValueError('EWMA decay must be in (0,1)')
        weights=decay**np.arange(n-1,-1,-1,dtype=float);weights/=weights.sum();centered=x-weights@x
        denominator=1-float(weights@weights)
        if denominator<=1e-12:raise ValueError('Degenerate EWMA effective sample size')
        cov=(centered*weights[:,None]).T@centered/denominator
    elif method in ('sample','diagonal_shrinkage'):
        centered=x-x.mean(axis=0);cov=centered.T@centered/(n-1)
        if method=='diagonal_shrinkage':
            if not 0<=shrinkage<=1:raise ValueError('Shrinkage must be in [0,1]')
            cov=(1-shrinkage)*cov+shrinkage*np.diag(np.diag(cov))
    else:raise ValueError('Unknown covariance method')
    return (cov+cov.T)/2


def validate_covariance(values):
    cov=np.asarray(values,float)
    if cov.ndim!=2 or cov.shape[0]!=cov.shape[1] or not 1<=len(cov)<=100 or not np.isfinite(cov).all():raise ValueError('Expected finite square covariance matrix')
    scale=max(float(np.max(np.abs(cov))),1e-15)
    if not np.allclose(cov,cov.T,atol=scale*1e-10,rtol=0):raise ValueError('Asymmetric covariance')
    eigen=np.linalg.eigvalsh(cov)
    if eigen.min()<-scale*1e-10:raise ValueError('Covariance is not positive semidefinite')
    return cov,eigen


def volatility_risk(covariance_matrix,weights):
    cov,eigen=validate_covariance(covariance_matrix);w=exposures(weights,len(cov));variance=float(w@cov@w)
    sigma=math.sqrt(max(0.,variance))
    components=w*(cov@w)/sigma if sigma>1e-15 else np.zeros_like(w)
    return dict(volatility=sigma,components=components.tolist(),component_sum=float(components.sum()),minimum_eigenvalue=float(eigen.min()),condition_number=float(eigen.max()/eigen.min()) if eigen.min()>max(eigen.max(),1e-30)*1e-12 else None,gross_exposure=float(np.abs(w).sum()),net_exposure=float(w.sum()))


def gaussian_risk(covariance_matrix,weights,confidence=.99,mean_return=0.):
    confidence=confidence_value(confidence)
    if not np.isfinite(mean_return):raise ValueError('Mean return must be finite')
    risk=volatility_risk(covariance_matrix,weights);sigma=risk['volatility'];z=NormalDist().inv_cdf(confidence)
    phi=math.exp(-z*z/2)/math.sqrt(2*math.pi)
    risk.update(var=-float(mean_return)+sigma*z,expected_shortfall=-float(mean_return)+sigma*phi/(1-confidence),confidence=confidence,mean_return=float(mean_return),method='Gaussian loss, arithmetic returns')
    return risk


def historical_risk(values,weights,confidence=.99):
    x=matrix(values,minimum=1);w=exposures(weights,x.shape[1]);confidence=confidence_value(confidence)
    losses=-(x@w);n=len(losses);ordered=np.sort(losses);index=max(0,min(n-1,math.ceil(confidence*n)-1));var=float(ordered[index])
    mass=n*(1-confidence)
    # Integral of the empirical quantile over its worst tail. A symmetric boundary
    # distributes probability across ties, keeping component attribution invariant
    # to the order of otherwise identical-loss observations.
    descending=np.sort(losses)[::-1];boundary=float(descending[min(n-1,math.ceil(mass)-1)])
    above=losses>boundary;equal=losses==boundary;tail=np.zeros(n);tail[above]=1
    residual=mass-float(above.sum());tail[equal]=residual/int(equal.sum())
    components=(-x*w).T@tail/mass;es=float(losses@tail/mass)
    return dict(var=var,expected_shortfall=es,components=components.tolist(),component_sum=float(components.sum()),confidence=confidence,observations=n,effective_tail_observations=mass,var_quantile='left inverse empirical CDF',es_convention='integral of empirical quantile; fractional boundary mass shared across ties',gross_exposure=float(np.abs(w).sum()),net_exposure=float(w.sum()))


def stress(weights,shocks,names):
    w=exposures(weights,len(names));result=[]
    if len(set(names))!=len(names):raise ValueError('Asset names must be unique')
    for scenario,changes in shocks.items():
        if not isinstance(scenario,str) or not scenario or not isinstance(changes,dict) or set(changes)-set(names):raise ValueError('Invalid named scenario or unknown asset')
        r=np.array([changes.get(name,0.) for name in names],float)
        if not np.isfinite(r).all() or (r<-1).any() or (r>10).any():raise ValueError('Invalid fractional asset shock')
        contribution=w*r;result.append(dict(name=scenario,return_fraction=float(contribution.sum()),loss_fraction=float(-contribution.sum()),return_components=contribution.tolist(),hypothetical=True))
    return result
