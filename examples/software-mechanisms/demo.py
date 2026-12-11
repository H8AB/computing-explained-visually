"""Reproduce selected fixed inputs from Season10, using no AI or network."""
import json
from pathlib import Path
import tempfile
from models import (priority_order, breadth_first, shortest_path,
                    greedy_change, minimum_coins, binary_search_count,
                    linear_search_count, earliest_finish, valid_sort)
from workflow import aliases, pure_total, mutated_total, shipping, publish_bill


def main():
    print('109 aliases:', json.dumps(aliases(), separators=(',', ':')))
    with tempfile.TemporaryDirectory() as directory:
        source, target = Path(directory)/'input.csv', Path(directory)/'report.txt'
        target.write_text('total_cents=1900\n')
        source.write_text('id,amount_cents\nA,1200\nB,800\n')
        print('110 success:', publish_bill(source, target), target.read_text().strip())
        target.write_text('total_cents=1900\n')
        source.write_text('id,amount_cents\nA,1200\nB,eight\n')
        try:
            publish_bill(source, target)
        except ValueError:
            print('110 invalid input:', target.read_text().strip())
        source.write_text('id,amount_cents\nA,1200\nB,800\n')
        def fail():
            raise RuntimeError('Injected before replacement')
        try:
            publish_bill(source, target, fail)
        except RuntimeError:
            print('110 injected failure:', target.read_text().strip())
    shared = [1000, 500]
    print('111 pure:', [pure_total((1000, 500), 100) for _ in range(2)])
    print('111 mutation:', [mutated_total(shared, 100) for _ in range(2)])
    print('112 shipping:', [shipping(x) for x in [0, 4999, 5000]])
    rejected = []
    for value in [-1, True]:
        try:
            shipping(value)
        except ValueError:
            rejected.append(repr(value))
    print('112 rejected:', ', '.join(rejected))
    print('113 heap:', priority_order([(4,'A'),(2,'B'),(2,'C'),(1,'D')]))
    graph = {'S':[('A',1),('B',4)],'A':[('C',1)],'B':[('T',1)],
             'C':[('T',1)],'T':[]}
    print('114 BFS:', breadth_first(graph,'S','T'))
    print('114 Dijkstra:', shortest_path(graph,'S','T'))
    keys, queries = [1,3,5,7,9,11,13,15], [1,15,8,9]
    linear = [linear_search_count(keys,q) for q in queries]
    binary = [binary_search_count(keys,q) for q in queries]
    print('115 linear probes:', [n for _,n in linear], sum(n for _,n in linear))
    print('115 binary probes:', [n for _,n in binary], sum(n for _,n in binary))
    print('115 synthetic four groups:', 4*22, 40+4*11)
    intervals = [('A',0,6),('B',1,2),('C',2,3),('D',3,4)]
    print('116 intervals:', earliest_finish(intervals))
    print('116 coins:', greedy_change([1,3,4],6), 'optimum count', minimum_coins([1,3,4],6))
    print('118 wrong sorting candidate rejected:', not valid_sort([3,2,1],[1,2,3]))


if __name__ == '__main__':
    main()
