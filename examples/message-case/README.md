# Messages, receipts and retries / 消息、确认与重试

A local server SQLite file commits the message and outbox together. A second SQLite file represents a recipient inbox. The recipient commits once, a delivery acknowledgement is deliberately lost, and a retry reaches the same persisted recipient operation. Sending, delivery confirmation and a recipient read event remain distinct. Run output is recorded in expected-output.txt; all prices and counts are synthetic.

The server and recipient are single-process teaching models. There is no public network, authentication, transport encryption, end-to-end encryption, distributed consensus or production SLO measurement. Trusted identities and acknowledgement events are preset. The model assumes the recipient database remains available across retries. Real delivery needs retention policies, operation-ID scope, receiver authentication, failure detection, queue capacity, ordering decisions and recovery tests. A read receipt is an application event, not proof of human comprehension. The 99.92% SLO line is arithmetic on a hypothetical request count, separate from the delivery run.

本地服务端把消息与待发记录写入同一个 SQLite 事务。另一份 SQLite 文件代表接收端收件箱。示例故意丢掉接收确认，再次投递时仍只保留一份消息；发送端已存储、收到送达确认和接收者触发已读，是不同状态。expected-output.txt 保存实际运行输出，SLO 数值使用独立虚构计数。

这是单进程教学模型，没有公网通信、登录认证、传输加密、端到端加密、分布式共识或生产 SLO 实测。身份与确认事件是预设可信输入；模型假定接收端去重数据库能跨重试保留。真实系统还需定义去重保留期、操作编号范围、接收端认证、故障检测、队列容量、消息顺序与恢复测试。已读事件不能证明人确实理解了消息。

```sh
python3 message.py
python3 -m unittest discover -v
```

Python 3.9+; standard library only. Temporary SQLite files are removed after the demo. No learner exercises. Maintainer tests check failures and boundaries. / Python 3.9 及以上，仅用标准库；演示临时文件结束后删除。无读者练习；测试供维护者检查失败与边界。
