import unittest
from itertools import product
from worked import (eligible, growth, similarity, spam_counts, train, wilson,
                    counter, encode, decode, lengths, FIXED, PREFIX)


class MathTests(unittest.TestCase):
    def test_filter_order(self):
        self.assertEqual(eligible(set('AB'),set('BC'),{'C'},'CDBA',2), (['A','B'],['B','A'],[]))

    def test_archived_public(self):
        self.assertEqual(eligible(set('AB'),set('BC'),set('AC'),'CDBA',2)[0], ['B'])

    def test_work(self):
        self.assertEqual([growth(n)[:3] for n in (8,16)], [(8,24,64),(16,64,256)])

    def test_memory(self):
        self.assertEqual([growth(n)[3] for n in (1024,2048)], [2,8])

    def test_ranking(self):
        self.assertEqual(similarity([(2,0),(3,4)],(1,0)),[(2,1),(3,.6)])

    def test_zero(self):
        self.assertEqual(similarity([(0,0)],(1,0)),[(0,None)])

    def test_review(self):
        hits, false, precision, minutes = spam_counts(10)
        self.assertEqual((hits, false, precision*12, minutes),(9,99,1,54))

    def test_base_rate(self):
        self.assertEqual(spam_counts(100)[:3],(90,90,.5))

    def test_descent(self):
        self.assertEqual(train(.25,3),[(6,8,16),(4,4,4),(3,2,1),(2.5,1,.25)])

    def test_overshoot(self):
        self.assertEqual(train(1,2),[(6,8,16),(-2,-8,16),(6,8,16)])

    def test_samples(self):
        self.assertEqual(wilson(8,10),(49,94.3))
        self.assertEqual(wilson(800,1000),(77.4,82.4))

    def test_invariant(self):
        self.assertEqual(list(counter([3,5,2])),[(0,0,3),(1,3,2),(2,8,1),(3,10,0)])

    def test_empty_and_duplicate(self):
        self.assertEqual(list(counter([])),[(0,0,0)])
        self.assertEqual(list(counter([3,3,5,2]))[-1],(4,13,0))

    def test_prefix(self):
        for code in FIXED, PREFIX:
            for seq in product('ABC',repeat=4):
                self.assertEqual(decode(encode(seq,code),code),''.join(seq))
        self.assertEqual(encode('ABAC',PREFIX),'010011')
        self.assertEqual(encode('ABAC',FIXED),'00010010')

    def test_ambiguous_or_truncated(self):
        with self.assertRaises(ValueError):
            decode('01',dict(A='0',B='01',C='1'))
        with self.assertRaises(ValueError):
            decode('1',PREFIX)

    def test_entropy(self):
        self.assertEqual(lengths(dict(A=.5,B=.25,C=.25)),(1.5,1.5))
        self.assertEqual(lengths(dict.fromkeys('ABC',1/3)),(1.585,1.667))
