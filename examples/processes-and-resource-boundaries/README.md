# Processes and resource boundaries / 进程与资源边界

Complete offline examples for articles 173–176. Python 3.9+ standard library,
targeting macOS and Linux. Actual verification environments are recorded in release checks. No privileged operations, Docker,
kernel configuration, network, packages or AI API.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The first model has one ideal CPU, nonpreemptive FCFS CPU bursts and overlapping
I/O. A runs 0–1, blocks 1–3, then runs 3–5; B runs 1–3. B waits ready for one
unit and A for zero; A's blocked I/O time is not ready-queue waiting. Five units
of CPU work fit in a five-unit window, compared with seven without overlapping
the supplied I/O. This is not actual OS monitoring or a two-core experiment.

The subprocess example genuinely launches a fixed trusted child using an explicit
argument vector and no shell. Parent input/output/stderr use pipes; communicate
closes input so the child can reach EOF, and a two-second timeout bounds failure.
Two invoice lines produce 12 and exit 0; an invalid record writes a specified
error and exits 2 without a success total. The minimal explicit child environment
contains only a public teaching DEMO_MODE value, never a copied credential set.
A separate actual child changes its own environment while the parent's supplied
configuration remains unchanged. These examples do not run external/user code or
implement an arbitrary-code security boundary. Pipe bytes need not align with
application records; Python's line reader supplies the text-record handling here.

The priority model uses H>M>L, one CPU and no overhead. L holds a lock while
needing three CPU units, H arrives at 1 and blocks, M arrives at 2 needing four.
Without inheritance: L0–2,M2–6,L6–7,H7–8. With inheritance: L0–3,H3–4,M4–8.
H's lock wait is six versus two units, but total CPU work remains eight. This is
a deterministic scheduling model, not native thread priorities, a hard deadline
guarantee or proof that inheritance removes deadlocks and every source of delay.

The resource examples parse no host configuration and change no cgroup.
200000/100000 microseconds gives a nominal CPU quota equivalent of two CPUs,
not two reserved cores or an equal share for each of four runnable threads.
For the explicit no-reclaim memory policy, 480 MiB already charged plus 64 would
need 544 MiB, exceeding 512, so the request is denied with accounting unchanged.
At 32 additional MiB it fits exactly. Real kernel reclaim, accounting, throttling
and OOM behavior depend on details omitted here. Namespaces, cgroups, credentials
and system-call filters have distinct roles; a container still shares its host
kernel and is not thereby a complete sandbox.

本例真实创建固定可信子进程并检查标准输入输出、退出码和环境副本；调度、优先级和
资源限制采用明确模型，不修改宿主配置，也不测量内核时序。阻塞与就绪等待、CPU配额
与保留核心、模型拒绝内存请求与真实OOM行为，都在上述条件内分别解释。
