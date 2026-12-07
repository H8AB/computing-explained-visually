# Program structures / 程序的执行结构

Run `python3 programs.py` using Python 3.9+ and the standard library. The recorded
actual output is `expected-output.txt`. Maintainer checks use
`python3 -m unittest -v`; these are release checks rather than reader assignments.

`sum_down(2, trail)` has separate local `offset` bindings in three calls and one
shared mutable list. It returns 3, records `[2,1,0]` and leaves the global
`offset=10`. `checked_sum_down` is an additional owner-supplied input boundary
for integers 0–50; it is separate from the core function displayed in the poster.
The bounded input keeps this demonstration below ordinary recursion limits.

The hand-written arithmetic interpreter tokenizes ASCII integer literals, `+`,
`*` and parentheses; its recursive-descent grammar gives multiplication higher
precedence. It produces and interprets an explicit tuple AST: `2+3*4` becomes
14 and `(2+3)*4` becomes 20. Unsupported characters, malformed expressions and
unconsumed tokens are rejected. Source is limited to 256 characters. There is
no `eval`, `exec`, filesystem access, identifier lookup, or model/tool execution.
This size limit is not a general-purpose sandbox or resource-isolation guarantee.

An annotated integer subtraction still returns -1 for stock=1, quantity=2.
`reserve_checked` adds the actual business checks and rejects that reservation.
This Python example does not compile or emulate the Rust ownership examples;
the lesson explains their separate language-level guarantees and limits.

`ToyHashTable` uses an ASCII character-code sum and separate chaining. Equal
hashes still require full key comparison. Adding the fourth distinct key triggers
4→8 buckets; existing keys are rehashed, while `ad` and `bc` still collide.
Updating a key preserves size. Tests compare many operations with a separate
reference mapping. This deliberately weak hash illustrates collisions and does
not reproduce Python dict internals or measure production performance.

使用Python 3.9及以上版本运行`python3 programs.py`，可查看实际输出与维护测试。
递归例子区分每层调用的局部变量、共享列表和全局变量；入口额外限制0–50，避免把无界递归当作安全输入。
小算术解释器实际完成词法分析、语法树构建和执行，处理优先级与括号，并拒绝三类非法输入。
它没有变量、函数调用和文件访问，不能据此声称已构造通用安全沙箱。

库存例子说明类型标注不等于业务正确性；显式检查才落实数量规则。Rust所有权在课文中独立说明，
这里没有假称已用Python实现或编译Rust。哈希表使用明确的ASCII求和函数和链式桶，
查找比较完整键，扩容重新计算桶位置；相同哈希值仍可能冲突。实现与维护测试使用合成数据，未进行真实性能跑分。
