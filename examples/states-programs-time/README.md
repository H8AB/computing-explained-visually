# States, programs and time / 状态、程序与时间

Complete offline worked examples for articles 161–164. Python 3.9+ standard
library plus an installed IANA time-zone database, as available on this host and
the project's Linux CI. If ZoneInfo raises ZoneInfoNotFoundError, install your
operating system's tzdata before running; the example does not fetch packages.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The first calculation uses two ideal amplitudes and exact matrix definitions
evaluated with floating-point arithmetic. H twice restores the starting basis
state; H-Z-H changes |0> to |1>. An intervening measurement after the first H
produces a classical mixture, whose subsequent measurement after H is 50/50.
These are analytically specified probabilities, not frequencies sampled from a
quantum device. No quantum noise, physical gates or measured advantage is modeled.

The program example parses, compiles and executes one fixed trusted source
string: a=7, b=5, print(a+b). AST BinOp/Add and stdout 12 are actually observed.
It does not execute user-supplied code, implement a secure sandbox, freeze exact
version-dependent bytecode, or show that all languages share Python's execution
path. Native linking/loading and JIT behavior in the article are conceptual.

Three order records use CNY cents and nonnegative integer item counts. The zero
count skips division; B averages 600 cents and qualifies, C averages 400 and does
not. The deliberately reversed guard raises ZeroDivisionError. Integer floor
division is explicit, and maintainer checks cover the 500-cent threshold.

The time examples use aware UTC instants and named IANA zones. One instant crosses
Shanghai's date boundary. On 1 November 2026 two distinct UTC instants map to the
same New York 01:30 label with different offsets and folds. Their UTC difference
is 3,600 seconds. Do not infer elapsed time from the local label or use subtraction
that ignores a fold; preserve the instant, offset and intended zone. Rules come
from the installed database, with no particular tzdb version invented here.

本例只做理想状态向量计算、固定可信Python程序运行、订单条件分支与有时区时间
转换。量子概率不是设备测量，固定代码执行不是安全沙箱，时区规则也不是永远不变。
显示日期与真实时刻、排版相同的本地时间与实际间隔，必须分别处理。
