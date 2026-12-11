# Hardware resources and yield / 硬件资源与良率

Complete offline worked examples for articles 169–172. Python 3.9+ standard library.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

Four identical jobs arrive together and each needs 50 ms on an ideal worker.
One worker finishes at 50/100/150/200 ms, two at 50/50/100/100. Mean request
latency is 125 versus 75 ms; individual service time remains 50. Finite-batch
throughput 20 versus 40 requests/s uses that batch's completion window. These
are not measured CPU, AI serving or steady-state capacity results; job independence,
zero overhead and absence of another bottleneck are supplied assumptions.

The two-input mux evaluates y=(NOT s AND a) OR (s AND b) for all eight bit inputs.
A separate clocked state model stores its input only at a selected edge. The
model distinguishes combinational output from stored state, without simulating
physical transistors, propagation delay, setup/hold violations or metastability.

Both cache models have four 16-byte lines and start empty. Direct mapping uses
four sets; two-way associativity uses two sets and LRU replacement. Byte addresses
0 and 64 have block numbers 0 and 4 and collide in direct set 0. The four-request
trace misses four times directly, versus two misses/two hits with associativity.
Offset, index, tag and contents are recorded separately. No CPU timing, dirty
writeback, coherence or universally free associativity improvement is implied.

The yield example uses fictional supplied aggregate ratios and costs: 20 wafers,
200 gross dies each, 80% good dies, four good dies per package, then 90% assembly
yield. The model gives 3,200 good dies, 800 attempts and 720 expected good packages.
Wafers cost 200,000 USD and assembly 40,000, totaling 240,000; expected unit cost
is 1000/3 USD. An independent capacity cap of 500 assembly attempts gives 450
expected good packages. No cost-per-good is computed for that capped case because
inventory allocation would need another assumption. Ratios are not actual foundry
data, prices, stochastic confidence intervals or forecasts. Binning, rework,
correlation, inventory and other resources are outside this teaching model.

本例的并行时钟、数字逻辑和缓存是明确条件下的模型，良率和美元成本全部虚构。
不测真实硬件或厂商产能。容量相同的缓存可以因映射产生不同命中率，但成本、时序、
一致性和其他资源仍需另外分析；期望数量也不等于每批生产必然得到的数量。
