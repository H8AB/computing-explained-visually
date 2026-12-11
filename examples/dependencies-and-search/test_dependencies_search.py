import hashlib,math,unittest
from demo import closure,lock_for,GRAPH,GOOD_H,BAD_H,astar,dot,norm,cosine,squared_l2,rankings


class DependencySearchChecks(unittest.TestCase):
    def test_dependency_conflict_and_complete_pinned_closure(self):
        for b in ['1','3']:
            with self.assertRaises(ValueError):closure(b)
        self.assertEqual(closure('2'),{'app':'1','teaching_A':'1','teaching_B':'2','teaching_C':'1'})
        for record in lock_for():
            self.assertEqual(record['sha256'],hashlib.sha256((record['name']+'='+record['version']+'\n').encode('ascii')).hexdigest())
        self.assertNotEqual(hashlib.sha256(b'teaching_C=1\n').hexdigest(),hashlib.sha256(b'teaching_C=2\n').hexdigest())

    def test_assigned_counts_and_distribution_denominators(self):
        self.assertEqual([(2*n+40,int(n*math.log2(n))) for n in [8,32]],[(56,24),(104,160)])
        self.assertEqual(sum(range(1,9)),36);self.assertEqual(sum(range(1,9))/8,4.5)
        self.assertEqual((2*1024+40)<1024*math.log2(1024),True)

    def test_graph_optimum_independent_path_oracle_and_consistency(self):
        paths=[]
        def enumerate_paths(node,cost,path):
            if node=='G':paths.append((cost,path));return
            for next_node,w in GRAPH[node]:enumerate_paths(next_node,cost+w,path+(next_node,))
        enumerate_paths('S',0,('S',));self.assertEqual(sorted(paths),[(4,('S','A','G')),(6,('S','B','G'))])
        self.assertTrue(all(GOOD_H[u]<=w+GOOD_H[v] for u,edges in GRAPH.items() for v,w in edges))
        self.assertEqual(astar(GOOD_H),dict(path=('S','A','G'),cost=4,expanded=['S','A','G']))
        self.assertEqual(astar({k:0 for k in GRAPH})['expanded'],['S','B','A','G'])

    def test_bad_heuristic_can_stop_at_wrong_first_goal(self):
        self.assertEqual(astar(BAD_H),dict(path=('S','B','G'),cost=6,expanded=['S','B','G']))

    def test_distinct_metrics_and_zero_norm_convention(self):
        scores,ranked=rankings();self.assertEqual(ranked,dict(dot=['B','A','C'],cosine=['A','B','C'],squared_l2=['A','C','B']))
        self.assertEqual([scores[x]['squared_l2'] for x in ['A','B','C']],[1,181,1])
        a,b=(3,4),(4,3);normalized_dot=dot(tuple(x/norm(a) for x in a),tuple(y/norm(b) for y in b));self.assertAlmostEqual(normalized_dot,cosine(a,b),places=12)
        with self.assertRaises(ValueError):cosine((0,0),(1,0))
        self.assertEqual(squared_l2((0,0),(1,0)),1)


if __name__=='__main__':unittest.main()
