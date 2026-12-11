"""Small teaching mechanisms, not a production workflow or AI implementation."""
from collections import deque
import heapq
import itertools


def priority_order(jobs):
    """Lowest numeric priority first; insertion sequence breaks ties."""
    heap = [(priority, sequence, name)
            for sequence, (priority, name) in enumerate(jobs)]
    heapq.heapify(heap)
    return [heapq.heappop(heap)[2] for _ in range(len(heap))]


def graph_checked(graph):
    for source, edges in graph.items():
        for target, weight in edges:
            if target not in graph or weight < 0:
                raise ValueError('All vertices declared; weights nonnegative')


def path_from(parents, start, goal):
    if goal not in parents:
        return None
    result = [goal]
    while result[-1] != start:
        result.append(parents[result[-1]])
    return list(reversed(result))


def breadth_first(graph, start, goal):
    graph_checked(graph)
    parents = {start: None}
    queue = deque([start])
    while queue:
        source = queue.popleft()
        if source == goal:
            break
        for target, _ in graph[source]:
            if target not in parents:
                parents[target] = source
                queue.append(target)
    return path_from(parents, start, goal)


def shortest_path(graph, start, goal):
    graph_checked(graph)
    order = itertools.count()
    queue = [(0, next(order), start)]
    distances, parents = {start: 0}, {start: None}
    while queue:
        distance, _, source = heapq.heappop(queue)
        if distance != distances[source]:
            continue  # This queued entry has been superseded by a shorter one.
        if source == goal:
            return distance, path_from(parents, start, goal)
        for target, weight in graph[source]:
            candidate = distance + weight
            if candidate < distances.get(target, float('inf')):
                distances[target] = candidate
                parents[target] = source
                heapq.heappush(queue, (candidate, next(order), target))
    return None, None


def greedy_change(coins, amount):
    if amount < 0 or any(c <= 0 for c in coins):
        raise ValueError('Positive integer coins and nonnegative amount required')
    result = []
    for coin in sorted(set(coins), reverse=True):
        count, amount = divmod(amount, coin)
        result.extend([coin] * count)
    return result if amount == 0 else None


def minimum_coins(coins, amount):
    if amount < 0 or any(c <= 0 for c in coins):
        raise ValueError('Positive integer coins and nonnegative amount required')
    table = [0] + [float('inf')] * amount
    for value in range(1, amount + 1):
        table[value] = min((1 + table[value-c] for c in coins if c <= value),
                           default=float('inf'))
    return None if table[amount] == float('inf') else table[amount]


def binary_search_count(values, target):
    left, right, comparisons = 0, len(values), 0
    while left < right:
        middle = (left + right) // 2
        comparisons += 1
        if values[middle] == target:
            return middle, comparisons
        if values[middle] < target:
            left = middle + 1
        else:
            right = middle
    return None, comparisons


def linear_search_count(values, target):
    for index, value in enumerate(values):
        if value == target:
            return index, index + 1
    return None, len(values)


def earliest_finish(intervals):
    result, end = [], float('-inf')
    for name, start, finish in sorted(intervals, key=lambda row: row[2]):
        if start < finish and start >= end:
            result.append(name)
            end = finish
    return result


def valid_sort(candidate, original):
    from collections import Counter
    return (Counter(candidate) == Counter(original)
            and all(a <= b for a, b in zip(candidate, candidate[1:])))


def release_allowed(artifact_digest, expected_digest, schema, supported_schemas):
    """Explicit compatibility gate; a matching digest is not a security proof."""
    return artifact_digest == expected_digest and schema in supported_schemas
