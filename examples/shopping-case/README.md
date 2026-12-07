# Orders, payment uncertainty and reconciliation / 订单、支付结果未知与核对

The shop and simulated payment provider use separate SQLite databases and separate commits. A conditional inventory update reserves the last item for o1; o2 is rejected. Payment operation p1 commits at the simulated provider and its response is lost. A provider query resolves the uncertainty; same-key replay creates one payment. A confirmed refund of 300 minor units is replayed once, with paid 2000, refunded 300 and net 1700. The trusted operator budget is 500; a 600 request is rejected.

Amounts are integer minor units. Chinese examples use 100 fen = 1 yuan; English examples separately use 100 US cents = USD 1. These localized fictional prices are not currency conversions or market quotes. The monthly service-cost calculation uses major currency units: 400 + 10000×0.05 + 20×5×1 = 1000, or 0.10 per completed order. It is not revenue, profit or an observed provider price.

No real payment API or money is involved. Confirmation and identity are trusted test inputs, not authentication. Refund authorization is a sequential single-operator model; its check and external provider commit are not a concurrent budget protocol. Real systems need reserved authorization budgets, idempotent provider support, authenticated callbacks, settlement reconciliation and compensation policy. This example does not automatically release inventory after an ambiguous timeout, implement stock expiry, shipment, tax or dispute handling, or claim distributed atomicity.

订单库与模拟支付方账本位于不同 SQLite 文件中，各自提交事务。条件库存更新把最后一件商品预留给 o1，o2 因缺货被拒绝。支付 p1 在模拟支付方已提交，但响应故意丢失；查询支付方记录才能核对结果。用同一操作编号重试只记一笔付款。确认退款 300 分后重试 r1，结果仍为付款 2000 分、退款 300 分、净额 1700 分。操作员预设授权额度为 500 分，600 分申请被拒绝。

金额使用整数最小单位。中文例子为 100 分=1 元，英文另以 100 美分=1 美元本地化；价格均属虚构教学假设，不是汇率换算或真实报价。月服务成本使用主货币单位：400+10000×0.05+20×5×1=1000，每完成订单 0.10；不代表收入、利润或厂商实价。

示例不调用真实支付接口，也不移动资金。身份与确认是可信预设输入，未实现认证。退款额度只演示单操作员顺序处理，额度检查与外部支付提交并非并发额度协议。生产系统还需额度预留、支付方幂等支持、回调认证、结算核对与补偿策略。本例不会在支付结果未知时直接释放库存，未实现预留过期、发货、税费或争议处理，也不保证跨库原子性。

```sh
python3 shop.py
python3 -m unittest discover -v
```

Python 3.9+; standard library only. Temporary SQLite files are removed after the demo. No learner exercises. Maintainer tests check failures and boundaries. / Python 3.9 及以上，仅用标准库；演示临时文件结束后删除。无读者练习；测试供维护者检查失败与边界。

Confirmation input must be the boolean `True`; truthy strings and numbers are rejected. This validation is not authentication. / 确认输入仅接受布尔值 `True`，拒绝字符串或数字真值；这项校验不是身份认证。
