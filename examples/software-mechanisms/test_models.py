"""Maintainer checks use independent rules and failure oracles, not exercises."""
import itertools
from pathlib import Path
import tempfile
import unittest
from models import (breadth_first, shortest_path, earliest_finish, minimum_coins,
                    priority_order, binary_search_count, valid_sort)
from workflow import aliases, shipping, publish_bill, csv_total, MAX_CENTS


class TeachingMechanisms(unittest.TestCase):
    def test_alias_graph_scope(self):
        values = aliases()
        self.assertIs(values['a'][0], values['c'][0])
        self.assertIsNot(values['a'], values['c'])
        self.assertIsNot(values['a'][0], values['d'][0])
        self.assertEqual(values['b'], [99])
        self.assertEqual(values['d'], [[10],[20]])

    def test_real_file_failures_preserve_source_and_report(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory)/'in.csv', Path(directory)/'out.txt'
            good = 'id,amount_cents\nA,1200\nB,800\n'
            source.write_text(good);target.write_text('old\n')
            def fail():
                raise RuntimeError('Before replace')
            with self.assertRaises(RuntimeError):
                publish_bill(source,target,fail)
            self.assertEqual(target.read_text(),'old\n')
            self.assertEqual(sorted(p.name for p in Path(directory).iterdir()),['in.csv','out.txt'])
            publish_bill(source,target)
            self.assertEqual(target.read_text(),'total_cents=2000\n')
            self.assertEqual(source.read_text(),good)
            with self.assertRaises(ValueError):publish_bill(source,source)

    def test_csv_boundaries_and_quoted_ids(self):
        self.assertEqual(csv_total('id,amount_cents\n"A,one",1200\nB,800\n'),2000)
        self.assertEqual(csv_total('id,amount_cents\nA,'+str(MAX_CENTS)+'\n'),MAX_CENTS)
        self.assertEqual(csv_total('id,amount_cents\nA,'+'0'*5000+'\n'),0)
        for text in ['id,amount_cents\nA,1\nA,2\n','id,amount_cents\nA,eight\n',
                     'id,amount_cents\nA,-1\n','id,amount_cents\nA,1,extra\n',
                     'id,amount_cents\nA\n','id,amount_cents\nA,'+str(MAX_CENTS)+'\nB,1\n']:
            with self.assertRaises(ValueError):csv_total(text)

    def test_shipping_contract_boundary_not_monotonic(self):
        self.assertEqual([shipping(x) for x in [0,4999,5000]],[0,5499,5000])
        self.assertGreater(shipping(4999),shipping(5000))
        for value in [True,False,-1,1.0,'1',None]:
            with self.assertRaises(ValueError):shipping(value)

    def test_heap_ties_do_not_compare_payloads(self):
        first, second = object(), object()
        result=priority_order([(1,first),(1,second)])
        self.assertIs(result[0],first);self.assertIs(result[1],second)

    def test_shortest_path_against_exhaustive_simple_paths(self):
        graph={'S':[('A',1),('B',4)],'A':[('C',1)],'B':[('T',1)],'C':[('T',1)],'T':[]}
        found=[]
        def visit(vertex,path,cost):
            if vertex=='T':found.append((cost,path));return
            for nxt,weight in graph[vertex]:
                if nxt not in path:visit(nxt,path+[nxt],cost+weight)
        visit('S',['S'],0)
        self.assertEqual(shortest_path(graph,'S','T'),min(found))
        self.assertEqual(breadth_first(graph,'S','T'),['S','B','T'])
        self.assertEqual(shortest_path({'A':[],'B':[]},'A','B'),(None,None))
        with self.assertRaises(ValueError):shortest_path({'A':[('B',-1)],'B':[]},'A','B')

    def test_search_agrees_with_independent_enumeration(self):
        keys=[1,3,5,7,9,11,13,15]
        for value in range(17):
            expected=next((i for i,x in enumerate(keys) if x==value),None)
            self.assertEqual(binary_search_count(keys,value)[0],expected)

    def test_greedy_count_objective_against_all_subsets(self):
        intervals=[('A',0,6),('B',1,2),('C',2,3),('D',3,4)]
        feasible=[]
        for mask in itertools.product([False,True],repeat=len(intervals)):
            chosen=sorted([x for x,use in zip(intervals,mask) if use],key=lambda x:x[1])
            if all(a[2]<=b[1] for a,b in zip(chosen,chosen[1:])):feasible.append(chosen)
        self.assertEqual(len(earliest_finish(intervals)),max(map(len,feasible)))
        self.assertEqual(minimum_coins([1,3,4],6),2)

    def test_sort_properties_find_distinct_faults(self):
        self.assertFalse(valid_sort([3,2,1],[1,2,3]))
        self.assertFalse(valid_sort([1,2,2],[1,2,3]))
        self.assertTrue(valid_sort([1,1,3],[3,1,1]))


if __name__ == '__main__':unittest.main()
