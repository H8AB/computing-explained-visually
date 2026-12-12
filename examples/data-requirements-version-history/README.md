# data-requirements-version-history

Actual SQLite records, SQL aggregation and temporary Git history, with a fixed acceptance rule.

实际SQLite记录、SQL汇总与临时Git历史，配合固定需求验收规则。

Articles 181–184. SQLite is executed in memory. A revision check rejects stale edits; retained source identifiers document assertions rather than proving real-world truth. SQL uses three customers, including a customer with no order and an order with an unknown amount. Money uses fictional CNY cents. The checkout fixture accepts only positive integer subtotals; zero-priced carts and vouchers are outside this frozen specification. The Git predicate runs an actual temporary test_price.sh through git bisect run (POSIX sh required). Git runs in a new temporary repository with local identity, disabled signing and disabled hooks; it never changes the course checkout. Bisect assumes a deterministic monotone good/bad history. Revert adds a sixth commit while retaining the original faulty commit.

第181–184篇。SQLite在内存中实际执行，版本检查拒绝过期修改；记录的来源编号不证明现实事实。SQL同时保留无订单客户和金额未知的订单。金额统一为虚构人民币分。结算模型仅接收正整数小计，不包含免费购物车和优惠券。Git在新建临时仓库中实际执行，并通过git bisect run运行临时test_price.sh判据（需要POSIX sh），不修改课程仓库；二分定位假设好坏版本的判定确定且具有单一分界。撤销操作新增第六次提交，保留原错误提交。


```sh
python3 demo.py
python3 -m unittest discover -v
```

The complete actual output is recorded in [expected-output.txt](expected-output.txt). Python 3.9+ and the standard library are used. The Git example also needs Git on PATH. No AI account, network access or reader assignment is required.

完整实际输出保存在 [expected-output.txt](expected-output.txt)。需要 Python 3.9 及以上版本和标准库；Git 示例还需环境中可调用 Git。不需要 AI 账号、网络访问或完成练习。
