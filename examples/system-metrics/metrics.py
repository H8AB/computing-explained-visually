"""Reproduce illustrative performance/reliability arithmetic, not benchmarks."""
from fractions import Fraction
import math


def positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, Fraction)):
        raise ValueError(name + ' must be a positive finite number')
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + ' must be a positive finite number')
    return Fraction(str(value))


def roofline(work_flop, transferred_bytes, peak_flop_s, bandwidth_bytes_s):
    work = positive(work_flop, 'work')
    data = positive(transferred_bytes, 'transferred bytes')
    peak = positive(peak_flop_s, 'peak compute')
    bandwidth = positive(bandwidth_bytes_s, 'bandwidth')
    compute_seconds = work / peak
    transfer_seconds = data / bandwidth
    intensity = work / data
    return {'compute_seconds': compute_seconds,
            'transfer_seconds': transfer_seconds,
            'ideal_lower_bound_seconds': max(compute_seconds, transfer_seconds),
            'flop_per_byte': intensity,
            'ideal_flop_s_ceiling': min(peak, intensity * bandwidth)}


def amdahl(parallel_fraction, processors):
    if isinstance(parallel_fraction, bool):
        raise ValueError('parallel fraction must be between zero and one')
    fraction = Fraction(str(parallel_fraction))
    if not 0 <= fraction <= 1:
        raise ValueError('parallel fraction must be between zero and one')
    if type(processors) is not int or processors < 1:
        raise ValueError('processors must be a positive integer')
    return 1 / ((1 - fraction) + fraction / processors)


def error_budget(eligible, bad, target):
    if type(eligible) is not int or type(bad) is not int or not 0 <= bad <= eligible:
        raise ValueError('request counts must satisfy 0 <= bad <= eligible')
    if isinstance(target, bool):
        raise ValueError('target must be between zero and one')
    fraction = Fraction(str(target))
    if not 0 <= fraction <= 1:
        raise ValueError('target must be between zero and one')
    # No traffic provides no observed success ratio; it is not evidence of 100%.
    success = None if eligible == 0 else Fraction(eligible - bad, eligible)
    budget = eligible * (1 - fraction)
    return {'success_fraction': success, 'allowed_bad_requests': budget,
            'remaining_bad_requests': budget - bad}


def nearest_rank(samples, percentile):
    values = list(samples)
    if not values or any(isinstance(x, bool) or not isinstance(x, (int, float))
                         or not math.isfinite(x) or x < 0 for x in values):
        raise ValueError('latencies must be nonempty, finite and nonnegative')
    if isinstance(percentile, bool) or not 0 < percentile <= 1:
        raise ValueError('percentile must be in (0, 1]')
    return sorted(values)[math.ceil(percentile * len(values)) - 1]


def packed_weight_bytes(count, bits):
    if type(count) is not int or count < 0 or type(bits) is not int or bits < 1:
        raise ValueError('weight count must be nonnegative and bit width positive')
    return (count * bits + 7) // 8


def main():
    print('Illustrative inputs; decimal GB; ideal bounds, not measured speed.')
    bound = roofline(100 * 10**9, 20 * 10**9, 10 * 10**12, 100 * 10**9)
    print('Compute time floor: %.2f s' % bound['compute_seconds'])
    print('Transfer time floor: %.2f s' % bound['transfer_seconds'])
    print('Combined ideal floor: %.2f s' % bound['ideal_lower_bound_seconds'])
    print('Arithmetic intensity: %.0f FLOP/byte' % bound['flop_per_byte'])
    print('Ideal throughput ceiling: %.0f GFLOP/s' % (bound['ideal_flop_s_ceiling'] / 10**9))
    print('Amdahl: 80%% parallel, 4 processors -> %.2fx; limit 5.00x' % amdahl('0.8', 4))
    print('1 billion weights only: FP16=%.2f GB; packed INT4=%.2f GB' %
          (packed_weight_bytes(10**9, 16) / 10**9, packed_weight_bytes(10**9, 4) / 10**9))
    print('Weights exclude scales, activations, KV cache and runtime workspace.')
    budget = error_budget(100000, 140, '0.999')
    print('30-day request SLI: %.2f%%; target 99.90%%' % (100 * budget['success_fraction']))
    print('Request error budget: allowed=%d; spent=140; remaining=%d' %
          (budget['allowed_bad_requests'], budget['remaining_bad_requests']))
    latencies = [100] * 95 + [1000] * 5
    print('Illustrative latency sample: mean=%.0f ms; nearest-rank p95=%d ms; p99=%d ms' %
          (sum(latencies) / len(latencies), nearest_rank(latencies, .95), nearest_rank(latencies, .99)))
    bad_minutes = (1 - Fraction('0.999')) * 30 * 24 * 60
    print('Separate time-based SLO: 99.9%% of 30 days permits %.1f minutes of bad time.' % bad_minutes)
    ideal_busy_workers = 100 * Fraction('0.020')
    print('100 requests/s x 0.020 worker-seconds/request = %d fully busy workers in an ideal model.' % ideal_busy_workers)
    print('Real capacity needs headroom; request and time error budgets are different SLIs.')


if __name__ == '__main__':
    main()
