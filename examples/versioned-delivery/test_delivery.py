import unittest
from demo import total,git_merge_trace,canary_gate,compatible_release


class DeliveryChecks(unittest.TestCase):
    def test_actual_merge_parents_and_semantic_resolution(self):
        trace=git_merge_trace()
        self.assertTrue(trace['two_expected_parents'])
        self.assertTrue(trace['clean_merge_left_stale_guide'])
        self.assertTrue(trace['guide_consistent'])
        self.assertEqual(trace['threshold'],6000)

    def test_oracle_kills_boundary_mutation(self):
        self.assertEqual([total(x) for x in [0,5999,6000,6001]],[0,6499,6000,6001])
        self.assertNotEqual(total(6000,inclusive=False),6000)
        for value in [-1,True,6000.0,'6000',None]:
            with self.assertRaises(ValueError):total(value)

    def test_gate_window_and_boundary(self):
        self.assertTrue(canary_gate(2,100));self.assertFalse(canary_gate(3,100))
        for bad in [(8,99),(101,100),(-1,100)]:
            with self.assertRaises(ValueError):canary_gate(*bad)

    def test_rollback_requires_configuration_and_schema(self):
        self.assertTrue(compatible_release('A','A','C1','C1',1,{1}))
        self.assertFalse(compatible_release('A','A','C2','C1',1,{1}))
        self.assertFalse(compatible_release('A','A','C1','C1',2,{1}))
        self.assertFalse(compatible_release('B','A','C1','C1',1,{1}))


if __name__=='__main__':unittest.main()
