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
