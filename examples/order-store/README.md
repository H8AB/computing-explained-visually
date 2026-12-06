# An order file becomes a checked report / 从订单文件到可核对报表

Lesson 21 complete example. Python standard library, an in-memory SQLite database
and fictional USD purchases. No external service or existing file is modified.

```sh
python3 examples/order-store/report.py
python3 examples/order-store/report.py --timing
python3 examples/order-store/report.py --csv examples/order-store/orders.csv
python3 -m unittest discover -s examples/order-store -v
```

Actual deterministic report: Ana USD 55.00, Bo USD 12.00, total USD 67.00.
The current catalogue price for P1 is 4999 cents; O101 instead keeps its historical
price of 2000 cents. Updating the catalogue therefore does not rewrite past sales.

`orders.csv` contains order ID, customer ID, date, product ID, quantity and
historical unit price in integer cents. O101/C1 deliberately have boundary
whitespace. Import trims that whitespace (and accepts a UTF-8 BOM), validates
column shape, required fields, a real YYYY-MM-DD date and integer bounds,
then writes orders and lines in one transaction. Teaching limits are quantity
1–1000 and unit price 0–999999999 cents. This is one USD-only representation,
not a multi-currency, tax, refund or production accounting design.

Customer/product records are seeded separately. Missing references, duplicate
order/product lines and contradictory customer/date facts for one order ID are
errors, rather than guesses about what a misspelling means. An error on a later
row rolls back all rows from that file. Import rejects a connection with an
active caller transaction, so it cannot accidentally commit or roll back unrelated
pending work. SQL parameters bind values; no CSV text becomes SQL syntax.

导入只清理明确定义的格式差异，不猜测业务含义。日期必须是真实的 YYYY-MM-DD，
数量与金额必须是范围内整数；客户和商品引用必须存在。同一订单的事实冲突或重复
明细会报错，整份文件回滚。已有调用方事务时拒绝导入，避免越界提交或回滚。
SQLite 的 TEXT 列自身不会验证日期，日期检查由导入程序承担。

The query joins customers, orders and order lines, groups by customer identity,
and multiplies quantities by historical prices. `--timing` prints the actual
SQLite version, one measured query duration in nanoseconds and its current
`EXPLAIN QUERY PLAN`. Import and setup are outside that timed boundary. The
plan's format and choices can change with SQLite, data and statistics; a full
scan can be appropriate for a small query. A single tiny measurement does not
show how an index performs on production data or another machine.

计时边界只包含一次查询与取回结果，不含导入和初始化。输出实测纳秒数、SQLite 版本
与当前查询计划，不能把一次小数据观测当作通用性能结论。
