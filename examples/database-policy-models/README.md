# Database and data-policy models / 数据库与数据规则

Complete examples for articles 133–136. Python 3.9+ standard library and SQLite
3.37+ for STRICT tables are required. No AI model, account, package or external
network is used. SQLite runtime version belongs in a dated run record, not a
claim that the example installs or uses the latest release.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

Actual SQLite checks demonstrate NOT NULL, CHECK, foreign keys, uniqueness and
STRICT integer storage on one valid fictional CNY order of 1200 cents. Five
independent failing INSERT trials keep the valid count at one. CHECK alone
accepts NULL; nullable UNIQUE permits two NULL rows. STRICT also permits lossless
12.0→integer 12 conversion; it does not ban every conversion.

An explicit transaction combines conditional stock decrement and order insertion.
Injected failure rolls back to stock 2/orders 0; success commits stock 1/orders 1.
An actual two-autocommit counterexample leaves stock 1/orders 0 after the order INSERT fails. A separate maintainer case demonstrates SQLite's default statement-level ABORT:
a failing INSERT does not itself undo the prior UPDATE, so the handler must use
the selected rollback policy. Two real connections on one temporary local WAL
database establish a read snapshot 2, commit a writer, retain 2 in that same reader
transaction and see 1 only after a new transaction. The example uses no shared
cache or read-uncommitted mode. It does not run a concurrency stress test,
reproduce a WAL bug, promise crash durability or commit an external payment.

The authorization example uses supplied scores and metadata, not embeddings.
Tenant/role/live/version filtering returns A2; selecting global B5 first and only
then filtering produces no result. An authoritative deletion and policy-epoch
change invalidate old content/cache despite a lagging index. These are snapshot
model checks, not a live-system solution to all check/use races, physical erasure
of every backup or a full identity/permission implementation.

The classifier calculation holds TPR 90% and FPR 5% fixed as a hypothetical control.
At 1% prevalence among 10000 items, TP 90/FN 10/FP 495/TN 9405 give precision 2/13≈15.38%;
at 10% prevalence, precision is 2/3≈66.67%. A separate ten-item p=.8 bin has eight
positives and Brier .16. This does not establish full or subgroup calibration.
Reviewing 585 alerts for a supplied ten seconds each costs 97.5 minutes; no human
review-time study or model benchmark is performed.

本例实际运行SQLite完整性约束、显式事务回退与两连接WAL快照；金额为虚构人民币分。
权限、索引与缓存只采用固定元数据，不能据此承诺所有副本立即删除或消除全部并发
检查风险。分类计数、基率、校准分组和复核时间均为教学假设，没有测评真实模型。
