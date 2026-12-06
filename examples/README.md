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
