import math,unittest
import demo
class ContractsTelemetryChecks(unittest.TestCase):
    def test_stale_stub_does_not_cover_provider_shape(self):
        self.assertEqual(demo.contracts()['provider_v2_with_v1_adapter'],'rejected missing status');self.assertEqual(demo.payment_adapter({'state':'paid','amount_cents':5000},2)['amount_cents'],5000)
    def test_invalid_payment_payloads_are_rejected(self):
        for payload in [{},{'status':'pending','amount_cents':5000},{'status':'paid','amount_cents':True}]:
            with self.assertRaises(ValueError):demo.payment_adapter(payload)
    def test_old_and_new_readers_work_before_contract(self):
        r=demo.migration();self.assertEqual(r['fallback_before_backfill'],['Ana','Bo']);self.assertEqual(r['old_reader_before_drop'],r['transitional_reader_before_drop'])
    def test_fallback_must_also_retire_before_column_drop(self):
        r=demo.migration();self.assertEqual(r['retired_code_fails_after_drop'],['old reader','transitional fallback']);self.assertEqual(r['final_reader_after_drop'],['Ana','Bo','Cy'])
    def test_dual_writer_must_retire_before_column_drop(self):
        r=demo.migration();self.assertEqual(r['dual_writer_after_drop'],'rejected retired name column');self.assertEqual(r['final_writer_after_drop'],'Dee');self.assertEqual(r['main_rows_after_rolled_back_probe'],3)
    def test_error_rate_and_quantile_definition(self):
        r=demo.telemetry();self.assertEqual(r['error_fraction'],.2);self.assertEqual(r['nearest_rank_p95_ms'],1500);self.assertEqual(sum(r['sequential_breakdown_ms'].values()),r['root_ms'])
    def test_percentile_changes_with_inputs(self):
        self.assertEqual(demo.summarize([10,20],[True,True]),{'error_fraction':0,'nearest_rank_p95_ms':20})
        with self.assertRaises(ValueError):demo.summarize([],[])
    def test_temperature_and_sample_boundaries(self):
        p=demo.softmax([math.log(6),math.log(3),0]);self.assertAlmostEqual(p[0],.6);self.assertEqual(demo.sample(p,.65),'B');self.assertEqual(demo.sample([.1,.2,.7],.50),'EOS');self.assertGreater(demo.softmax([math.log(6),math.log(3),0],2)[2],p[2])
    def test_invalid_temperature_and_draw(self):
        with self.assertRaises(ValueError):demo.softmax([1,2,3],0)
        with self.assertRaises(ValueError):demo.sample([.6,.3,.1],1)
