# A client times out after a server commits / 提交后客户端超时

Complete lesson 22 demonstration. Standard-library HTTP on loopback only;
ephemeral port, fictional order, process-memory receipt store.

```sh
python3 examples/retry-service/demo.py
python3 examples/retry-service/demo.py --failure timeout --timing
python3 -m unittest discover -s examples/retry-service -v
```

Default behavior deliberately drops the first response after creating order-1.
The timeout variant instead delays that response by a configured 0.15 seconds
while the first client socket has a 0.03-second timeout. Its observed timeout
does not reveal whether the order was committed. Retrying the same payload and
key reuses the recorded result; a changed payload with that key returns 409.

`--timing` measures actual monotonic elapsed time of the first call and retry in
milliseconds and prints both configured thresholds separately. They are different
quantities. Scheduling, I/O, connection setup and error handling affect the observed
duration, so the threshold is not an exact measured duration or an end-to-end
application deadline. The displayed run is one local observation, not a benchmark
or an SLO. A concurrent retry can arrive while the first response is still waiting.

默认模式在创建订单后丢弃响应；超时模式延迟响应，客户端先达到读等待超时。
客户端看到失败不等于服务端没提交。计时输出明确区分配置阈值与实际耗时，
同键重试复用已记录结果，不同请求内容则返回 409。

The memory lock coordinates this one process. Restarting it loses orders and
receipts. A real system needs durable, atomic deduplication and business effects,
key scope/lifetime rules, identity and authorization, payload/version policies,
bounded retries and load controls. The example does not guarantee durable
exactly-once processing, implement TLS, or model all network failures.

这是完整演示，不是生产订单服务或永久恰好一次保证。锁只协调当前进程，重启丢失
去重历史。真实系统还需原子持久化、去重键范围与过期、认证授权及有界退避等设计。
