# Complete examples / 完整示例

These are the examples shown in lessons 06, 11 and 12. They are not assignments.
They use Python 3.9+ with no third-party packages, account, network or AI API.

这些是第 06、11、12 课展示的完整示例，不是作业。只阅读课程无需运行代码。

```sh
python3 examples/program-blocks.py
# 2500 integer subunits
python3 examples/call-trace.py
# 7 14
python3 examples/bill-analyzer/analyze.py examples/bill-analyzer/purchases.csv /tmp/course-summary.csv
# books: USD 18.90
# groceries: USD 20.00
# software: USD 9.99
# transport: USD 6.00
# TOTAL: USD 54.89
```

The CSV data is synthetic and uses one fixed currency, USD. Categories are supplied
in the input. The program validates dates, column shape, nonempty categories and
nonnegative amounts with at most two decimal places. Each amount and the total
must not exceed USD 999999999.99. Invalid input aborts before output creation.
Input cannot be the output; an existing output file is never overwritten.

数据为虚构购买记录，只含美元；类别由输入提供，没有自动推断。金额只接受非负值、
至多两位小数；单笔与总额均不超过 999999999.99 美元。程序不会覆盖输入或已有输出，
数据错误时在创建输出之前停止。示例范围不含退款、税务、汇率和生产记账功能。


## Season02 complete examples / 第二期完整示例

- `order-store/report.py`: synthetic in-memory SQLite records, JOIN/GROUP BY,
  historical integer-cent prices and foreign-key/check constraints. Output:
  Ana USD55.00, Bo USD12.00, total USD67.00. `--timing` records one local
  observation and SQLite version; it is not a portable performance claim.
- `retry-service/demo.py`: loopback HTTP service commits an order then deliberately
  drops its response. A retry with the same key returns order-1, with one order
  created. Reusing that key for different data returns409. The record is volatile
  process memory; a restart loses deduplication history. This is not durable
  exactly-once processing or a production order service.

第二期示例是完整演示，不是练习。运行不需要AI服务或第三方Python包，不访问外部网络；
HTTP仅使用本机回环接口。数据库示例用虚构数据，金额为整数分，不包含税费、退款和完整记账。

The v0.3.1 depth revision adds an actual CSV import/cleaning/atomic rollback path
to [order-store](order-store/README.md), and an actual client-timeout mode with
separate configured thresholds and measured elapsed times to
[retry-service](retry-service/README.md). These deepen lessons 21 and 22 without
changing the original report totals or the default lost-response demonstration.

信息充实度修订为第 21 课补入完整 CSV 导入与校验回滚，为第 22 课补入真实超时和
耗时观测。具体条件、计时边界与局限见两例目录说明。

## Season 03 complete examples / 第三期完整示例

- [Triangle-to-pixel stepper](pixel-viewer/README.md), lesson 32: original,
  translated, sampled and raster states. Three explicit sampled cells, bilingual
  text alternative, native keyboard controls, pause and reduced-motion behavior.
  Runs locally in the browser with no external libraries.
- [Source-backed assistant](source-assistant/README.md), lesson 36: a tiny trained
  topic router plus authorization/version/deletion filtering, lexical retrieval
  and exact source quotations. Python standard library, no LLM or external API.
  Four fixed synthetic questions per language include supported answers and refusals.

两者均是完整示例，不是练习。交互图解需要浏览器 JavaScript；关闭时保留静态图和
完整文字状态。离线助手没有生成模型，检索可能漏掉相关资料，少量固定案例通过
不代表通用准确率或生产安全保证。具体实现和边界见各目录说明。

## Seasons 10–13 / 第十至十三期

The optional versioned-delivery example needs Git 2.28+. The database-policy-models example needs SQLite 3.37+ linked into Python for STRICT tables. No Python package installation or AI account is needed.

可选的版本交付示例需要 Git 2.28 及以上；数据库约束示例需要 Python 所链接的 SQLite 3.37 及以上。不需要安装第三方 Python 包或注册 AI 账户。

- Season 10: [software-mechanisms](software-mechanisms/README.md) — Actual Python object, CSV/file-publication and algorithm traces with independent expected results; operation counts are not timings. / 实际复算Python对象、CSV文件发布与算法轨迹，采用独立预期；操作计数不是耗时测量。
- Season 10: [versioned-delivery](versioned-delivery/README.md) — Actual isolated local Git merge, boundary regression and explicit synthetic release gates; requires Git 2.28+ and does not run an AI agent or deploy a service. / 真实独立本地Git合并、边界回归与明确的合成发布门槛；需要Git 2.28+，不运行AI智能体或上线服务。
- Season 11: [hardware-traces](hardware-traces/README.md) — Exact four-bit adder, fully specified pipeline and instruction models, plus decimal-unit resource bounds; no real hardware timing. / 四位加法、明确条件的流水线与指令模型，以及十进制单位的资源下界；不测量真实硬件耗时。
- Season 11: [system-coordination](system-coordination/README.md) — Actual local descriptor/thread behavior with deterministic queue and crash-persistence models; not a power-cut test. / 实际本地文件描述符和线程行为，配合确定性队列与崩溃持久化模型；没有进行断电测试。
- Season 11: [serving-transport](serving-transport/README.md) — Synthetic batch admission, stream ordering, retry deadlines and cancellation identities; no provider, GPU or network measurements. / 合成批处理接入、流内顺序、重试截止时间与取消标识；不测量厂商服务、GPU或真实网络。
- Season 12: [database-policy-models](database-policy-models/README.md) — Actual SQLite constraints, transactions and snapshot reads with fixed permission and calibration models; requires SQLite 3.37+. / 实际SQLite约束、事务与快照读取，配合明确的权限和校准模型；需要SQLite 3.37+。
- Season 12: [ai-evaluation-mechanisms](ai-evaluation-mechanisms/README.md) — Exact noise arithmetic, retrieval metrics, constrained fixed tool proposals and scorecard denominators; no AI model or benchmark run. / 精确复算噪声关系、检索指标、固定工具提案的权限检查与评估分母；不运行AI模型或基准评测。
- Season 12: [security-evidence](security-evidence/README.md) — Actual SHA-256 and SQLite recovery replay, with explicit TLS and tool-policy models; no encryption implementation, physical recovery or AI execution. / 实际SHA-256与SQLite恢复重放，配合明确的TLS条件和工具授权模型；不实现加密、不进行物理恢复或AI运行。
- Season 13: [graphics-interaction](graphics-interaction/README.md) — Exact projection and sample coordinates, version-bound photo undo and a synthetic voice-interruption controller; no renderer, audio capture or AI service. / 精确复算投影与采样点、绑定版本的照片撤销和语音打断控制模型；不运行渲染器、音频采集或AI服务。
- Season 13: [evidence-decisions](evidence-decisions/README.md) — Scoped metadata migration and exact cost, paired-count and energy calculations, with symbolic required security profiles; supplied teaching inputs only. / 保留权限范围的数据迁移，精确复算成本、成对计数和能源单位，并检查必须满足的符号化安全配置；全部使用明确的教学输入。

## Seasons 14–15 / 第十四至十五期

Six standard-library teaching examples with fixed inputs and complete output. The time-zone example requires installed IANA time-zone data, as documented in its README. Numerical models are separated from actual Python subprocess and SQLite transaction demonstrations; no AI API or hardware benchmark is run.

六组标准库示例提供固定输入和完整输出。时区示例需要环境中已安装IANA时区数据，详见其说明；数值模型与实际Python子进程、SQLite事务演示分开标明，不运行AI接口或硬件基准测试。

- Season 14: [specifications-and-languages](specifications-and-languages/README.md) — Actual text counting, integer-contract and DFA traces; a finite symbolic diagonal argument is not a universal analyzer. / 实际文本计数、整数契约与自动机轨迹；有限对角论证不冒充通用程序分析器。
- Season 14: [states-programs-time](states-programs-time/README.md) — Ideal amplitude math, fixed trusted Python execution, short-circuit order checks and system IANA time zones. / 理想振幅计算、固定可信Python运行、短路求值检查与系统IANA时区规则。
- Season 14: [dependencies-and-search](dependencies-and-search/README.md) — Fictional local dependency artifacts, assigned operation counts, exact graph searches and toy vector metrics. / 虚构本地依赖、指定操作计数、固定图搜索与二维向量指标。
- Season 15: [hardware-resources-and-yield](hardware-resources-and-yield/README.md) — Ideal request queues, digital logic and equal-capacity cache traces with fictional yield/cost ratios. / 理想请求队列、数字逻辑与同容量缓存轨迹，良率和成本全部虚构。
- Season 15: [processes-and-resource-boundaries](processes-and-resource-boundaries/README.md) — Fixed scheduling/resource models plus actual fixed trusted subprocess I/O and separate environment snapshots. / 固定调度与资源模型，配合真实固定可信子进程输入输出及环境副本。
- Season 15: [checkpoints-and-network-state](checkpoints-and-network-state/README.md) — Exact momentum state, packet arithmetic, real sequential SQLite dedup transactions and region-policy snapshots. / 精确动量状态、报文字节计算、实际顺序SQLite幂等事务与区域策略快照。

## Seasons 16–17 / 第十六至十七期

Six standard-library teaching examples with fixed inputs and complete output. Each example distinguishes actual SQLite/Git execution from fixed numerical or policy models; no live AI API or production benchmark is run.

六组标准库示例提供固定输入和完整输出。示例分别标明实际SQLite、Git执行与固定数值或策略模型，不运行在线AI接口或生产基准测试。

- Season 16: [data-requirements-version-history](data-requirements-version-history/README.md) — Actual SQLite records, SQL aggregation and temporary Git history, with a fixed acceptance rule. / 实际SQLite记录、SQL汇总与临时Git历史，配合固定需求验收规则。
- Season 16: [software-contracts-and-telemetry](software-contracts-and-telemetry/README.md) — Actual SQLite schema migration and fixed interface, telemetry and token-distribution models. / 实际SQLite结构迁移，配合固定接口、追踪和词元分布模型。
- Season 16: [model-decisions-and-web-access](model-decisions-and-web-access/README.md) — Fixed classification, distillation, authorization and web-request protection examples. / 固定分类、蒸馏、授权与网页请求防护示例。
- Season 17: [privacy-and-interface-state](privacy-and-interface-state/README.md) — Structured log minimization, privacy math, interface states and coordinate transforms. / 结构化日志最小化、隐私计算、界面状态与坐标变换。
- Season 17: [interaction-provenance-value](interaction-provenance-value/README.md) — Fixed event schedules, usability summaries, provenance evidence and service value flows. / 固定事件时序、可用性统计、来源证据与服务价值流。
- Season 17: [pricing-access-evidence-lifecycle](pricing-access-evidence-lifecycle/README.md) — Fictional unit costs, accessible service paths, causal comparisons and API lifecycle decisions. / 虚构单位成本、可访问服务路径、因果对照与接口生命周期决策。
