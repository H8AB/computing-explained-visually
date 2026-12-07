# Network and data mechanisms / 网络与数据机制

Run `python3 systems.py` with Python 3.9+ and the standard library. Actual default
stdout is saved in `expected-output.txt`. `python3 -m unittest -v` runs seven
maintainer tests; these are release checks rather than reader assignments.
`python3 systems.py --inspect` additionally prints the actual SQLite version and
query plans. The default output keeps stable results and observed index selection
separate from version-dependent plan text. No timing or speedup is measured.

These are independent bounded examples, not one deployed service:

- DNS caching uses a synthetic authoritative callback, an initially empty cache
  keyed by name/type and a 60-second TTL. A change at second 20 remains unseen at
  second 30; expiry at 60 refreshes the answer, then 61 has 59 seconds remaining.
  Addresses are documentation examples. Delegation, packets, negative caching,
  DNSSEC and live resolution are not implemented.
- HTTP caching models one public resource with max-age=60, response Date equal to
  the synthetic clock and initial Age 0. A 304 response with no body at 60 reuses the retained v1
  body and renews freshness. Even after the origin changes at 90, the cache can
  serve v1 at 100; validation at 120 obtains v2. Private responses, Vary, transport,
  real age corrections and the complete HTTP caching specification are outside
  this deliberately narrow implementation.
- Three replicas use preset comparable version/value tuples. A successful write
  to A/B is visible to every two-member read quorum under the stated conditions.
  A later write to C alone can remain after insufficient acknowledgements: read
  B/C returns 20, then read A/B returns 10. This is a counterexample to treating
  quorum intersection alone as an atomic-register protocol. There is no consensus,
  read repair, write-back, durable storage, network or concurrent execution.
- The actual in-memory SQLite join example has three customers and four orders.
  `amount` is a synthetic whole-CNY teaching amount. Ada's SUM result of 20 is the sum of
  known amounts, not proof of her complete spending: another amount is NULL.
  COUNT(*), COUNT(order.id), COUNT(amount), SUM and WHERE/ON differ as printed.
  The unmatched order with null customer_id is absent from the customer-left join.
- A separate ten-row order database compares one query before/after creating
  `idx_order_lookup`. Its equality prefix, descending time/id and selected amount
  column make the index covering for this query. Results remain
  `(10,6000),(6,4000),(5,2500)`. `created_s` is relative teaching seconds;
  `total_minor` uses separately localized USD cents in English and CNY fen in
  Chinese. These are fictional prices, with no currency conversion. A particular
  observed plan does not guarantee every optimizer version or workload chooses it.
- Event-time aggregation uses ten-second half-open windows and a monotone
  watermark of maximum accepted event time minus three seconds. Event payload
  identity consists of event time and count; processing-time arrival metadata can
  differ on a retry. Duplicate b is ignored, but a changed payload under the same
  ID is rejected. Event d at time 6 is accepted behind watermark 9 because its window
  is still open under this specified policy. When the watermark reaches 12, [0,10) closes with count 13;
  late f goes to side output, and [10,20) remains open with current count 6. End of
  input does not finalize it. Watermarks are estimates/policy, not a physical
  guarantee of no future late arrival. This model has no durable dedup retention,
  restart recovery, output transaction or concurrent exactly-once delivery.

运行`python3 systems.py`可查看实际输出，`--inspect`另打印本机SQLite版本与查询计划。
七项维护测试核对这些独立教学例子，不是要求读者完成的练习，也不声称已部署完整服务。

DNS与HTTP使用合成时钟：TTL到期才更新DNS记录；HTTP的304不带正文，缓存复用旧正文并更新有效期。
三个副本展示已完成写入的读写交集，也展示部分写入后先读20再读10的反例；交集本身不足以证明线性一致性。
没有实现完整网络协议、共识或真实并发。

SQLite查询实际运行。连接例子的amount为虚构整数元，Ada的20只是已知金额之和，NULL不等于0。
索引例子另用最小货币单位：英文美分、中文分，属于分语种虚构价格，不是汇率换算。
查询前后结果相同，实际计划由`--inspect`查看，不能用十行数据推断生产速度。

事件例子的时间单位为相对秒、value为虚构计数。先按事件ID与不变载荷去重，再按明确窗口策略处理；
迟到不等于一律丢弃。窗口关闭后不重开，f进入旁路；第二窗口当前累计6，仍未结束。
去重记录只在本次进程内存中保留，没有实现跨重启持久性或并发“恰好一次”。
