# Software mechanisms / 编程与算法机制

Complete offline reproductions for selected Season 10 traces, not exercises.
Python 3.9+ standard library; no packages, accounts, AI calls or external network.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

`workflow.py` follows nested aliases versus independent copies; repeated pure and
mutating totals; an explicit shipping boundary; and actual temporary CSV/report
files with pre-publication validation, a same-directory candidate, replacement,
and an injected pre-replacement failure. Monetary values are fictional CNY
integer cents. The file contract rejects duplicate/blank IDs, malformed columns,
non-ASCII-digit amounts, and any amount or total above 99999999999 cents. The input
cannot be its own output. Temporary paths are cleaned up.

`models.py` implements stable numeric-priority selection, BFS, nonnegative-weight
Dijkstra with stale queue-entry checks, equality-return binary search, linear
search, earliest-finish interval selection, greedy coin selection and dynamic
programming as its counterexample oracle. It also checks sorting order separately
from preservation of the input multiset.

The fixed graph makes BFS choose S→B→T (2 edges, weight 5), while Dijkstra chooses
S→A→C→T (3 edges, weight 3). Four search queries cost 22 linear versus 11 binary probes;
adding an explicitly synthetic sort cost 40 yields strict break-even at 4 groups.
These are selected-operation counts, not hardware timings or a sort benchmark.
Weighted scheduling has a different objective from maximum interval count.

Maintainer checks use filesystem failure preservation, identity checks, exact
boundary values, exhaustive simple paths/subsets and independent enumeration.
They do not prove universal correctness, assess coding-agent accuracy, execute a
release pipeline or certify software provenance.

The local replacement model is single-writer and does not implement fsync,
power-failure simulation, preservation of all file metadata, concurrent-writer
coordination, backups or cross-service transactions. No crash-durability promise
follows from the observed process-level tests. Crypto/security controls and Git
mechanisms are explained in the lessons, not implemented by this example.

本例完整复算第十期选定轨迹，不设练习。金额为虚构人民币整数分；程序只使用标准库，
在临时目录中演示真实CSV校验和原子路径替换，输入错误或替换前异常保留旧报告。
单笔及总额上限均为99999999999分。它没有实现断电持久化、并发写入协调或备份恢复。

图算法、堆、查找和贪心反例采用明确输入；计数单位是指定操作，不是机器耗时。
维护检查使用身份关系、文件保留、独立边界、穷举路径及子集等依据。
本例不调用AI、不测量智能体能力，也不冒充Git、发布系统或供应链认证实现。
