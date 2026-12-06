import unittest
from collections import Counter
from scheduling import JOBS, observation, producer_consumer, schedule


class SchedulingTests(unittest.TestCase):
    def test_fcfs_reference(self):
        timeline, metrics = schedule()
        self.assertEqual(timeline, [('A', 0, 5), ('B', 5, 8), ('C', 8, 9)])
        self.assertEqual([metrics[n]['wait'] for n in 'ABC'], [0, 5, 8])
        self.assertEqual([metrics[n]['response'] for n in 'ABC'], [0, 5, 8])

    def test_rr_reference(self):
        timeline, metrics = schedule(quantum=2)
        self.assertEqual(timeline, [('A', 0, 2), ('B', 2, 4), ('C', 4, 5),
                                    ('A', 5, 7), ('B', 7, 8), ('A', 8, 9)])
        self.assertEqual([metrics[n]['finish'] for n in 'ABC'], [9, 8, 5])
        self.assertEqual([metrics[n]['wait'] for n in 'ABC'], [4, 5, 4])
        self.assertEqual([metrics[n]['response'] for n in 'ABC'], [0, 2, 4])
        self.assertEqual(sum(m['wait'] for m in metrics.values()), 13)

    def test_conservation_and_large_quantum(self):
        for quantum in (1, 2, 3, 20):
            timeline, metrics = schedule(quantum=quantum)
            consumed = Counter()
            previous = 0
            for name, start, end in timeline:
                self.assertEqual(start, previous)
                self.assertTrue(0 < end - start <= quantum)
                consumed[name] += end - start
                previous = end
            self.assertEqual(consumed, dict(JOBS))
            self.assertEqual(previous, 9)
            self.assertTrue(all(m['wait'] >= 0 for m in metrics.values()))
        self.assertEqual(schedule(quantum=20), schedule())
        self.assertEqual(schedule([]), ([], {}))

    def test_invalid_inputs(self):
        for quantum in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                schedule(quantum=quantum)
        for jobs in ([('A', 0)], [('A', True)], [('A', 1), ('A', 2)]):
            with self.assertRaises(ValueError):
                schedule(jobs)

    def test_queue_exactly_once_in_this_run_and_shutdown(self):
        squares, alive = producer_consumer()
        self.assertEqual(squares, [0, 1, 4, 9, 16])
        self.assertFalse(alive)

    def test_observations_have_units_not_speed_claims(self):
        observed = observation()
        self.assertGreaterEqual(observed['wall_seconds'], 0)
        self.assertGreaterEqual(observed['process_cpu_seconds'], 0)
        self.assertGreaterEqual(observed['active_python_threads_after'], 1)
        self.assertFalse(observed['worker_alive_after_join'])


if __name__ == '__main__':
    unittest.main()
