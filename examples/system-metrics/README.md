# Performance bounds and service indicators / 性能约束与服务指标

Run with Python 3.9 or later, from this directory:

```sh
python3 metrics.py
python3 -m unittest -v
```

The script reproduces lessons 53 and 56 arithmetic using deliberately hypothetical
inputs. `expected-output.txt` is actual recorded output. It performs no network
access, measures no hardware, calls no model and writes no files.

The roofline calculation assumes ideal overlap and reports a lower time bound,
not a speed prediction. Decimal GB is used. The Amdahl calculation fixes total
work and ignores coordination overhead; weight sizes exclude scales, KV cache,
activations and runtime storage. Quantization quality needs separate evaluation.

The request SLI counts 100,000 eligible requests and 140 bad ones over a 30-day
window. The time-based 43.2-minute example is a different SLI and cannot be
converted from request failures without time measurements. Latency percentiles
use the nearest-rank definition; a no-traffic window returns no observed ratio.
Capacity arithmetic counts worker occupancy, not CPU time or an automatic
thread-count recommendation. Real deployments need measured headroom.

本脚本复算第53和56课的假设数据，不测试实际硬件、不调用模型、不联网，
也不写入文件。输出见实际运行保存的 `expected-output.txt`。
性能部分区分计算和传输时间的理论下限，理想重叠时取两者较大值；
Amdahl 定律按固定工作量计算，未计协调开销。权重容量不是模型运行总内存。

服务部分明确请求分母、30天窗口和最近秩百分位定义。没有请求时没有实测成功率，
不能记为100%。按请求数与按时间定义的目标是两种指标，不能直接互换。
两名工作者完全忙碌是理想占用量，真实服务还需余量与测量。

Six maintainer checks cover differing bottlenecks, serial/parallel limits, exact
error budgets and no traffic, percentile order/definition, and invalid inputs.
They check the teaching calculation; they do not validate a deployed service.
