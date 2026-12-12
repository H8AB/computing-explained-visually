import unittest
import demo
class InteractionEvidenceChecks(unittest.TestCase):
    def test_microtask_checkpoint_precedes_timer_in_assigned_model(self):self.assertEqual(demo.event_order(),['A','B','P','T'])
    def test_elapsed_time_handles_missed_frame(self):
        self.assertEqual(demo.elapsed_positions([0,16,48]),[0,1.6,4.8]);self.assertEqual(demo.elapsed_positions([100,200]),[0,10]);self.assertEqual(demo.timing()['fixed_per_callback_positions_px'],[0,1.6,3.2])
    def test_same_successful_median_does_not_imply_same_completion_rate(self):
        r=demo.usability();a=r['fictional_A'];b=r['fictional_B'];self.assertEqual((a['success_count'],b['success_count']),(3,4));self.assertEqual((a['successful_median_seconds'],b['successful_median_seconds']),(50,50));self.assertFalse(r['actual_participant_study'])
    def test_no_success_median_is_undefined(self):self.assertIsNone(demo.summarize([30],[False])['successful_median_seconds'])
    def test_byte_change_breaks_binding_but_AI_edit_can_have_record(self):
        r=demo.credentials();self.assertIn('matches',r['declared_AI_edit']);self.assertEqual(r['changed_bytes_old_record'],'byte binding mismatch');self.assertIn('absent',r['removed_credentials'])
    def test_matching_digest_does_not_supply_trust(self):self.assertEqual(demo.provenance(b'x',{'sha256':demo.digest(b'x')},False),'untrusted verification result')
    def test_outage_degrades_to_retrieval_not_fabricated_generation(self):
        self.assertEqual(demo.service_route(False)['answer'],'source excerpts only');self.assertNotIn('model API',demo.service_route(False)['runtime_path']);self.assertEqual(demo.service_route(True,False)['mode'],'unavailable')
