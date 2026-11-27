import math
from statistics import NormalDist
import unittest
import numpy as np
from riskengine.core import covariance,volatility_risk,gaussian_risk,historical_risk,stress


class CoreTests(unittest.TestCase):
    def test_covariance_independent_numpy_references(self):
        x=np.random.default_rng(42).normal(size=(80,4));np.testing.assert_allclose(covariance(x),np.cov(x,rowvar=False),atol=1e-14)
        a=.94**np.arange(len(x)-1,-1,-1);np.testing.assert_allclose(covariance(x,'ewma'),np.cov(x,rowvar=False,aweights=a),atol=1e-14)
        sample=np.cov(x,rowvar=False);np.testing.assert_allclose(covariance(x,'diagonal_shrinkage',shrinkage=.2),.8*sample+.2*np.diag(np.diag(sample)),atol=1e-14)

    def test_euler_gradient_reconciles_for_signed_exposures(self):
        x=np.random.default_rng(3).normal(size=(100,4))*.02;cov=covariance(x);w=np.array([.5,.5,-.2,.2]);r=volatility_risk(cov,w);gradient=[]
        for j in range(len(w)):
            h=np.zeros(len(w));h[j]=1e-6
            gradient.append((math.sqrt((w+h)@cov@(w+h))-math.sqrt((w-h)@cov@(w-h)))/2e-6)
        np.testing.assert_allclose(r['components'],w*gradient,rtol=1e-7);self.assertAlmostEqual(r['component_sum'],r['volatility'],14)

    def test_singular_zero_and_invalid_covariance(self):
        x=np.ones((40,3));r=gaussian_risk(covariance(x),[.2,.3,.5]);self.assertEqual(r['var'],0);self.assertIsNone(r['condition_number'])
        singular=covariance(np.tile(np.arange(20)[:,None],(1,3)));self.assertIsNone(volatility_risk(singular,[1,0,0])['condition_number'])
        for cov in ([[1,2],[2,1]],[[1,0],[1,1]],[[float('nan')]]):
            with self.assertRaises(ValueError):volatility_risk(cov,[.5,.5] if len(cov)==2 else [1])

    def test_fractional_tail_and_var_hand_calculation(self):
        # Losses 1,2,3,4: 62.5% confidence means top mass 1.5.
        x=-np.array([[1],[2],[3],[4]],float)
        r=historical_risk(x,[1],.625);self.assertEqual(r['var'],3);self.assertAlmostEqual(r['expected_shortfall'],(4+.5*3)/1.5)
        self.assertAlmostEqual(r['component_sum'],r['expected_shortfall'])

    def test_tied_tail_components_are_symmetric_and_permutation_invariant(self):
        x=np.array([[-.1,0],[0,-.1],[.1,.1]])
        r=historical_risk(x,[.5,.5],.8);np.testing.assert_allclose(r['components'],[.025,.025])
        for perm in ([2,1,0],[1,0,2]):np.testing.assert_allclose(historical_risk(x[perm],[.5,.5],.8)['components'],r['components'])

    def test_historical_es_is_tail_quantile_integral_and_cash_can_gain(self):
        rng=np.random.default_rng(8);x=rng.normal(size=(47,3))*.02;w=np.array([.8,-.3,.5]);r=historical_risk(x,w,.95)
        # Fine uniform quantile integration, independent of boundary-weight code.
        q=np.linspace(.95,1,200001,endpoint=False)+.05/400002
        integral=np.quantile(-(x@w),q,method='inverted_cdf').mean()
        self.assertAlmostEqual(r['expected_shortfall'],integral,places=6)
        self.assertAlmostEqual(r['component_sum'],r['expected_shortfall'],14)
        gain=historical_risk(np.ones((10,2))*.01,[.5,.5]);self.assertLess(gain['var'],0);self.assertLess(gain['expected_shortfall'],0)

    def test_gaussian_tail_against_simulation(self):
        rng=np.random.default_rng(17);sample=rng.normal(.001,.02,600000);risk=gaussian_risk([[.02**2]],[1],.975,mean_return=.001)
        losses=-sample;q=np.quantile(losses,.975);es=losses[losses>=q].mean()
        self.assertAlmostEqual(risk['var'],q,delta=.0003);self.assertAlmostEqual(risk['expected_shortfall'],es,delta=.0003)
        self.assertAlmostEqual(risk['var'],-.001+.02*NormalDist().inv_cdf(.975),14)

    def test_stress_signed_contributions(self):
        r=stress([1,-.5],{'shock':{'long':-.1,'short':-.2}},['long','short'])[0];self.assertAlmostEqual(r['return_fraction'],0);self.assertTrue(r['hypothetical'])
        with self.assertRaises(ValueError):stress([1],{'typo':{'other':-.1}},['asset'])

    def test_invalid_inputs(self):
        for values in ([1,2],[[1,float('inf')]],[[1,2]]):
            with self.assertRaises(ValueError):covariance(values)
        for confidence in (.5,1,float('nan'),True):
            with self.assertRaises(ValueError):historical_risk([[.1],[.2]],[1],confidence)
        with self.assertRaises(ValueError):historical_risk([[1,2],[3,4]],[1])
        with self.assertRaises(ValueError):gaussian_risk([[1]],[11])
        for method,kwargs in [('ewma',{'decay':1}),('diagonal_shrinkage',{'shrinkage':-1})]:
            with self.assertRaises(ValueError):covariance([[1],[2]],method,**kwargs)
