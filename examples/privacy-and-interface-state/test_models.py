import math,unittest
import demo
class PrivacyInterfaceChecks(unittest.TestCase):
    def test_allowlist_excludes_credentials_and_unneeded_fields(self):
        r=demo.logging()['allowlisted_record'];self.assertEqual(set(r),{'timestamp','event','actor','result','request_id'});self.assertEqual(r['actor'],'u17');self.assertNotIn('fake-token',demo.canonical(r));self.assertNotIn('forged',demo.canonical(r))
    def test_tamper_requires_separately_trusted_digest(self):
        r=demo.logging();self.assertFalse(r['tampered_matches_trusted_digest']);self.assertNotEqual(demo.chain([{'x':1}]),demo.chain([{'x':2}]))
    def test_name_removal_does_not_remove_linkage(self):
        r=demo.privacy();self.assertEqual(r['matches_for_zip02139_age29'],1);self.assertEqual(r['diabetes_counts'],[2,3])
    def test_density_ratio_and_composition_are_distribution_math(self):
        r=demo.privacy();self.assertAlmostEqual(r['common_output_2_density_ratio'],math.e);self.assertEqual(r['fixed_illustrative_noisy_outputs'],[2.4,2.8]);self.assertFalse(r['implements_private_randomized_release']);self.assertEqual(r['two_release_basic_epsilon_bound'],2)
    def test_timeout_reconciliation_keeps_one_effect(self):
        r=demo.interface();self.assertEqual(r['created_orders'],1);self.assertEqual(r['reconciled_order'],8);self.assertEqual(r['changed_payload_same_operation'],'rejected');self.assertIn('timeout_unknown',r['states'])
    def test_new_operation_is_a_new_effect(self):
        ledger=demo.OrderLedger();self.assertEqual(ledger.submit('one',{'x':1}),8);self.assertEqual(ledger.submit('two',{'x':1}),9);self.assertEqual(ledger.count(),2);ledger.db.close()
    def test_inverse_hit_and_non_hit(self):
        self.assertEqual(demo.to_display(10,5),(90,70));self.assertEqual(demo.to_local(90,70),(10,5));self.assertTrue(demo.hit(90,70));self.assertEqual(demo.to_local(50,70),(10,25));self.assertFalse(demo.hit(50,70))
    def test_boundaries_and_singular_transform(self):
        self.assertTrue(demo.hit(*demo.to_display(40,20)));self.assertFalse(demo.hit(*demo.to_display(41,20)))
        with self.assertRaises(ValueError):demo.to_local(90,70,0)
