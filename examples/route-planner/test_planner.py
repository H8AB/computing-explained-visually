from itertools import product
import unittest

from planner import bfs, dijkstra, load_fixture


def oracle_cost(graph, source, target):
    """Independent exhaustive simple-path oracle, only for tiny test graphs."""
    costs = []

    def walk(node, visited, cost):
        if node == target:
            costs.append(cost)
            return
        for neighbor, weight in graph[node].items():
            if neighbor not in visited:
                walk(neighbor, visited | {neighbor}, cost + weight)

    walk(source, {source}, 0)
    return min(costs) if costs else None


class PlannerTests(unittest.TestCase):
    def assert_valid_path(self, graph, source, target, result):
        if result.cost is None:
            self.assertEqual(result.path, ())
            self.assertIsNone(result.hops)
            return
        self.assertEqual(result.path[0], source)
        self.assertEqual(result.path[-1], target)
        self.assertEqual(result.hops, len(result.path) - 1)
        self.assertEqual(result.cost, sum(graph[u][v] for u, v in zip(result.path, result.path[1:])))
        self.assertEqual(len(set(result.path)), len(result.path))

    def test_known_fixture(self):
        graph = load_fixture()
        before = repr(graph)
        unweighted = bfs(graph, 'A', 'D')
        weighted = dijkstra(graph, 'A', 'D')
        self.assertEqual((unweighted.path, unweighted.hops, unweighted.cost), (('A', 'D'), 1, 8))
        self.assertEqual((weighted.path, weighted.hops, weighted.cost), (('A', 'B', 'C', 'D'), 3, 3))
        self.assertEqual(repr(graph), before)

    def test_unreachable_identity_and_zero_cycle(self):
        graph = {'A': {'B': 0}, 'B': {'A': 0, 'C': 2}, 'C': {}, 'D': {}}
        for algorithm in (bfs, dijkstra):
            self.assertIsNone(algorithm(graph, 'C', 'A').cost)
            self.assertEqual(algorithm(graph, 'A', 'A').cost, 0)
            self.assertEqual(algorithm(graph, 'A', 'A').path, ('A',))
            self.assertEqual(algorithm(graph, 'A', 'C').cost, 2)

    def test_stale_heap_and_target_discovery(self):
        graph = {'A': {'B': 7, 'C': 1, 'D': 10}, 'B': {'D': 20}, 'C': {'B': 1}, 'D': {}}
        self.assertEqual(dijkstra(graph, 'A', 'B').cost, 2)
        self.assertEqual(dijkstra(graph, 'A', 'D').cost, 10)

    def test_invalid_graphs_and_weights(self):
        for algorithm in (bfs, dijkstra):
            for weight in [-1, True, False, 1.0, 0.5, float('nan'), float('inf'), '1', None]:
                with self.subTest(algorithm=algorithm.__name__, weight=weight), self.assertRaises(ValueError):
                    algorithm({'A': {'B': weight}, 'B': {}}, 'A', 'B')
            for graph in [{}, [], {'': {}}, {1: {}}, {'A': []}, {'A': {'Z': 1}}]:
                with self.subTest(graph=graph), self.assertRaises(ValueError):
                    algorithm(graph, 'A', 'A')
            for source, target in [('Z', 'A'), ('A', 'Z'), (None, 'A'), ('A', [])]:
                with self.assertRaises(ValueError):
                    algorithm({'A': {}}, source, target)

    def test_all_three_node_graphs_against_independent_oracle(self):
        nodes = ('A', 'B', 'C')
        edges = [(a, b) for a in nodes for b in nodes if a != b]
        checked = 0
        for choices in product((None, 0, 1), repeat=len(edges)):
            graph = {node: {} for node in nodes}
            for (a, b), weight in zip(edges, choices):
                if weight is not None:
                    graph[a][b] = weight
            for source in nodes:
                for target in nodes:
                    result = dijkstra(graph, source, target)
                    self.assertEqual(result.cost, oracle_cost(graph, source, target))
                    self.assert_valid_path(graph, source, target, result)
                    checked += 1
        self.assertEqual(checked, 729 * 9)

    def test_bfs_and_dijkstra_agree_on_all_three_node_unit_graphs(self):
        nodes = ('A', 'B', 'C')
        edges = [(a, b) for a in nodes for b in nodes if a != b]
        checked = 0
        for present in product((False, True), repeat=len(edges)):
            graph = {node: {} for node in nodes}
            for (a, b), exists in zip(edges, present):
                if exists:
                    graph[a][b] = 1
            for source in nodes:
                for target in nodes:
                    unweighted = bfs(graph, source, target)
                    weighted = dijkstra(graph, source, target)
                    self.assertEqual(unweighted.hops, weighted.cost)
                    self.assertEqual(unweighted.cost, oracle_cost(graph, source, target))
                    self.assert_valid_path(graph, source, target, unweighted)
                    checked += 1
        self.assertEqual(checked, 64 * 9)


if __name__ == '__main__':
    unittest.main()
