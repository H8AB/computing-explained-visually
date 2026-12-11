import unittest
from demo import H,Z,gate,probabilities,observed_then_H,execute_fixed_source,select_orders,ORDERS,timezone_cases


class StatesTimeChecks(unittest.TestCase):
    def test_interference_restores_basis_and_phase_changes_output(self):
        for state in [(1,0),(0,1)]:
            recovered=gate(H,gate(H,state))
            for actual,expected in zip(recovered,state):self.assertAlmostEqual(actual,expected,places=12)
            for matrix in [H,Z]:self.assertAlmostEqual(sum(probabilities(gate(matrix,state))),1,places=12)
        final=probabilities(gate(H,gate(Z,gate(H,(1,0)))))
        self.assertAlmostEqual(final[0],0,places=12);self.assertAlmostEqual(final[1],1,places=12)

    def test_intermediate_measurement_has_different_mixture(self):
        for value in observed_then_H():self.assertAlmostEqual(value,.5,places=12)

    def test_fixed_source_is_parsed_compiled_and_executed(self):
        self.assertEqual(execute_fixed_source(),dict(expression_type='BinOp',operator_type='Add',stdout='12\n',values=(7,5)))

    def test_short_circuit_and_threshold_boundaries(self):
        chosen,trace=select_orders(ORDERS);self.assertEqual(chosen,['B']);self.assertIsNone(trace[0]['average_cents'])
        self.assertEqual([row['average_cents'] for row in trace[1:]],[600,400])
        self.assertEqual(select_orders([('low',2,999),('at',2,1000),('above',2,1001)])[0],['at','above'])
        with self.assertRaises(ValueError):select_orders([('bad',True,500)])

    def test_time_zone_offsets_folds_and_utc_elapsed(self):
        result=timezone_cases();self.assertEqual(result['shanghai'],'2026-12-12T07:30:00+08:00')
        self.assertEqual(result['new_york'],['2026-11-01T01:30:00-04:00','2026-11-01T01:30:00-05:00'])
        self.assertEqual(result['folds'],[0,1]);self.assertEqual(result['utc_elapsed_seconds'],3600);self.assertTrue(result['same_wall_label'])


if __name__=='__main__':unittest.main()
