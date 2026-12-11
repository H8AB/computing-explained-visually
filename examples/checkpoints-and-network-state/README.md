# Checkpoints and network state / 检查点与网络状态

Complete offline worked examples for articles 177–180. Python 3.9+ standard
library with built-in SQLite. No account, external request, payment, model or GPU.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

Exact rational arithmetic follows the declared momentum rule v=.9v+g,w=w-.1v,
with w=1,v=0,gradients 2 then -1. Full state gives w=.8 then .72. Restoring only
.8 while losing v=2 gives .9 instead. The stored next-step index is explicit.
There is no random data loader, scheduler, framework model or actual training;
the article explains why those additional states may also matter to real recovery.

Packet calculations start from 2,000 bytes already supplied to a TCP stream.
The toy excludes additional TLS/framing overhead and uses 20-byte IPv4 plus
20-byte TCP headers with no options. MTU 1,500 gives stream segments 1,460/540,
IP lengths 1,500/580, sequence positions 1,000/2,460 and next 3,000. Link-layer
overhead is excluded. This is TCP segmentation, not IP fragmentation; different
path MTUs, options or protocols change the accounting. A separate two-router
IPv4 model reduces TTL64→63→62 while retaining the end IP destination and changing
the next hop. TTL counts hops, not seconds. IPv6 terminology and headers differ.
No packet is sent or captured, and sequence-number wrap is outside this fixture.

The idempotency example actually uses SQLite transactions, constraints and an
in-memory order/dedup ledger. Actor identity is a supplied trusted application
context; the code is not an authentication system. Alice's K/1200 creates order1;
a retry returns it, changed data is rejected, and Bob's distinct actor scope can
create order2. Known server-issued keys expire at minute30, and expired/unknown
keys are rejected by this explicit protocol. Transaction failure after inserting
an order rolls back both effects. The real database operations are sequential and
in memory: no durable crash, payment or concurrent exactly-once guarantee follows.
A separate intentionally unsafe policy prunes history and reissues the same key,
then creates a second order. Providers can define other retention contracts;
no universal key lifetime is asserted.

Region selection applies trusted allowed-region, health and data-version gates
before minimizing supplied latency. R1 at 40 ms beats permitted R2 at 70 ms; forbidden R3
at 20 ms is ineligible. If R1 fails, current R2 can serve; if R2 is stale at version 7 when version 8 is
required, the model fails closed. This is an ordered policy snapshot, not a
concurrent revocation protocol or measured cloud router. Endpoint choice alone
does not settle storage, inference, logs, backups or support-access location,
and the example does not certify compliance with a residency law or SLA.

本例精确复算动量检查点、给定TCP字节与IPv4逐跳预算，真实运行内存SQLite幂等记录与
事务回退，并检查区域策略。数值与时间全为明确教学条件；没有训练模型、实际付款、
发包或云性能测量。协议保留期限、数据位置与法律适用范围都不能由此普遍推定。
