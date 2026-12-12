# privacy-and-interface-state

Structured log minimization, privacy math, interface states and coordinate transforms.

结构化日志最小化、隐私计算、界面状态与坐标变换。

Articles 193–196. All identities, diagnoses, timestamps and secrets are invented. An allowlist minimizes logs; opaque IDs remain linkable. Hash chaining detects altered bytes only relative to a separately trusted reference and does not authenticate a writer by itself. The privacy example evaluates Laplace densities and fixed illustrative noise; it implements no randomized differential-privacy release and confers no privacy guarantee. The order UI follows a real sequential in-memory SQLite deduplication ledger; it does not simulate networks or concurrent crashes. Coordinate formulas use an explicitly algebraic y-up model; native screen/CSS rotation conventions may differ. Pointer positions use CSS logical units; canvas backing pixels are a separate mapping.

第193–196篇。身份、诊断、时间和密钥均为虚构。日志字段白名单减少收集，匿名编号仍可关联。哈希链必须与独立可信的摘要对照，单独不能认证写入者。隐私示例只计算拉普拉斯密度和固定噪声，不实现随机差分隐私发布，也不提供隐私保证。订单界面使用实际顺序执行的内存SQLite去重记录，不模拟网络或并发崩溃。坐标采用明确的代数坐标系，y轴向上，不能直接混同原生屏幕或CSS旋转方向；指针逻辑坐标与画布像素另行映射。


```sh
python3 demo.py
python3 -m unittest discover -v
```

The complete actual output is recorded in [expected-output.txt](expected-output.txt). Python 3.9+ and the standard library are used. The Git example also needs Git on PATH. No AI account, network access or reader assignment is required.

完整实际输出保存在 [expected-output.txt](expected-output.txt)。需要 Python 3.9 及以上版本和标准库；Git 示例还需环境中可调用 Git。不需要 AI 账号、网络访问或完成练习。
