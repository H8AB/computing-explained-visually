import itertools,unittest
from demo import counts,divide,match_abb,diagonal_table


class SpecificationChecks(unittest.TestCase):
    def test_representation_and_case_policy(self):
        x=counts('red blue red');self.assertEqual((x['bytes'],x['tokens'],x['counts']),(12,3,{'red':2,'blue':1}))
        self.assertEqual(counts('red red blue')['counts'],x['counts'])
        self.assertEqual(counts('Red red')['counts'],{'Red':1,'red':1})
        self.assertEqual(counts('红')['bytes'],3)
        self.assertEqual(counts('')['counts'],{})

    def test_division_invariant_decrease_and_independent_result(self):
        for a in range(101):
            for b in range(1,16):
                q,r,trace=divide(a,b);self.assertEqual((q,r),divmod(a,b))
                self.assertTrue(all(a==b*x+y and y>=0 for x,y in trace))
                self.assertTrue(all(after[1]==before[1]-b for before,after in zip(trace,trace[1:])))
                self.assertEqual(len(trace),q+1)

    def test_preconditions_reject_before_loop(self):
        for args in [(17,0),(-1,5),(True,5),(17,False),(17,2.5)]:
            with self.assertRaises(ValueError):divide(*args)

    def test_dfa_against_independent_suffix_property(self):
        for n in range(9):
            for letters in itertools.product('ab',repeat=n):
                text=''.join(letters);self.assertEqual(match_abb(text)[0],text.endswith('abb'))
        self.assertEqual(match_abb('aabb'),(True,[0,1,1,2,3]))
        self.assertEqual(match_abb('abba'),(False,[0,1,2,3,1]))
        with self.assertRaises(ValueError):match_abb('abc')

    def test_symbolic_table_covers_both_assumed_answers(self):
        rows=diagonal_table();self.assertEqual([x['assumed_prediction'] for x in rows],[True,False])
        self.assertEqual([x['defined_D_halts'] for x in rows],[False,True])
        self.assertTrue(all(not x['prediction_correct'] for x in rows))


if __name__=='__main__':unittest.main()
