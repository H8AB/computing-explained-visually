import itertools
import unittest
import programs
from programs import Parser, ToyHashTable, checked_sum_down, evaluate, reserve_checked, tokenize


class ProgramTests(unittest.TestCase):
    def test_scope_recursion_and_mutable_alias(self):
        self.assertEqual(checked_sum_down(2), (3,[2,1,0]))
        for n in range(20):
            result, trail = checked_sum_down(n)
            self.assertEqual(result, n*(n+1)//2)
            self.assertEqual(trail, list(range(n,-1,-1)))
        self.assertEqual(programs.offset,10)
        for n in [-1, True, 2.5, 51]:
            with self.assertRaises(ValueError): checked_sum_down(n)

    def test_precedence_and_parentheses(self):
        for a,b,c in itertools.product(range(4), repeat=3):
            self.assertEqual(evaluate(Parser(tokenize(f'{a}+{b}*{c}')).parse()), a+b*c)
            self.assertEqual(evaluate(Parser(tokenize(f'({a}+{b})*{c}')).parse()), (a+b)*c)

    def test_invalid_language_and_size_limit(self):
        for source in ['2+*3','2@3','2 3','','(2+3','2+3)','-1','f(2)','2/3']:
            with self.assertRaises(SyntaxError): Parser(tokenize(source)).parse()
        with self.assertRaises(ValueError): tokenize('1'*257)

    def test_hash_collision_resize_and_missing_key(self):
        table = ToyHashTable()
        for key,value in [('ad',10),('bc',20),('a',30)]: table.put(key,value)
        self.assertEqual(table.find('bc'), (True,20,['ad','bc']))
        self.assertEqual(table.find('da'), (False,None,['ad','bc','a']))
        table.put('b',40)
        self.assertEqual(len(table.buckets),8)
        self.assertEqual(table.buckets[5],[('ad',10),('bc',20)])
        for key,value in [('ad',10),('bc',20),('a',30),('b',40)]:
            self.assertEqual(table.find(key)[:2],(True,value))

    def test_hash_updates_are_not_insertions(self):
        table = ToyHashTable()
        reference = {}
        for key in ['ad','bc','a','b','x','z','da','bb'] * 3:
            value = len(reference)
            reference[key]=value; table.put(key,value)
            self.assertEqual(table.size,len(reference))
            for saved, expected in reference.items():self.assertEqual(table.find(saved)[:2],(True,expected))
        with self.assertRaises(ValueError):table.put('中',1)

    def test_semantics_beyond_the_surface_type(self):
        self.assertIsInstance(programs.reserve_typed_but_wrong(1,2),int)
        self.assertEqual(programs.reserve_typed_but_wrong(1,2),-1)
        for stock,quantity in [(1,2),(1,0),(-1,1),(True,1),(1,0.5)]:
            with self.assertRaises(ValueError):reserve_checked(stock,quantity)
        self.assertEqual(reserve_checked(2,1),1)


if __name__ == '__main__':
    unittest.main()
