# Scheduling and bounded handoff / 调度与有界交接

Lesson43, original unitT05-L3. Standard-library Python3.9+; checked with
Python3.9.6 on2026-12-06. From this directory:

```sh
python3 scheduling.py
python3 -m unittest -v
python3 scheduling.py --observe
```

The actual stable first command output is in `expected-output.txt`. The optional
observation command adds host-dependent measurements, intentionally absent from
that exact-output file. No external services, files or packages are required.

第43课，对应T05-L3，仅用Python标准库，兼容3.9+；2026-12-06在3.9.6核对。
期望输出来自第一条命令实际stdout。可选观察会输出随机器和每次运行变化的数据，
不写进固定期望文件。不依赖外部服务、数据文件或第三方包。

## Deterministic CPU model / 确定性CPU模型

One CPU; all arrivals0; FIFO tie orderA,B,C; CPU burstsA5,B3,C1. No I/O,
context-switch cost, priorities or multicore behavior. Intervals are half-open.
These are abstract time units, not seconds measured from Python threads.

FCFS: `A[0,5) B[5,8) C[8,9)`.
RR quantum2: `A[0,2) B[2,4) C[4,5) A[5,7) B[7,8) A[8,9)`.

| Job | FCFS finish /wait /response | RR finish /wait /response |
| --- | --- | --- |
| A | 5 /0 /0 | 9 /4 /0 |
| B | 8 /5 /5 | 8 /5 /2 |
| C | 9 /8 /8 | 5 /4 /4 |

Waiting=finish−arrival−CPUburst (valid for this CPU-only model).
Response=firststart−arrival, **not first user-visible output**.
Both mean waits13/3. Mean responsesFCFS13/3,RR2. RR improves this mean response
but not mean waiting; A completes later. This does not prove universal RR
superiority. Quantum at least5 gives FCFS for these inputs. Tests verify intervals,
metrics, continuous coverage and per-job CPU conservation for several quanta.

模型单CPU，全部时刻0到达，顺序A/B/C，工作量5/3/1；忽略I/O、切换成本、优先级
和多核。区间左闭右开，单位抽象，不是测到的秒数。等待=完成−到达−CPU工作量；
响应指首次分配CPU，**不是用户首次看到答案**。两种平均等待都13/3，平均响应分别
13/3与2；本例RR仅改善平均首次响应，A更晚完成，不能推广为总是更优。
时间片至少5时此输入等同FCFS。测试验证完整区间、指标、连续覆盖和各任务工作守恒。

## Actual Queue handoff / 实际队列交接

`producer_consumer()` uses Queue(maxsize=2), one producer and one non-daemon
consumer. Inputs0,1,2,3,4 plus a unique sentinel produce squares[0,1,4,9,16].
A full queue blocks put; an empty queue blocks get. Queue owns internal locking.
The consumer alone writes results; main reads only after worker.join.
Every get—including sentinel—has task_done in finally. queue.join waits for
all task acknowledgments; worker.join separately waits for thread exit.
No sleeps or race-dependent assertions. Thread interleaving is deliberately
unspecified. The five integers are controlled valid input; the demonstration
has no failing processing function or multiworker recovery path. If extended
with fallible work, it needs explicit error propagation/cancellation and cleanup.
It is not durable or an end-to-end exactly-once work queue.

真实样例使用容量2的Queue、一个生产者与一个非守护消费者，依次接收0到4和唯一哨兵，
输出平方[0,1,4,9,16]。队满put等待、队空get等待；队列负责内部锁。消费者独占写结果，
主线程等待worker.join之后读取。每次get，包括哨兵，均在finally内task_done；
queue.join等任务确认，worker.join等线程退出，二者不同。不使用sleep制造竞争，
也不要求某种线程交错。输入受控且处理不会失败；若加入会失败的工作，还需错误传播、
取消与清理。本例不支持崩溃恢复，不是持久化或端到端恰好一次队列。

## Resource observations / 资源观察

`--observe` reports elapsed seconds (perf_counter, includes waiting), current
process CPU seconds (process_time, user+system CPU across its threads), live
Python Thread objects after work (active_count), and worker termination.
The thread count is not OS runnable-task count, CPU capacity or GPU utilization.
These measurements are a short demonstration, not a machine performance rating,
and scheduling-model time units must never be compared with these seconds.

--observe中墙钟包含等待，进程CPU时间统计本进程使用的CPU时间，active_count只是
存活Python线程对象数；不等于系统可运行任务、CPU容量或GPU利用率。本短例不是机器
性能评级，调度模型时间单位不可与实测秒数混为一谈。
