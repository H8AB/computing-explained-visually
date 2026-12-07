# Algorithms and memory models / 算法与内存模型

Run `python3 models.py` using Python 3.9+ and the standard library. Actual stdout
is retained in `expected-output.txt`. `python3 -m unittest -v` runs maintainer
checks; no exercise or installation is required to read the explanations.

Stable merge sort preserves arrival labels B,D,A,C among equal priority keys.
A strict-minimum selection sort with swapping produces sorted keys but B,D,C,A:
A and C have reversed order. A standard-library lower bound returns index 2 for
target 2 in `[1,1,2,2]`; membership still requires equality and a valid index.

Levenshtein distance counts unit-cost insertion, deletion and substitution of
individual Python Unicode code points. The full table for `cat`→`cut` has result
1; one path substitutes `a` with `u`. Returned edit positions refer to the original
source and are explanatory, not an in-place patch API. Tests compare all small
binary-alphabet words through length two with an independent breadth-first
shortest-path oracle. There is no transposition operation or semantic-similarity
claim; text normalization and grapheme choice change the problem definition.

The read-only direct-mapped cache starts empty, with two lines of four bytes.
Byte addresses `[0,1,8,0,4,5]` give two hits and four misses. Every access reports
block, line, tag and byte offset. The model omits timing, associativity, writes,
prefetch, coherence and real CPU/GPU geometry; hit counts are simulated results.

The four-byte paging example maps virtual address 6 to page 1, offset 2, frame 3,
physical address 14. Separate outcomes distinguish a protected write, a valid
nonresident page and an unmapped address. The model does not implement a TLB,
page-table walk, OS trap handler or real allocation. A separate clean-page LRU
model with two frames and page IDs `[0,1,0,2,1]` has four faults. Its resident list
is ordered least→most recently used; it is not a frame-location array. No hardware
latency or operating-system performance is measured.

使用Python 3.9及以上版本运行`python3 models.py`，实际输出、完整代码和维护测试均可查看。
稳定归并排序与交换式选择排序用同一批记录比较，说明“键已排序”与“相同键保留到达顺序”不同。
编辑距离使用完整动态规划表和回溯；独立的广度优先搜索在小输入上核对最优值。
它按码点计数，未实现字素分组、相邻交换或语义相似度。

缓存模拟明确使用字节地址、两条缓存行和每行4字节，列出块、行、标记、偏移与命中状态。
虚拟内存例子区分地址转换、写保护、未驻留和未映射；另一个LRU例子按页号跟踪置换。
TLB未命中不必触发缺页；这些程序没有实现真实TLB或操作系统缺页处理。
全部计数来自约定的教学模型，不能外推到具体CPU、GPU或操作系统的耗时。
