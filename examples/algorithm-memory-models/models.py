"""Small deterministic algorithms and memory models, not hardware measurements."""
from dataclasses import dataclass
from bisect import bisect_left


def selection_sort(items, key=lambda item: item):
    """Strict-minimum swap-based version, deliberately demonstrating instability."""
    result = list(items)
    for i in range(len(result)):
        smallest = i
        for j in range(i+1, len(result)):
            if key(result[j]) < key(result[smallest]):
                smallest = j
        result[i], result[smallest] = result[smallest], result[i]
    return result


def merge_sort(items, key=lambda item: item):
    """Stable merge sort; equal keys take the left item first."""
    items = list(items)
    if len(items) < 2:
        return items
    midpoint = len(items) // 2
    left = merge_sort(items[:midpoint], key)
    right = merge_sort(items[midpoint:], key)
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    return result + left[i:] + right[j:]


def edit_distance(source, target):
    """Unit-cost insert/delete/substitute Levenshtein table and one optimal path."""
    table = [[0] * (len(target) + 1) for _ in range(len(source) + 1)]
    for i in range(len(source) + 1):
        table[i][0] = i
    for j in range(len(target) + 1):
        table[0][j] = j
    for i, char in enumerate(source, 1):
        for j, other in enumerate(target, 1):
            table[i][j] = min(table[i-1][j] + 1, table[i][j-1] + 1,
                              table[i-1][j-1] + (char != other))
    i, j = len(source), len(target)
    reverse = []
    while i or j:
        if i and j and table[i][j] == table[i-1][j-1] + (source[i-1] != target[j-1]):
            if source[i-1] != target[j-1]:
                reverse.append(('substitute', i-1, source[i-1], target[j-1]))
            i -= 1; j -= 1
        elif i and table[i][j] == table[i-1][j] + 1:
            reverse.append(('delete', i-1, source[i-1])); i -= 1
        else:
            reverse.append(('insert', i, target[j-1])); j -= 1
    return table, list(reversed(reverse))


@dataclass(frozen=True)
class CacheAccess:
    address: int
    block: int
    line: int
    tag: int
    offset: int
    hit: bool


def cache_trace(addresses, lines=2, line_bytes=4):
    """Empty, direct-mapped, read-only cache; byte addresses, no timing model."""
    if lines <= 0 or line_bytes <= 0:
        raise ValueError('Positive line count and line size are required')
    tags = [None] * lines
    trace = []
    for address in addresses:
        if not isinstance(address, int) or isinstance(address, bool) or address < 0:
            raise ValueError('Addresses must be nonnegative integers')
        block = address // line_bytes
        line, tag = block % lines, block // lines
        trace.append(CacheAccess(address, block, line, tag, address % line_bytes, tags[line] == tag))
        tags[line] = tag
    return trace


def page_trace(pages, frames=2):
    """Demand paging with LRU; initially empty, no TLB or dirty-write model."""
    if frames <= 0:
        raise ValueError('At least one frame is required')
    resident = []  # Least recently used first; these are page IDs, not addresses.
    result = []
    for page in pages:
        hit = page in resident
        evicted = None
        if hit:
            resident.remove(page)
        elif len(resident) == frames:
            evicted = resident.pop(0)
        resident.append(page)
        result.append(dict(page=page, fault=not hit, evicted=evicted, resident=list(resident)))
    return result


def translate(address, page_bytes, table, write=False):
    """A supplied page table distinguishes absent mappings, permissions and residency."""
    if address < 0 or page_bytes <= 0:
        raise ValueError('Invalid virtual address or page size')
    page, offset = divmod(address, page_bytes)
    if page not in table:
        return dict(page=page, offset=offset, state='unmapped')
    entry = table[page]
    if write and not entry['writable']:
        return dict(page=page, offset=offset, state='protection fault')
    if not entry['present']:
        return dict(page=page, offset=offset, state='not resident')
    return dict(page=page, offset=offset, state='resident',
                physical=entry['frame'] * page_bytes + offset)


def main():
    records = [(2, 'A'), (1, 'B'), (2, 'C'), (1, 'D')]
    print('stable sort:', merge_sort(records, key=lambda item: item[0]))
    print('unstable selection sort:', selection_sort(records, key=lambda item: item[0]))
    print('lower_bound sorted keys [1,1,2,2], target 2:', bisect_left([1,1,2,2],2))
    table, path = edit_distance('cat', 'cut')
    print('edit cat -> cut:', table[-1][-1])
    for row in table:
        print('edit row:', row)
    print('edit operations:', path)
    accesses = cache_trace([0, 1, 8, 0, 4, 5])
    print('cache address/block/line/tag/offset/result:', [(r.address, r.block, r.line, r.tag, r.offset, 'hit' if r.hit else 'miss') for r in accesses])
    print('cache hits:', sum(r.hit for r in accesses), 'of', len(accesses))
    pages = page_trace([0, 1, 0, 2, 1])
    print('LRU pages:', [(r['page'], r['fault'], r['evicted'], r['resident']) for r in pages])
    print('page faults:', sum(r['fault'] for r in pages))
    table = {1: dict(present=True, frame=3, writable=False),
             2: dict(present=False, frame=None, writable=True)}
    for address, write in [(6, False), (6, True), (9, False), (14, False)]:
        print('translate:', address, 'write' if write else 'read', translate(address, 4, table, write))


if __name__ == '__main__':
    main()
