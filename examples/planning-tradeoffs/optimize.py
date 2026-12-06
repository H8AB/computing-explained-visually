"""Compare greedy and exact 0/1 selection using synthetic tasks, not a speed benchmark."""
from dataclasses import dataclass
from fractions import Fraction
from typing import Tuple

@dataclass(frozen=True)
class Item:
    name: str
    weight: int
    value: int

@dataclass(frozen=True)
class Selection:
    names: Tuple[str, ...]
    weight: int
    value: int

ITEMS = (Item('A', 10, 60), Item('B', 20, 100), Item('C', 30, 120))
CAPACITY = 50

def validate(items, capacity):
    items = tuple(items)
    if type(capacity) is not int or capacity < 0:
        raise ValueError('capacity must be a nonnegative integer')
    if any(not isinstance(i, Item) or not isinstance(i.name, str) or not i.name
           or type(i.weight) is not int or i.weight < 1
           or type(i.value) is not int or i.value < 0 for i in items):
        raise ValueError('items need a name, positive integer weight and nonnegative integer value')
    if len({i.name for i in items}) != len(items):
        raise ValueError('item names must be unique')
    return items

def summarize(items):
    items = tuple(items)
    return Selection(tuple(i.name for i in items), sum(i.weight for i in items), sum(i.value for i in items))

def greedy(items, capacity):
    items = validate(items, capacity)
    remaining = capacity
    chosen = []
    for item in sorted(items, key=lambda i: (-Fraction(i.value, i.weight), i.name)):
        if item.weight <= remaining:
            chosen.append(item)
            remaining -= item.weight
    return summarize(chosen)

def dynamic_programming(items, capacity):
    """D[i][w] uses the first i items, each at most once; O(nW) table."""
    items = validate(items, capacity)
    table = [[0] * (capacity + 1) for _ in range(len(items) + 1)]
    for index, item in enumerate(items, 1):
        previous, current = table[index - 1], table[index]
        for space in range(capacity + 1):
            current[space] = previous[space]
            if item.weight <= space:
                current[space] = max(current[space], previous[space - item.weight] + item.value)
    chosen = []
    space = capacity
    for index in range(len(items), 0, -1):
        if table[index][space] != table[index - 1][space]:
            item = items[index - 1]
            chosen.append(item)
            space -= item.weight
    return summarize(reversed(chosen)), table

def exhaustive_value(items, capacity):
    """Independent subset oracle, limited to at most 20 items."""
    items = validate(items, capacity)
    if len(items) > 20:
        raise ValueError('the teaching oracle supports at most 20 items')
    best = 0
    for mask in range(1 << len(items)):
        chosen = [item for i, item in enumerate(items) if mask & (1 << i)]
        if sum(i.weight for i in chosen) <= capacity:
            best = max(best, sum(i.value for i in chosen))
    return best

def main():
    print('0/1 selection: each task at most once; a 50-minute time budget and hypothetical value points')
    print('Budget=50 minutes; A=(10,60), B=(20,100), C=(30,120) as (minutes,value points)')
    for label, result in [('Greedy by value/weight', greedy(ITEMS, CAPACITY)),
                          ('Exact dynamic programming', dynamic_programming(ITEMS, CAPACITY)[0])]:
        print('{}: {}; minutes={}; value={}'.format(label, ','.join(result.names), result.weight, result.value))
    print('Independent enumeration: 8 subsets; best value={}'.format(exhaustive_value(ITEMS, CAPACITY)))
    _, table = dynamic_programming(ITEMS, CAPACITY)
    print('DP time budgets (minutes): 0 10 20 30 40 50')
    for label, row in zip(('none', 'A', 'A,B', 'A,B,C'), table):
        print('  {}: {}'.format(label, ' '.join(str(row[w]) for w in (0, 10, 20, 30, 40, 50))))
    print('At D[3][50]: skip C=160; take C=120+D[2][20]=220')
    print('O(nW) uses numeric capacity W; it is not polynomial in the bit length of W')
    print('Synthetic sequential-task model; no actual scheduling, AI call or speed benchmark')

if __name__ == '__main__':
    main()
