"""Reproduce the eight fictional examples offline using Python 3.9+."""
from fractions import Fraction
from math import acos, degrees, dist, log2, sqrt


def eligible(public, shared, archived, ranking, k):
    allowed = (public | shared) - archived
    before = [x for x in ranking if x in allowed][:k]
    after = [x for x in ranking[:k] if x in allowed]
    return sorted(allowed), before, after


def growth(n):
    return n, n * log2(n), n**2, 2 * n**2 / 2**20


def similarity(rows, query):
    scores = []
    for row in rows:
        if len(row) != len(query):
            raise ValueError('Incompatible dimensions')
        zero = [0] * len(query)
        product = dist(row, zero) * dist(query, zero)
        dot = sum(x * y for x, y in zip(row, query))
        scores.append((dot, dot / product if product else None))
    return scores


def spam_counts(spam, total=1000):
    hits = spam * Fraction(9, 10)
    false = (total - spam) * Fraction(1, 10)
    flagged = hits + false
    return hits, false, hits / flagged if flagged else None, flagged * 30 / 60


def train(rate, steps):
    w = 6
    trace = []
    for _ in range(steps + 1):
        g = 2 * (w - 2)
        trace.append((w, g, (w - 2)**2))
        w -= rate * g
    return trace


def wilson(correct, n, z=1.96):
    q = correct / n
    d = 1 + z**2 / n
    center = (q + z**2 / (2*n)) / d
    half = z * sqrt(q*(1-q)/n + z**2/(4*n**2)) / d
    return tuple(round(100*x, 1) for x in (center-half, center+half))


def counter(records):
    i = total = 0
    n = len(records)
    while True:
        assert 0 <= i <= n and total == sum(records[:i])
        yield i, total, n - i
        if i == n:
            return
        total += records[i]
        i += 1


FIXED = dict(A='00', B='01', C='10')
PREFIX = dict(A='0', B='10', C='11')


def encode(events, code):
    return ''.join(code[event] for event in events)


def decode(bits, code):
    reverse = {v: k for k, v in code.items()}
    if len(reverse) != len(code) or any(a.startswith(b) for a in reverse for b in reverse if a != b):
        raise ValueError('Ambiguous code')
    result = path = ''
    for bit in bits:
        path += bit
        if path in reverse:
            result += reverse[path]
            path = ''
    if path:
        raise ValueError('Invalid or incomplete input')
    return result


def lengths(probabilities):
    entropy = sum(p * log2(1/p) for p in probabilities.values())
    mean = sum(p * len(PREFIX[s]) for s, p in probabilities.items())
    return round(entropy, 3), round(mean, 3)


if __name__ == '__main__':
    print('M01 allowed, top two with early vs late filtering', eligible(set('AB'), set('BC'), {'C'}, 'CDBA', 2))
    print('M02 (n, n log2 n, n squared)', [growth(n)[:3] for n in (8, 16)])
    print('M02 matrix MiB', [growth(n)[3] for n in (1024, 2048)])
    scores = similarity([(2, 0), (3, 4)], (1, 0))
    print('M03 (dot, cosine)', scores, 'angle B in degrees', round(degrees(acos(scores[1][1])), 2))
    for n in (10, 100):
        print('M04 spam, TP, FP, precision, minutes', n, *spam_counts(n))
    print('M05 (weight, gradient, loss)', train(0.25, 3), train(1, 2))
    print('M06 Wilson 95% in percent', wilson(8, 10), wilson(800, 1000))
    print('M07 (read, total, left)', list(counter([3, 5, 2])), 'duplicate', list(counter([3, 3, 5, 2]))[-1])
    for code in (FIXED, PREFIX):
        bits = encode('ABAC', code)
        print('M08', bits, len(bits), decode(bits, code))
    print('M08 (entropy, mean length)', lengths(dict(A=.5, B=.25, C=.25)), lengths(dict.fromkeys('ABC', 1/3)))
