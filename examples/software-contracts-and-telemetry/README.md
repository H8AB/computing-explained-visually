# software-contracts-and-telemetry

Actual SQLite schema migration and fixed interface, telemetry and token-distribution models.

实际SQLite结构迁移，配合固定接口、追踪和词元分布模型。

Articles 185–188. Payment-provider fixtures are dictionaries, not remote calls; passing an outdated stub does not establish integration compatibility. The migration uses actual in-memory SQLite and requires SQLite 3.35+ for DROP COLUMN. The final reader must stop referencing the retired column, including inside COALESCE; the transitional dual writer must also stop naming the retired column; the rolled-back post-contract probe row Dee checks the final writer separately from the three-row main trace. Reader/writer retirement is a deployment precondition, not something this single-process demo coordinates. Durations are invented; p95 uses the nearest-rank definition, and sequential child times partition one root span. The three-symbol token model uses prescribed distributions and uniform draws, without a tokenizer, learned parameters or a real model.

第185–188篇。支付服务仅用本地字典样例，不调用接口。结构迁移实际运行SQLite，DROP COLUMN需要SQLite 3.35及以上版本；删除前还必须移除COALESCE中对旧列的引用，并停止旧读写代码。过渡期双写代码也必须停止引用旧列；收缩后用回滚探针插入Dee检查最终写入方式，主轨迹的三行数据保持不变。单进程示例不协调生产发布。延迟是虚构值，p95采用最近秩定义，顺序子步骤合计为根跨度。三符号生成模型只演示指定概率和抽样，不包含分词器、训练参数或真实模型。


```sh
python3 demo.py
python3 -m unittest discover -v
```

The complete actual output is recorded in [expected-output.txt](expected-output.txt). Python 3.9+ and the standard library are used. The Git example also needs Git on PATH. No AI account, network access or reader assignment is required.

完整实际输出保存在 [expected-output.txt](expected-output.txt)。需要 Python 3.9 及以上版本和标准库；Git 示例还需环境中可调用 Git。不需要 AI 账号、网络访问或完成练习。
