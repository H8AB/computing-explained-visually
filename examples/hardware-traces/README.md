# Hardware traces / 硬件机制复算

Complete teaching models for articles 121–124. Python 3.9+ standard library only.
No hardware access, AI API or external network is used.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The full adder computes four columns for 0111+0011=1010. The same result bits mean
unsigned 10 or signed two's-complement −6; carry-out is 0 and signed overflow is true.
The maintainer check compares every pair of four-bit inputs with independent
integer arithmetic and the signed representable range.

The pipeline scheduler derives the IF/ID/EX/MEM/WB schedule from register data
availability: single issue, in order, one cycle per stage, full forwarding,
LOAD data ready after MEM and arithmetic after EX. The immediate load consumer
waits one cycle; the following ADD can use forwarding. The three-instruction
example finishes at cycle 8 rather than the independent-instruction baseline 7.
Branches, cache misses, memory contention and real processor timing are excluded.

A separate nonoverlapping instruction machine executes LOAD, LOAD, ADD, STORE,
HALT on memory 7 and 5. It stores 12. The five retired instructions, including HALT,
cost 14 cycles with opcode costs 4,4,1,4,1; an explicit cost change gives 8 cycles.
Instruction fetch is included in the supplied costs. CPI changes 2.8→1.6; at the
same frequency the model speedup is 1.75. This is a distinct model from the pipeline.

The roofline calculation uses decimal GB/TB: 2 GB of reads and 4 G operations at
1 TB/s and 100 T operations/s yield optimistic bounds 2 ms for memory and 0.04 ms for
compute. The maximum is a lower bound, not observed latency. It ignores weights
reuse changes, KV memory, activations, communication, scheduling and energy.
Doubling compute leaves the 2 ms bound unchanged; doubling bandwidth gives 1 ms.

完整示例复算四位加法、明确条件下的流水线、逐指令状态，以及带宽和计算下界。
这些是教学模型，不是真实CPU/GPU测量；流水线与逐条执行机器采用不同假设。
二进制位的解释、指令计数、单位和排除项均须与图中条件一起阅读。
