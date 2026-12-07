import collections
import itertools
import unittest
from models import cache_trace, edit_distance, merge_sort, page_trace, selection_sort, translate


def breadth_first_distance(source, target):
    """Independent bounded shortest-path oracle, not a second DP recurrence."""
    frontier = collections.deque([(source, 0)])
    visited = {source}
    while frontier:
        text, distance = frontier.popleft()
        if text == target:
            return distance
        neighbors = {text[:i] + text[i+1:] for i in range(len(text))}
        neighbors.update(text[:i] + c + text[i+1:] for i in range(len(text)) for c in 'ab')
        if len(text) < 2:
            neighbors.update(text[:i] + c + text[i:] for i in range(len(text)+1) for c in 'ab')
        for neighbor in neighbors - visited:
            visited.add(neighbor)
            frontier.append((neighbor, distance+1))


class ModelsTests(unittest.TestCase):
    def test_stability_and_permutation(self):
        for keys in itertools.product(range(3), repeat=5):
            items = [(key, i) for i, key in enumerate(keys)]
            result = merge_sort(items, key=lambda item: item[0])
            self.assertEqual(result, sorted(items, key=lambda item: item[0]))
            self.assertEqual(collections.Counter(result), collections.Counter(items))
        records=[(2,'A'),(1,'B'),(2,'C'),(1,'D')]
        self.assertEqual(selection_sort(records,key=lambda item:item[0]),[(1,'B'),(1,'D'),(2,'C'),(2,'A')])

    def test_edit_against_independent_graph_oracle(self):
        words = ['', 'a', 'b', 'aa', 'ab', 'ba', 'bb']
        for source in words:
            for target in words:
                table, path = edit_distance(source, target)
                self.assertEqual(table[-1][-1], breadth_first_distance(source, target))
                self.assertEqual(len(path), table[-1][-1])
        self.assertEqual(edit_distance('kitten', 'sitting')[0][-1][-1], 3)

    def test_cache_locality_and_conflict(self):
        sequential = cache_trace([0, 1, 2, 3])
        self.assertEqual([r.hit for r in sequential], [False, True, True, True])
        conflict = cache_trace([0, 8, 0, 8])
        self.assertEqual(sum(r.hit for r in conflict), 0)
        self.assertEqual([r.line for r in conflict], [0, 0, 0, 0])
        self.assertNotEqual(conflict[0].tag, conflict[1].tag)
        with self.assertRaises(ValueError): cache_trace([-1])

    def test_lru_replacement_and_empty_frames(self):
        trace = page_trace([0, 1, 0, 2, 1])
        self.assertEqual([r['fault'] for r in trace], [True, True, False, True, True])
        self.assertEqual([r['evicted'] for r in trace], [None, None, None, 1, 0])
        self.assertEqual(trace[-1]['resident'], [2, 1])
        self.assertEqual(page_trace([]), [])
        self.assertEqual(sum(r['fault'] for r in page_trace([0, 1, 0, 2, 1], frames=3)), 3)

    def test_translation_boundaries_and_permissions(self):
        table = {1: dict(present=True, frame=3, writable=False),
                 2: dict(present=False, frame=None, writable=True)}
        self.assertEqual(translate(6, 4, table)['physical'], 14)
        self.assertEqual(translate(7, 4, table)['physical'], 15)
        self.assertEqual(translate(6, 4, table, write=True)['state'], 'protection fault')
        self.assertEqual(translate(8, 4, table)['state'], 'not resident')
        self.assertEqual(translate(0, 4, table)['state'], 'unmapped')


if __name__ == '__main__':
    unittest.main()
