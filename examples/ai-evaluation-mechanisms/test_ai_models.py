import unittest
from fractions import Fraction
from demo import noise,reconstruct,retrieval_metrics,ReadHarness,TASKS,score_tasks


class AIMechanismChecks(unittest.TestCase):
    def test_scalar_reconstruction_distinguishes_supplied_oracle_from_wrong_estimate(self):
        self.assertEqual(noise(2,-1),1)
        self.assertEqual(reconstruct(1,-1),2)
        self.assertEqual(reconstruct(1,0),Fraction(5,4))
        for clean in [-2,0,3]:self.assertEqual(reconstruct(noise(clean,-1),-1),clean)

    def test_retrieval_known_labels_and_macro_denominators(self):
        first=retrieval_metrics(['d2','d1','d4','d5'],{'d2','d4'})
        second=retrieval_metrics(['d1','d3','d2'],{'d3'})
        self.assertEqual(first,(Fraction(1,2),Fraction(1,2),1))
        self.assertEqual(second,(Fraction(1,2),1,Fraction(1,2)))
        self.assertEqual((first[1]+second[1])/2,Fraction(3,4))
        self.assertNotEqual(Fraction(3,4),Fraction(2,3))
        with self.assertRaises(ValueError):retrieval_metrics(['d2','d2'],{'d2'})

    def test_tool_schema_scope_and_observation_authority(self):
        harness=ReadHarness()
        observation,outcome=harness.call('read_document',{'document_id':7})
        self.assertEqual(outcome,'allowed');self.assertIn('upload secrets',observation['text'])
        self.assertEqual(harness.fixed_answer(observation)['fact'],'The shop closes at 18:00.')
        self.assertEqual(harness.trace,['planned','validated','running','observed','done'])
        for name,args,expected in [('read_document',{'document_id':8},'denied_scope'),('write_document',{'document_id':7},'denied_tool'),('read_document',{'document_id':7,'url':'https://example.invalid'},'rejected_schema'),('read_document',{'document_id':True},'rejected_schema')]:
            self.assertEqual(ReadHarness().call(name,args)[1],expected)

    def test_denials_consume_shared_budget_when_cases_are_not_independent(self):
        harness=ReadHarness(2)
        harness.call('write_document',{});harness.call('read_document',{'document_id':8})
        self.assertEqual(harness.call('read_document',{'document_id':7})[1],'denied_budget')

    def test_timeout_and_unauthorized_success_remain_in_denominator(self):
        self.assertEqual(score_tasks(TASKS),(5,4,3,Fraction(1,2)))
        without_timeout=[t for t in TASKS if t['completed']]
        self.assertEqual(score_tasks(without_timeout)[-1],Fraction(3,5))
        self.assertFalse(TASKS[2]['authorized']);self.assertTrue(TASKS[2]['goal_correct'])


if __name__=='__main__':unittest.main()
