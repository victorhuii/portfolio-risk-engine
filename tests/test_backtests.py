import math
import unittest
import numpy as np
from riskengine.backtests import coverage
from riskengine.study import forecasts


class BacktestTests(unittest.TestCase):
    def test_kupiec_independent_likelihood(self):
        sequence=[0]*90+[1]*10;r=coverage(sequence,.95)
        likelihood_null=.95**90*.05**10;likelihood_best=.9**90*.1**10
        expected=-2*math.log(likelihood_null/likelihood_best)
        self.assertAlmostEqual(r['kupiec_lr'],expected,12)
        self.assertAlmostEqual(r['kupiec_asymptotic_p'],math.erfc(math.sqrt(expected/2)),12)

    def test_clustered_exceptions_trigger_independence(self):
        clustered=coverage([0]*180+[1]*20,.9);dispersed=coverage(([0]*9+[1])*20,.9)
        self.assertAlmostEqual(clustered['kupiec_lr'],dispersed['kupiec_lr'])
        self.assertLess(clustered['independence_asymptotic_p'],.001)
        self.assertGreater(dispersed['independence_asymptotic_p'],clustered['independence_asymptotic_p'])
        self.assertAlmostEqual(clustered['conditional_coverage_lr'],clustered['kupiec_lr']+clustered['christoffersen_independence_lr'])
        self.assertEqual(sum(map(sum,clustered['transition_counts'])),199)

    def test_no_hits_all_hits_and_zero_transition_cells(self):
        for seq in ([0]*100,[1]*100):
            r=coverage(seq);self.assertTrue(math.isfinite(r['kupiec_lr']));self.assertIsNone(r['independence_asymptotic_p']);self.assertIsNone(r['conditional_coverage_asymptotic_p'])
        self.assertTrue(math.isfinite(coverage([0,1]*50,.9)['christoffersen_independence_lr']))
        for seq in ([0,2],[0.,1.],[False]):
            with self.assertRaises(ValueError):coverage(seq)

    def test_future_outcome_changes_cannot_change_current_forecast(self):
        rng=np.random.default_rng(33);x=rng.normal(0,.01,(130,3));w=[.3,.3,.4]
        baseline,_=forecasts(x,w,window=40,start=80,end=90)
        changed=x.copy();changed[85:]*=8;mutated,_=forecasts(changed,w,window=40,start=80,end=90)
        for before,after in zip(baseline[:6],mutated[:6]):
            for model in before['models']:
                self.assertEqual(before['models'][model]['var'],after['models'][model]['var']);self.assertEqual(before['models'][model]['expected_shortfall'],after['models'][model]['expected_shortfall'])
        self.assertNotEqual(baseline[6]['models']['sample_gaussian']['var'],mutated[6]['models']['sample_gaussian']['var'])
        self.assertEqual(baseline[0]['training_start'],40);self.assertEqual(baseline[0]['training_end'],79)

    def test_strict_exception_ties(self):
        records,summary=forecasts(np.zeros((100,2)),[.5,.5],window=40)
        for model in summary:self.assertEqual(summary[model]['exceptions'],0)
        self.assertTrue(all(r['loss']==0 for r in records))
