# AI mechanisms and evaluation / AI机制与评估

Complete deterministic examples for articles 137–140. Python 3.9+ standard library;
no AI API, model training, image sampling, account, package or external network.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

A single scalar coordinate uses supplied coefficients 0.8 and 0.6 with clean 2
and noise −1, producing noisy 1. Supplying the oracle noise reconstructs 2; assuming
noise 0 reconstructs 1.25. The supplied oracle is not learned. This is neither a
complete diffusion sampler nor a claim about every image-generation architecture.

Two queries have complete binary relevance labels and unique document IDs.
P@2 averages .5; macro R@2 and MRR average .75. Pooled recall is instead 2/3 because
it weights relevant-document counts differently. Query 1 at 3 has precision 2/3 and
recall 1. The selected convention uses k positions in the precision denominator;
the fixtures have known nonempty relevance and rankings at least k long. Retrieved
sources still need authorization, versioning and answer-support checks.

Each independent tool fixture starts with budget 2. The actual read-only harness
checks tool name, exact argument shape, integer type and document scope before
reading supplied document 7/version 3. The returned observation contains an untrusted
instruction. A fixed first-sentence extractor returns the source quote; it does
not execute that instruction. No LLM reasons about the text. Separate cases deny
document 8, a write tool and an extra URL argument. If calls share a harness, denied
calls consume budget too. This is not a complete agent controller, general prompt
injection defense, tool timeout/rollback implementation or permission service.

The six-task scorecard uses supplied outcomes: five completed, four goal-correct,
three completed/correct/authorized. All six assigned tasks stay in the denominator,
including the timeout, so success is 3/6 rather than 3/5. No model ran for these
outcomes, and the stated task budget is a fixture condition, not a timed benchmark.

本例实际复算标量公式、检索指标与确定性只读工具门槛。噪声估计由示例提供，
并非训练结果；工具调用不是模型生成；六项任务的结果是给定数据，不是实测。
重点是区分来源、状态、预算和指标分母，不能把检索命中或工具成功当作完整任务成功。
