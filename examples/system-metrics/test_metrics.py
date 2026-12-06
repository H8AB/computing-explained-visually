import unittest
from fractions import Fraction
from metrics import roofline, amdahl, error_budget, nearest_rank, packed_weight_bytes


class MetricsTests(unittest.TestCase):
    def test_different_bottlenecks(self):
        memory = roofline(100e9, 20e9, 10e12, 100e9)
        compute = roofline(100e9, 1e9, 10e9, 100e9)
        self.assertEqual(memory['ideal_lower_bound_seconds'], Fraction(1, 5))
        self.assertEqual(compute['ideal_lower_bound_seconds'], 10)
        self.assertEqual(packed_weight_bytes(1, 4), 1)
        self.assertEqual(packed_weight_bytes(3, 4), 2)
        self.assertEqual(packed_weight_bytes(10**9, 16), 2 * 10**9)
        self.assertEqual(packed_weight_bytes(10**9, 4), 500 * 10**6)
        # When only overlap is assumed, the bound is max, not a sum.
        self.assertEqual(memory['ideal_flop_s_ceiling'], 500 * 10**9)

    def test_amdahl_serial_and_parallel_extremes(self):
        self.assertEqual(amdahl(0, 64), 1)
        self.assertEqual(amdahl(1, 64), 64)
        self.assertEqual(amdahl('0.8', 4), Fraction(5, 2))
        self.assertLess(amdahl('0.8', 1000000), 5)

    def test_slo_exact_fraction_and_no_traffic(self):
        observed = error_budget(100000, 140, '0.999')
        self.assertEqual(observed['success_fraction'], Fraction(9986, 10000))
        self.assertEqual(observed['allowed_bad_requests'], 100)
        self.assertEqual(observed['remaining_bad_requests'], -40)
        self.assertIsNone(error_budget(0, 0, '0.999')['success_fraction'])

    def test_percentile_is_defined_and_order_independent(self):
        data = [100] * 95 + [1000] * 5
        original = list(data)
        self.assertEqual(nearest_rank(reversed(data), .95), 100)
        self.assertEqual(nearest_rank(data, .99), 1000)
        self.assertEqual(data, original)
        self.assertEqual(nearest_rank([3], 1), 3)
        self.assertEqual(nearest_rank([5, 1, 3], 1), 5)

    def test_invalid_denominators_and_counts(self):
        for args in [(1, 0, 1, 1), (1, 1, float('inf'), 1), (True, 1, 1, 1)]:
            with self.assertRaises(ValueError):
                roofline(*args)
        for args in [(10, 11, '.99'), (10, -1, '.99'), (True, 0, '.99'), (1, 0, '1.1')]:
            with self.assertRaises(ValueError):
                error_budget(*args)
        for args in [(1.1, 4), (.8, 0), (.8, True)]:
            with self.assertRaises(ValueError):
                amdahl(*args)

    def test_invalid_latency_samples(self):
        for data, percentile in [([], .95), ([float('nan')], .95), ([-1], .95), ([True], .95), ([1], 0), ([1], 1.1)]:
            with self.assertRaises(ValueError):
                nearest_rank(data, percentile)


if __name__ == '__main__':
    unittest.main()
