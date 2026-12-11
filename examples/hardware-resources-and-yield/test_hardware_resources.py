import unittest
from fractions import Fraction as F
from demo import requests,mux,register_trace,cache_trace,yield_model


class HardwareResourceChecks(unittest.TestCase):
    def test_completion_clocks_and_finite_batch_denominators(self):
        one,two=requests(1),requests(2)
        self.assertEqual(one,dict(completions_ms=[50,100,150,200],waits_ms=[0,50,100,150],batch_requests_per_second=20,mean_latency_ms=125))
        self.assertEqual(two,dict(completions_ms=[50,50,100,100],waits_ms=[0,0,50,50],batch_requests_per_second=40,mean_latency_ms=75))
        self.assertTrue(all(f-s==50 for x in [one,two] for s,f in zip(x['waits_ms'],x['completions_ms'])))

    def test_mux_exhaustive_truth_table_and_register_storage(self):
        for s in [0,1]:
            for a in [0,1]:
                for b in [0,1]:self.assertEqual(mux(s,a,b),a if s==0 else b)
        trace=register_trace();self.assertEqual([(x['combinational'],x['stored']) for x in trace],[(1,0),(1,1),(0,1),(0,0)])
        with self.assertRaises(ValueError):mux(2,0,1)

    def test_same_capacity_different_mapping_and_hits(self):
        direct,two=cache_trace(1),cache_trace(2)
        self.assertEqual([x['hit'] for x in direct],[False]*4);self.assertEqual([x['hit'] for x in two],[False,False,True,True])
        self.assertEqual([x['tag'] for x in direct],[0,1,0,1]);self.assertEqual([x['tag'] for x in two],[0,2,0,2])
        self.assertTrue(all(x['set']==0 and x['offset']==0 for x in direct+two))
        self.assertEqual([x['block'] for x in cache_trace(1,[15,16])],[0,1])

    def test_lru_updates_recency_before_eviction(self):
        trace=cache_trace(2,[0,64,0,128],capacity_lines=4)
        self.assertEqual(trace[-1]['evicted'],4);self.assertEqual(trace[-1]['set_lru_to_mru'],[0,8])

    def test_yield_and_cost_conservation_and_separate_bottleneck(self):
        x=yield_model();self.assertEqual((x['good_dies'],x['package_attempts'],x['expected_good_packages']),(3200,800,720))
        self.assertEqual(x['total_usd'],240000);self.assertEqual(x['expected_usd_per_good'],F(1000,3))
        capped=yield_model(500);self.assertEqual(capped['expected_good_packages'],450);self.assertNotIn('expected_usd_per_good',capped)


if __name__=='__main__':unittest.main()
