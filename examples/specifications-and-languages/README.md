# Specifications and formal languages / 程序规格与形式语言

Complete offline worked examples for articles 157–160. Python 3.9+ standard
library; no accounts, network, external code or AI API.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The fixed ASCII input `red blue red` has 12 bytes and three case-sensitive
whitespace-separated tokens. Counting is a declared problem; the actual string
is an instance, UTF-8 is a representation, and byte/token/distinct-key counts
are different sizes. Python whitespace splitting performs no case folding or
Unicode normalization and is not the tokenizer of a language model.

Repeated subtraction implements a deliberately simple division procedure.
Preconditions exclude booleans and require integers a≥0,b>0. Each trace state
satisfies a=bq+r and r≥0; each iteration decreases r by b. On exit r<b. For 17/5,
the full states are (0,17),(1,12),(2,7),(3,2). Positive b establishes termination;
an invalid divisor is rejected, not silently assigned a successful result.
The loop takes q iterations and is not promised efficient in the bit length of
large inputs. Maintainer checks compare it with Python divmod over 1,515 cases.

The four-state DFA accepts exactly strings over {a,b} ending in `abb`.
`aabb` accepts, `abba` fails although it contains an earlier matching substring.
Full matching, substring search and rejection outside the alphabet are distinct.
Maintainer checks enumerate all 511 strings of length ≤8 against an independent
suffix predicate. This does not model regex backreferences or every engine's
execution cost.

The last table is a finite rendering of a proof by contradiction. If a proposed
total correct H answers whether D(D) halts, the defined diagonal program has the
opposite behavior in either case. The table does not implement H, execute D or
run an infinite loop. It is not empirical evidence for undecidability, a proof
that every useful analysis is impossible, or a complete theorem prover.

本例实际运行固定文本计数、整数循环与有限状态机，分别核对输入表示、程序契约和
完整匹配。停机问题只展示有限的逻辑分情况表，不执行无限循环，也不冒充通用程序
分析器。维护检查不是读者练习；图中教学条件与未覆盖范围均在上文说明。
