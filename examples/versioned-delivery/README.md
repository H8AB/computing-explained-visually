# Versioned delivery / 按版本验证软件交付

This complete example runs a real, isolated, temporary Git repository, followed
by synthetic release and agent-review fixtures. Python 3.9+ and Git 2.28+ are
required. It uses no remote, account, AI API, external network or user repository.
System/global Git configuration and commit hooks are excluded for the demo.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The actual three-way merge begins at threshold 5000, forks main at 6000 and
feature at 4000, observes the configuration conflict and the automatically merged
but incorrect 4000 guide, then resolves both to 6000. It checks that the merge
commit has the exact two expected parents. All amounts are fictional CNY cents.
The threshold variant uses 6000 rather than the 5000 in article112; empty orders
still total zero and booleans/negative/noninteger inputs are rejected.

Independent expected totals for 5999, 6000 and 6001 are 6499, 6000 and 6001. The
strict-greater mutant produces 6500 at the boundary. This is an actual local
arithmetic run, not execution of a coding agent. The synthetic artifact bytes
are hashed, and selected configuration/schema compatibility is checked. A supplied
8-failures-in-100 observation exceeds the illustrative 2-in-100 canary gate.
No real requests, container build, Kubernetes rollout, data rollback, provenance
verification or production reliability estimate is performed.

维护示例在独立临时目录内运行真实Git分叉、三方合并、冲突与业务规则修正，核对
合并提交的父提交。它不操作用户仓库、不连接远程，也不运行模型。

运费边界使用独立预期与错误条件的对照。构建产物、配置、数据结构和灰度门槛是
明确标注的合成模型；示例没有真正构建或发布服务，更没有测得生产故障率。
