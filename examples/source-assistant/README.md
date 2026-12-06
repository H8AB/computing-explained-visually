# A small source-backed assistant / 有出处的微型助手

Complete lesson 36 demonstration. Python 3.9+, standard library only. No network,
API key, model download or generative-model call. All policies and people are fictional.
第 36 课完整示例，无需网络、API 或模型下载。所有政策均为虚构教学资料。

```sh
python3 examples/source-assistant/assistant.py
python3 examples/source-assistant/assistant.py --language zh
python3 examples/source-assistant/assistant.py --evaluate
python3 examples/source-assistant/assistant.py --evaluate --language zh
python3 -m unittest discover -s examples/source-assistant -v
```

The main English trace quotes `Share only after consent. [KB-PHOTO-v2]`.
中文轨迹引用 `取得同意后才能分享。[KB-PHOTO-v2]`。
资料不足或当前身份无权查看时，返回 `没有找到可支持回答的资料。`；
这只说明当前流程没有合格的支持材料，不表示相关资料在别处不存在。

The small learning component averages binary term features of twelve labeled
training examples to form photo/billing centroids. A query is compared by cosine
similarity to those centroids; an insufficient match becomes unknown. English
words and Chinese overlapping bigrams are deliberately simple features. The
threshold is fixed in code. This is a trained topic router, not an LLM or a
model that understands company policy. Wrong routes can miss relevant material.

For every request, the retrieval function independently checks current revision,
deleted status and the supplied principal's allowed audiences before scoring
documents. A topic prediction never grants access. It then ranks term overlap,
requires at least two matching terms, and quotes the highest-ranked allowed
document verbatim with its ID. Lack of a supported match produces a refusal.
There is no answer synthesis, tool execution or hidden external request.

学习部分用 12 条带标签样例的词项特征均值形成“照片/报销”中心，再用余弦相似度
做主题路由。中文使用相邻双字特征，不包含翻译模型。路由可能出错，只影响相关性，
不能授予权限。每次检索独立检查当前版本、删除状态和调用方身份对应的可见范围，
然后才计算匹配分数。回答逐字摘录，资料不足则拒答。

`training.json` and `heldout.json` are separate. Four fixed synthetic questions
per language check a supported photo question, a billing question, a restricted
question and an unsupported topic. Passing them is a small regression result,
not a statistical estimate of general accuracy, generalization or security.
Additional maintainer checks cover permission changes, updates, deletion,
old-version exclusion and attempts to change routing to bypass access checks.

Both store and index are in process memory; the current source is inspected on
each request, so changes affect the next call. A production pipeline instead
needs authenticated callers, persistent storage, indexing/deletion propagation,
cache invalidation, audit policy, monitoring and representative evaluation.
This example has no cache, vector index, cryptographic identity or adversarial
security boundary. Its plain JSON inputs are trusted teaching fixtures, not
validated arbitrary uploads. The complete corpus is intentionally public in
this repository, including records labeled restricted for the simulated caller.

本例数据与检索均在内存中，更新立即影响下一次调用。真实系统需要处理索引和缓存
传播、认证、持久化、审计、监测与代表性评测。本例的“身份”由调用者直接传入，
不构成认证；公开仓库中的受限标签只是模拟边界，所有资料都为可公开的虚构内容。
