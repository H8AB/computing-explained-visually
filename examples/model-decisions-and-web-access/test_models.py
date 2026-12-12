import unittest
import demo
class ModelAccessChecks(unittest.TestCase):
    def test_thresholds_change_error_mix(self):
        a=demo.confusion(demo.SCORES,demo.LABELS,.5);b=demo.confusion(demo.SCORES,demo.LABELS,.7)
        self.assertEqual([a[k] for k in ['TP','FP','FN','TN']],[3,1,1,3]);self.assertEqual([b[k] for k in ['TP','FP','FN','TN']],[2,1,2,3]);self.assertEqual((a['precision'],a['recall']),(.75,.75));self.assertAlmostEqual(b['precision'],2/3)
    def test_empty_prediction_does_not_invent_precision(self):
        self.assertIsNone(demo.confusion([.1],[1],.5)['precision'])
    def test_brier_and_finite_bin(self):
        r=demo.classification();self.assertEqual(r['brier'],.175);self.assertEqual(r['high_score_bin']['size'],3);self.assertAlmostEqual(r['high_score_bin']['mean_prediction'],.8);self.assertAlmostEqual(r['high_score_bin']['observed_positive_fraction'],2/3)
    def test_distillation_gradient_and_storage_are_separate(self):
        r=demo.distillation();self.assertEqual(r['soft_target_cross_entropy_nats'],.828631);self.assertEqual(r['unit_temperature_logit_gradient'],[-.1,.1,0]);self.assertEqual(r['separate_storage_example']['float32_weight_bytes'],32);self.assertEqual(r['separate_storage_example']['int8_weight_bytes'],8)
    def test_matching_distributions_have_zero_logit_gradient(self):
        self.assertEqual(demo.distillation((.5,.5),(.5,.5))['unit_temperature_logit_gradient'],[0,0])
    def test_authentication_does_not_authorize_other_records(self):
        self.assertTrue(demo.authorize('alice','read','inv7'));self.assertFalse(demo.authorize('alice','read','inv8'));self.assertFalse(demo.authorize('alice','delete','inv7'));self.assertTrue(demo.authorize('admin','delete','inv8'))
    def test_unknown_user_action_record_default_to_denial(self):
        for args in [(None,'read','inv7'),('admin','export','inv7'),('admin','read','missing')]:self.assertFalse(demo.authorize(*args))
    def test_session_origin_and_token_are_separate_checks(self):
        r=demo.sessions();self.assertEqual([r[k] for k in ['valid','missing_token','wrong_origin','no_session','GET_mutation']],[200,403,403,401,405])
