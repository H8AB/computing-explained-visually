# Source-backed answers and confirmed tools / 有出处的回答与受控工具

A deterministic token-overlap retriever quotes permitted source text. Public and staff documents are filtered before scoring. Source version, audience and deletion state are checked again before return; the answer-cache key includes role, document and version. After these live checks, a repeated key reuses the formatted quote and increments cache_hits. Retrieval and database checks still run on every request; no caching speedup was measured. Updating the return policy changes 7 days / policy-v1 to 14 days / policy-v2. Unsupported queries and public access to staff material receive no supported answer. Source deletion blocks its answer.

The ticket tool requires preset reviewer identity and specific confirmation. An atomic local version check changes ticket t1 from open/version 4 to closed/version 5 and persists operation r1 in the same SQLite transaction. Replaying r1 retains version 5; a new request using stale version 4 is rejected. A changed payload cannot reuse the same operation ID.

There is no LLM, embedding, approximate-nearest-neighbor index, remote tool or semantic entailment evaluation. These deterministic cases check implementation behavior, not general AI answer quality or prompt-injection resistance. Quoting a source does not establish that the source is true or answers the question. Identity and confirmation are trusted test inputs; production authentication, consent binding, external tool idempotency and independent task evaluation remain necessary. The final live recheck narrows stale-read risk but does not make later user viewing atomic with source changes.

确定性的词项重合检索器只逐字引用获准来源。公开与内部文档在评分前按权限过滤，返回前再检查来源版本、访问范围和删除状态；回答缓存键包含角色、文档和版本。完成实时检查后，相同缓存键可复用已排版摘录，并增加 cache_hits。每次仍进行检索与查库，没有测量缓存加速。退货规则更新后，引用从 7 天/policy-v1 变为 14 天/policy-v2。无依据查询，以及公开角色访问内部资料，均无支持答案；来源删除后不再回答。

工单工具要求预设 reviewer 身份和针对本次操作的确认。本地版本条件更新把 t1 从 open/版本4 改为 closed/版本5，并在同一 SQLite 事务中保存 r1。重试 r1 仍返回版本5；使用旧版本4的新请求会被拒绝，同一操作编号也不能绑定另一个载荷。

这里没有大模型、向量嵌入、近似最近邻索引、远程工具或语义蕴含评估。固定案例只核对实现行为，不代表通用 AI 回答质量或提示注入防御能力。逐字引用不能证明来源真实，也不能证明它回答了问题。身份与确认是可信预设输入；生产认证、精确操作同意绑定、外部工具幂等与独立任务评估仍不可少。最后一次来源检查能缩小过期读取窗口，但不能把后续用户阅读与来源变化做成一个原子事务。

```sh
python3 assistant.py
python3 -m unittest discover -v
```

Python 3.9+; standard library only. Temporary SQLite files are removed after the demo. No learner exercises. Maintainer tests check failures and boundaries. / Python 3.9 及以上，仅用标准库；演示临时文件结束后删除。无读者练习；测试供维护者检查失败与边界。

Confirmation input must be the boolean `True`; truthy strings and numbers are rejected. This validation is not authentication. / 确认输入仅接受布尔值 `True`，拒绝字符串或数字真值；这项校验不是身份认证。
