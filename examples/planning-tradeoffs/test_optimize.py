import random
import unittest
from optimize import CAPACITY, ITEMS, Item, dynamic_programming, exhaustive_value, greedy

class SelectionTests(unittest.TestCase):
    def test_known_greedy_counterexample(self):
        g = greedy(ITEMS, CAPACITY)
        d, table = dynamic_programming(ITEMS, CAPACITY)
        self.assertEqual((g.names, g.weight, g.value), (('A', 'B'), 30, 160))
        self.assertEqual((d.names, d.weight, d.value), (('B', 'C'), 50, 220))
        self.assertEqual([table[-1][w] for w in (0, 10, 20, 30, 40, 50)], [0, 60, 100, 160, 180, 220])

    def test_independent_subset_oracle_on_small_instances(self):
        generator = random.Random(20261206)
        for _ in range(250):
            items = tuple(Item(str(i), generator.randint(1, 8), generator.randint(0, 20))
                          for i in range(generator.randint(0, 6)))
            capacity = generator.randint(0, 18)
            selected, _ = dynamic_programming(items, capacity)
            self.assertEqual(selected.value, exhaustive_value(items, capacity))
            self.assertLessEqual(selected.weight, capacity)
            self.assertEqual(len(selected.names), len(set(selected.names)))
            actual = [item for item in items if item.name in selected.names]
            self.assertEqual((sum(i.weight for i in actual), sum(i.value for i in actual)),
                             (selected.weight, selected.value))

    def test_one_item_cannot_be_reused(self):
        result, _ = dynamic_programming((Item('A', 2, 5),), 6)
        self.assertEqual((result.names, result.value), (('A',), 5))

    def test_empty_zero_and_oversized(self):
        for items, capacity in [((), 10), (ITEMS, 0), ((Item('A', 20, 10),), 1)]:
            self.assertEqual(dynamic_programming(items, capacity)[0].value, 0)
        self.assertEqual(dynamic_programming((Item('A', 1, 0),), 5)[0].value, 0)

    def test_rejects_ambiguous_input(self):
        for capacity in (-1, True, 1.0):
            for algorithm in (greedy, dynamic_programming, exhaustive_value):
                with self.assertRaises(ValueError):
                    algorithm(ITEMS, capacity)
        for item in (Item('A', 0, 2), Item('A', True, 2), Item('A', 1, -1), Item('', 1, 2)):
            with self.assertRaises(ValueError):
                dynamic_programming((item,), 10)
        with self.assertRaises(ValueError):
            dynamic_programming((ITEMS[0], ITEMS[0]), 10)

    def test_oracle_bound_and_input_not_mutated(self):
        with self.assertRaises(ValueError):
            exhaustive_value(tuple(Item(str(i), 1, 1) for i in range(21)), 5)
        original = list(ITEMS)
        dynamic_programming(original, 50)
        self.assertEqual(original, list(ITEMS))

if __name__ == '__main__':
    unittest.main()
