from decimal import Decimal
import unittest
import demo
class EconomicsEvidenceChecks(unittest.TestCase):
    def test_fixed_and_variable_costs_can_outgrow_revenue(self):
        a=demo.costs(10000);b=demo.costs(20000);self.assertEqual((a['cost_cny'],a['surplus_cny'],a['average_cost_cny_per_request']),('1800','200','0.18'));self.assertEqual((b['cost_cny'],b['surplus_cny'],b['average_cost_cny_per_request']),('2100','-100','0.105'))
    def test_whole_request_boundary_is_not_exact_break_even(self):
        self.assertEqual(demo.pricing()['max_whole_requests_without_loss'],16666);self.assertEqual(demo.costs(16666)['surplus_cny'],'0.02');self.assertEqual(demo.costs(16667)['surplus_cny'],'-0.01')
    def test_zero_and_invalid_request_counts(self):
        self.assertIsNone(demo.costs(0)['average_cost_cny_per_request'])
        with self.assertRaises(ValueError):demo.costs(-1)
    def test_finite_access_checks_are_not_a_certification(self):
        r=demo.accessibility();self.assertEqual((r['before_passed'],r['after_passed']),(2,4));self.assertFalse(r['actual_accessibility_audit']);self.assertIsNone(r['energy_or_carbon_measurements'])
    def test_equal_numeric_contrasts_have_different_evidence_designs(self):
        r=demo.causal();self.assertEqual(r['fictional_self_selected']['difference_percentage_points'],20);self.assertEqual(r['separate_fictional_random_assignment']['difference_percentage_points'],20);self.assertFalse(r['actual_experiment'])
    def test_success_rate_cannot_exceed_population(self):
        with self.assertRaises(ValueError):demo.difference(11,10,6,10)
    def test_failed_case_or_missing_operational_gate_blocks(self):
        gates={'retention':True,'schema':True,'auth':True};self.assertEqual(demo.migration_gate([True,False,True],gates),'blocked');self.assertEqual(demo.migration_gate([True]*3,dict(gates,auth=False)),'blocked');self.assertEqual(demo.migration_gate([True]*3,{'schema':True}),'blocked')
    def test_canary_and_service_availability_are_separate(self):
        r=demo.lifecycle();self.assertEqual((r['fixed_decision'],r['after_successful_canary']),('canary','promote'));self.assertEqual(demo.route(False,False),'refuse: no approved available route');self.assertEqual(demo.route(False,True),'approved replacement')
