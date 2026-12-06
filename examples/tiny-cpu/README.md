# Inspecting a miniature CPU / 给微型CPU做体检

Lesson41, original unitT04-L3. Python standard library only; compatible with
Python3.9+ (checked with Python3.9.6 on2026-12-06). From this directory:

```sh
python3 cpu.py
python3 -m unittest -v
```

`expected-output.txt` is the actual stable stdout of `cpu.py`. Tests check the
entire architectural trace, malformed instructions/registers, addresses,
overflow without mutation, fetch bounds, halted-state behavior, step limit,
block reuse and replacement. No network, file writes, packages or timing benchmark.

第41课，对应T04-L3。仅用Python标准库，兼容3.9+，2026-12-06在3.9.6核对。
本目录运行以上命令。期望输出保存实际stdout；测试覆盖完整状态、非法指令/寄存器/
地址、溢出后状态不变、取指边界、停止与步数限制，以及缓存整块复用和替换。
不访问网络、不写数据文件，也不测硬件性能。

## Instruction machine / 指令机

Instruction list and data RAM are **separate**. PC is an instruction index,
not a byte address. R1 and every RAM cell hold an **unsigned8-bit** integer0–255.
Initially PC=0, R1=0, RAM=[40,0,0,0], halted=False.

| Instruction | State after success |
| --- | --- |
| `LOAD R1,[0]` | PC=1, R1=40, RAM=[40,0,0,0] |
| `ADD R1,2` | PC=2, R1=42, RAM=[40,0,0,0] |
| `STORE R1,[1]` | PC=3, R1=42, RAM=[40,42,0,0] |
| `HALT` | PC=3, R1=42, RAM=[40,42,0,0], halted=True |

Syntax is intentionally strict: only R1, nonnegative decimal operands and the
shown spaces/punctuation. RAM addresses must exist; the constructor validates
byte values. ADD immediate must be0–255. **Overflow raises MachineError; it does
not wrap or saturate. Every rejected step preserves PC, R1, RAM and halted.**
The demo loads255 then adds2 to show that policy. A missing HALT can cause a
fetch-bounds error; run also enforces a maximum-step guard. HALT keeps PC on
itself by convention. The model has no jumps, instruction bytes, pipeline,
cache attached to the CPU, privileged mode, interrupts or cycle accounting.

程序列表和数据RAM分离；PC是指令序号。R1与RAM单元均为0–255的8位无符号数。
语法严格，仅支持R1、非负十进制参数及表中空格标点。地址必须存在，ADD立即数也须
在0–255内。**溢出报错，不回绕、不饱和；被拒绝的一步不改变任何机器状态。**
演示先载入255再加2。缺少HALT会取指越界，run也有步数上限。HALT保持PC不变是
本模型约定；不模拟跳转、机器码、流水线、特权、中断或物理周期。

## Independent read-cache model / 独立读取缓存模型

Two direct-mapped lines; each holds one2-byte block; initially invalid.
For address a: block=a//2, line=block%2, tag=block//2. A hit needs the stored
tag to match in that line; a miss replaces that line's tag. Only tags/outcomes
are modeled, not stored bytes, write policy, coherence or access latency.

| Address | Block | Line | Tag | Outcome |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | MISS, brings addresses0&1 |
| 1 | 0 | 0 | 0 | HIT, spatial reuse |
| 0 | 0 | 0 | 0 | HIT, temporal reuse |
| 4 | 2 | 0 | 1 | MISS, replaces block0 |
| 0 | 0 | 0 | 0 | MISS, reloads block0 |

**2hits /3misses.** Line1 remaining unused cannot prevent a line0 conflict.
The trace is independent of the CPU program; counts do not measure hardware
speed or predict AI accelerator performance.

两个直接映射行，每块2字节，初始无效。块号=a//2，行号=块号%2，标签=块号//2。
匹配标签才命中，否则替换选中行；只模拟标签和结果，不存字节、不模拟写策略、一致性
或延迟。访问0、1、0、4、0得到**2次命中、3次未命中**。行1空闲不能阻止行0冲突。
本轨迹独立于CPU程序，不代表真实速度，也不预测AI加速器表现。
