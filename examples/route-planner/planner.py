"""Directed routes: fewest edges versus least nonnegative integer cost."""
import argparse
from collections import deque
from dataclasses import dataclass
import heapq
import json
from pathlib import Path
from time import perf_counter_ns
from typing import Optional, Tuple


@dataclass(frozen=True)
class Result:
    path: Tuple[str, ...]
    cost: Optional[int]
    hops: Optional[int]
    popped: int
    edges_examined: int


def validate(graph, source, target):
    """Reject ambiguous graph shapes and every non-integer/negative cost."""
    if not isinstance(graph, dict) or not graph:
        raise ValueError('Graph must be a nonempty dictionary')
    if any(not isinstance(node, str) or not node for node in graph):
        raise ValueError('Node names must be nonempty strings')
    for node, neighbors in graph.items():
        if not isinstance(neighbors, dict):
            raise ValueError('Each adjacency list must be a dictionary')
        for neighbor, weight in neighbors.items():
            if not isinstance(neighbor, str) or neighbor not in graph:
                raise ValueError('Unknown neighbor')
            # bool is a subclass of int: deliberately exclude it with exact type.
            # This also excludes NaN, infinities, decimal floats and text costs.
            if type(weight) is not int or weight < 0:
                raise ValueError('Weights must be nonnegative integers (not bool)')
    if not isinstance(source, str) or source not in graph:
        raise ValueError('Unknown start node')
    if not isinstance(target, str) or target not in graph:
        raise ValueError('Unknown goal node')


def result_from_parents(graph, parents, target, popped, examined):
    if target not in parents:
        return Result((), None, None, popped, examined)
    backwards = [target]
    while parents[backwards[-1]] is not None:
        backwards.append(parents[backwards[-1]])
    path = tuple(reversed(backwards))
    cost = sum(graph[u][v] for u, v in zip(path, path[1:]))
    return Result(path, cost, len(path) - 1, popped, examined)


def bfs(graph, source, target):
    """Minimize hops; reported cost is the chosen path's cost, not an optimum."""
    validate(graph, source, target)
    parents = {source: None}
    queue = deque([source])
    popped = examined = 0
    while queue:
        node = queue.popleft()
        popped += 1
        if node == target:
            break
        for neighbor in graph[node]:
            examined += 1
            if neighbor not in parents:
                parents[neighbor] = node  # Mark when enqueued, not when popped.
                queue.append(neighbor)
    return result_from_parents(graph, parents, target, popped, examined)


def dijkstra(graph, source, target):
    """Minimize summed cost with lazy heap entries; no negative weights allowed."""
    validate(graph, source, target)
    distance = {source: 0}
    parents = {source: None}
    heap = [(0, source)]
    popped = examined = 0
    while heap:
        cost, node = heapq.heappop(heap)
        if cost != distance[node]:
            continue  # Discard a stale candidate superseded by a cheaper path.
        popped += 1
        if node == target:
            break  # Safe at extraction, not when target is first discovered.
        for neighbor, weight in graph[node].items():
            examined += 1
            candidate = cost + weight
            if neighbor not in distance or candidate < distance[neighbor]:
                distance[neighbor] = candidate
                parents[neighbor] = node
                heapq.heappush(heap, (candidate, neighbor))
    return result_from_parents(graph, parents, target, popped, examined)


def load_fixture():
    return json.loads(Path(__file__).with_name('graph.json').read_text(encoding='utf-8'))


def show(label, result):
    if result.cost is None:
        print(label + ': unreachable; path=none; cost=none; hops=none')
    else:
        print('{}: {}; hops={}; cost={}'.format(label, ' -> '.join(result.path),
                                             result.hops, result.cost))
    print('  nodes popped={}; outgoing edges examined={}'.format(
        result.popped, result.edges_examined))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timing', action='store_true', help='Print actual local elapsed ns')
    args = parser.parse_args()
    graph = load_fixture()
    print('Directed fixture: V={}; E={}; integer teaching-cost units'.format(
        len(graph), sum(len(edges) for edges in graph.values())))
    for label, algorithm in [('BFS / fewest hops', bfs), ('Dijkstra / least cost', dijkstra)]:
        start = perf_counter_ns()
        result = algorithm(graph, 'A', 'D')
        elapsed = perf_counter_ns() - start
        show(label, result)
        if args.timing:
            print('  elapsed_ns={} (validation + search + reconstruction; one local run)'.format(elapsed))
    show('Dijkstra D -> A', dijkstra(graph, 'D', 'A'))
    show('Dijkstra A -> A', dijkstra(graph, 'A', 'A'))
    for label, bad_graph, start, end in [
        ('negative weight', {'A': {'B': -1}, 'B': {}}, 'A', 'B'),
        ('unknown goal', graph, 'A', 'Z')]:
        try:
            dijkstra(bad_graph, start, end)
        except ValueError as error:
            print('Rejected {}: {}'.format(label, error))
    if args.timing:
        print('Timing excludes fixture loading, printing and tests; no benchmark claim.')


if __name__ == '__main__':
    main()
