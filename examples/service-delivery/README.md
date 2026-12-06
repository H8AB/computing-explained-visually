# A controlled local service release / 一次受控的本地服务交付

This lesson-45 asset uses only Python's standard library (minimum 3.9; checked on
Python 3.9.6 on 2026-12-06). All order facts are fictional. It opens a real HTTP
listener on `127.0.0.1` at an OS-selected ephemeral port, then closes it before
exiting. It does not authenticate customers or serve real order information.

第 45 课的完整教学样例，仅使用 Python 标准库（最低 3.9；2026-12-06 在
Python 3.9.6 核对）。订单均为虚构数据。程序实际在 `127.0.0.1` 的系统分配端口
监听 HTTP，结束时关闭；没有真实顾客认证，也不读取真实订单。

From this directory / 在本目录运行：

```sh
python3 -m unittest -v
python3 service.py
```

Six tests exercise real loopback requests, coherent release/label selection,
rollback, 404 behavior, request-log omission, unknown-release rejection,
new-directory packaging, modified-file detection, manifest path restrictions and
execution of the copied package in a fresh location against the exact expected output.
The demonstration's actual stable output is retained in `expected-output.txt`.
Ephemeral ports are deliberately absent from the output.

六项测试涵盖实际 HTTP 请求、版本与标签一致性、回退、404、日志字段省略、未知版本拒绝、
新目录打包、文件改变检测、清单路径限制，以及新位置实际运行复制产物并逐字核对输出。
`expected-output.txt` 保存实际运行的稳定输出，
不印入每次变化的端口号。

The trace selects **v1 → v2 → v1** in one local server. `/health` returns `ok` and
the selected release. `/orders/O15` always returns the same `shipped` fact and
fixed `updated_at`; v1 displays `Shipped`, v2 displays `With carrier`. A health
response alone does not establish that order behavior is correct. The integration
test checks both. Rollback changes which presentation version runs; it does not
undo a parcel shipment, payment, message or database migration.

过程在同一本地服务中选择 **v1 → v2 → v1**。`/health` 返回 `ok` 与版本，
`/orders/O15` 的 `shipped` 事实及更新时间始终不变；v1 显示 `Shipped`，v2 显示
`With carrier`。健康检查不能单独证明业务行为正确，集成测试同时核对两者。回退改变
运行的呈现版本，不会撤回寄出的包裹、支付、消息或数据库迁移。

The application logs only method, route template, status and release. It omits
the raw URL, query, headers and client address; unmatched routes become
`<unmatched>`. The demonstration sends a mock email in a query and a mock bearer
token in a header, and tests that neither reaches these logs. This small schema
is not a universal personal-data detector. A real service needs request identifiers,
time/latency measurement, controlled log access/retention and a defined privacy policy.

应用日志仅保留方法、路由模板、状态和版本；省略原始 URL、查询串、请求头和客户端地址，
未知路由记为 `<unmatched>`。示例发送虚构邮箱和令牌，并验证日志中不存在它们。
这不是通用敏感信息检测器；生产服务还需请求标识、时间与延迟、日志权限、留存和明确用途。

Optional package / 可选打包（目标目录必须尚不存在）：

```sh
python3 service.py --package bundle-v1
```

This creates `service.py`, `releases.json` and `manifest.json` in a **new** directory.
The manifest contains SHA-256 file digests and a stated minimum Python version.
Verification detects changed bundle bytes relative to that manifest; someone who
replaces both files and manifest can defeat that check. It is not a signature or
publisher-authentication mechanism. The bundle does not capture the Python runtime,
host configuration or operating system and is not a container image. File failures
can leave a partial new bundle; no existing target is overwritten.

在**新**目录写入代码、版本资料及 SHA-256 清单。摘要只能相对该清单检测改变；同时替换
文件与清单的攻击者仍可使其匹配，不能据此认证发布者。包未封装 Python 运行时、主机配置或
操作系统，也不是容器镜像。写入失败可能留下未完成的新目录，已有目标不会被覆盖。

CI can execute these same checks for a chosen revision, then package and identify
the resulting artifact. Deploying that artifact means selecting it in a target
environment, checking live health **and behavior**, observing logs and retaining a
compatible rollback option. This example performs that release selection locally.
No Docker/container run, public Python hosting, TLS, load test or external deployment
is claimed. Python's `http.server` is a teaching component, not a production server.
The GitHub Pages course hosts static lessons, not this Python process.

CI 可在指定修订上重复这些检查，再打包并标识产物；交付还包括目标环境中的选择、运行检查、
日志观察和兼容回退。本例实际完成本地版本选择，不声称执行过 Docker、公开 Python 托管、
TLS、压力测试或外部部署。`http.server` 用于教学；GitHub Pages 托管静态课程，不托管此进程。
