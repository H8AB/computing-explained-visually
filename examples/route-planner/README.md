# Measurable routes / 可测量路线

Complete offline demonstration for lessons 39–40. Python 3.9+ standard library;
no packages, map service, network, API or student tasks. Use a supported Python
release where possible; 3.9 is the code's syntax compatibility floor.

第 39–40 课的完整离线演示，仅用 Python 3.9+ 标准库，无安装包、地图服务、
网络、API 或读者作业。建议使用仍受支持的 Python；3.9 仅为语法兼容下限。

```sh
python3 planner.py
python3 planner.py --timing
python3 -m unittest -v
```

`expected-output.txt` is the actual untimed first-command output. Optional timing
is measured locally with `perf_counter_ns`, not inserted as a constant. Each timed
interval includes that function's graph validation, search and path reconstruction;
it excludes JSON loading, printing, the other algorithm and tests. The ns unit
does not imply nanosecond clock precision. These four nodes are too small for a
general speed claim; repeat runs, record Python/platform, scale and graph shape
before interpreting timings. Operational counters are defined separately below.

`expected-output.txt` 是首条无计时命令的实际输出。`--timing` 用 `perf_counter_ns`
实际测量每次函数的校验、搜索和路径重建，不含 JSON 加载、打印、另一算法或测试。
ns 单位不代表时钟有纳秒精度。四节点不能支撑普遍快慢结论；解释性能还需重复测量、
记录 Python/平台、规模和图形态。操作计数与耗时分开呈现。

## Input and output / 输入输出

`graph.json` is the shared lesson-39/40 fixture. It is **directed**: A→B costs 1,
B→C 1, C→D 1, A→D 8, A→C 4, B→D 5. V=4, E=6; the numbers are abstract additive
teaching costs, not measured travel times. No reverse edges are implied.

`graph.json` 是两课共用的**有向图**：A→B=1、B→C=1、C→D=1、A→D=8、
A→C=4、B→D=5。V=4、E=6；数值是可相加的教学成本，不是实际路程或时间。
没有画出的反向边不存在。

Functions take a nonempty dictionary of nonempty string node names to adjacency
dictionaries. All neighbors, start and goal must be registered nodes. Weights must
have exact Python type `int` and be ≥0: negative numbers, booleans, floats including
NaN/infinity, strings and missing values raise ValueError. Rejecting even `1.0`
is this demonstration's integer-unit contract, not a mathematical Dijkstra limit.
Validate the entire graph, including unreachable components, before searching.
One edge per ordered pair; dictionaries cannot represent parallel edges.

函数输入为非空字典：非空字符串节点名对应邻接字典。所有邻居、起点、终点都必须
已登记。边权必须是精确 `int` 且 ≥0；负数、布尔值、包括 NaN/无穷大的浮点数、
字符串和空值均抛 ValueError。连 `1.0` 也拒绝是整数单位契约，不是 Dijkstra
的数学限制。搜索前校验整个图，包括不可达部分；字典每个有序点对至多一条边。

Both algorithms return an immutable Result: a tuple of path nodes, summed cost,
hops, nodes popped and edges examined. Unreachable is `path=(), cost=None,
hops=None`, distinct from start=goal, whose path contains one node and has cost/hops
zero. No graph mutation. Equal optima need not return the same path. BFS visits
neighbors in dictionary insertion order; heap ties use node-name order here.

两算法返回不可变 Result，包括节点路径元组、总成本、跳数及操作计数。
不可达为 `path=(), cost=None, hops=None`；起终点相同则路径含该节点、成本和跳数
均为零。函数不修改图；最优成本相同不要求返回同一路径。BFS 按邻接字典插入次序
访问邻居，堆的同成本候选在本例按节点名排序。

## What runs / 执行机制

BFS uses `deque`, marks a node at enqueue, and records its first predecessor.
FIFO layers guarantee fewest hops; on this fixture it returns A→D, one hop, cost
8. It does not minimize weighted cost. Dijkstra uses a min-heap, distances and
predecessors. Relaxation replaces a candidate only on strict improvement; stale
heap entries are skipped. Stop when the goal is popped at its current distance,
not when first discovered. A→B→C→D costs 3 in three hops. Nonnegative weights
justify finalization, including zero-cost edges/cycles; negative costs are rejected.

BFS 用 deque，在入队时标记并记录首次前驱；先进先出的分层保证边数最少。
本图返回 A→D，一跳、成本 8，不优化带权总成本。Dijkstra 使用最小堆、距离和
前驱表；只有严格更小才松弛，旧候选弹出时跳过。目标按当前最小距离出堆才停止，
不能发现目标就停。A→B→C→D 三跳成本 3；非负条件支持确定距离，零权边/环允许。

`popped` counts nodes removed for expansion or goal checking, excluding stale
Dijkstra entries. `edges_examined` counts outgoing edges visited before stopping;
it excludes validation. Early goal stopping means these need not equal V or E.
Reading/validating an adjacency graph costs O(V+E). BFS search is O(V+E) worst
case with O(V) extra search storage. This lazy heap implementation can hold O(E)
candidates: use O(V+E log(E+1)) time and O(V+E) extra storage bounds, rather than
pretending an indexed decrease-key heap was implemented. These bounds assume
constant-time dictionary operations and bounded-cost weight arithmetic.

`popped` 计用于展开或目标检查的有效弹出节点，不计 Dijkstra 旧候选；
`edges_examined` 只计搜索中检查的出边，不含校验。提前停止时不等于 V/E。
读入及校验邻接图为 O(V+E)，BFS 搜索最坏 O(V+E)、额外空间 O(V)。
本例懒更新堆可存 O(E) 个候选，因此采用 O(V+E log(E+1)) 时间、O(V+E)
额外空间界，不冒称实现了支持 decrease-key 的索引堆。界限假设字典操作和边权运算
按常数成本计；任意大整数会增加实际算术成本。

## Tests and interpretation / 测试及解释

Known answers, unreachable nodes, identity routes, a zero-cost cycle, stale heap
entries, early-goal errors and invalid inputs have targeted tests. An independent
simple-path enumerator checks Dijkstra distances on all 3^6=729 three-node directed
graphs with no self-loops, each edge absent/0/1, for all 9 start-goal pairs: 6561
queries. Nonnegative cycles can be removed without raising cost, so a simple path
contains an optimum. A separate 2^6=64 unit-weight graph family compares BFS hops,
Dijkstra cost and the independent oracle, 576 queries. Tied paths are compared by
objective value, not exact node sequence. These finite checks are stronger than
testing one picture, but are not a universal proof or road-navigation validation.

定向测试覆盖已知答案、不可达、自身路线、零权环、旧堆候选、过早停止及错误输入。
独立简单路径枚举器核对三节点无自环图：六条可能有向边各取缺边/0/1，共 729 图，
每图 9 对起终点，共 6561 次距离核对。非负环可以删除而不增加成本，因此存在
简单最优路径。另对六边各取缺边/单位权的 64 图比较 BFS 跳数、Dijkstra 成本及
独立 oracle，共 576 查询；有并列解时比目标值，不强求路径相同。
这些有界测试不能代替任意输入的证明，也不是道路导航认证。

Real routing has changing traffic, restrictions, inconsistent units and objectives
such as accessibility or reliability. AI can propose a graph or implementation;
it cannot supply missing edges, a correct objective or test evidence by fluency.

真实路线还有动态交通、通行限制、单位一致性和无障碍/可靠性等目标。
AI 可以提出图或代码，流畅解释不能补齐缺边、正确目标与验证证据。
