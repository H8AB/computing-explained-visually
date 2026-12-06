# Task selection with greedy and dynamic programming / 贪心与动态规划的任务选择

A complete example for lesson 52. Python 3.9+ and the standard library; no install,
network request, model call, user data or file writes. Read the checked result or run:

```sh
python3 optimize.py
python3 -m unittest -v
```

`expected-output.txt` records actual stdout. The six maintainer tests include an
independent subset oracle on 250 reproducible small instances, a greedy counterexample,
invalid inputs and a check that one task cannot be selected repeatedly.

## What the numbers mean

There are 50 minutes and three indivisible tasks. A takes 10 minutes for 60 hypothetical
value points, B takes 20 for 100, and C takes 30 for 120. Each may be chosen at most once.
Times and values are fixed nonnegative teaching assumptions; values add, tasks do not
interact, and execution is sequential. The goal is maximum value within the budget,
not maximum value per minute or minimum elapsed time.

Choosing by value/minute takes A then B: 30 minutes, 160 points. B+C instead uses 50
minutes for 220 points. The exact dynamic program stores D[i][w], the best value using
the first i tasks within w minutes. Skip task i, or take it and use the previous row
with its duration removed. At D[3][50], skip gives 160; take gives 120+D[2][20]=220.
Backtracking reconstructs B,C. An independent oracle checks all eight subsets.

The table takes O(nW) time and space, assuming constant-cost arithmetic. W is the
numeric minute budget, not its binary input length: this is pseudo-polynomial.
Finer time units increase W. The oracle deliberately stops above 20 tasks; its finite
checks are not a general proof. Real scheduling can include dependencies, uncertain
durations, nonadditive benefits and deadlines that this model omits. AI-proposed
choices need the same objective, constraints and independent checks.

## 数值与边界

这是第52课的完整示例，使用Python3.9及以上版本和标准库。不需要安装包，不联网，
不调用模型，不读取个人数据，也不写数据文件。上面的命令可复现实际输出和六项维护
测试；测试含250个固定随机种子生成的小实例，并由独立子集枚举核对最优值。

假设有50分钟和三个不可拆分的任务：A耗时10分钟、价值60分，B耗时20分钟、价值
100分，C耗时30分钟、价值120分。每个任务最多选一次，顺序执行，耗时固定，价值
可以直接相加。这些分数只是教学假设，目标是在时间预算内获得最高总分。

按“每分钟价值”贪心选择会选A+B：耗时30分钟、总分160。动态规划选B+C：耗时
50分钟、总分220。D[i][w]表示前i个任务在w分钟内能取得的最高分；每一步比较
“不选当前任务”和“选当前任务后，剩余时间可从上一行取得的分数”。
D[3][50]的两项是160和120+D[2][20]=220，回溯得到B、C。枚举全部八个子集也得到220。

表的时间和空间开销均为O(nW)，这里把一次算术操作视为常数开销。W是分钟预算的
数值，不是其二进制表示长度，因此属于伪多项式；时间粒度更细时，W也会变大。
枚举核对器最多接收20个任务。有界测试不是普遍证明。真实排程还可能有前后依赖、
耗时不确定、价值不能相加等条件；本示例没有包含这些条件，也不测量真实排程速度。
