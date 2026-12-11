# Dependencies and search / 依赖与搜索

Complete offline examples for articles 165–168. Python 3.9+ standard library.
No package manager, download, model, account or external service is used.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

All dependency names and versions are fictional. A1 requires C1; B1 requires C2,
which conflicts in the declared one-version environment. B2 instead requires C1,
giving app1/A1/B2/C1. B3 reintroduces the conflict. Exact local ASCII artifact
bytes produce complete SHA-256 records. A lock identifies selected artifacts;
it neither proves safety nor freezes every compiler, platform or build input.
The closure traversal is not a general dependency resolver or SAT solver.

Assigned operation models f(n)=2n+40 and g(n)=n log2 n give 56/24 at n=8 and
104/160 at n=32. Counts are not elapsed time. For equally likely successful
positions in eight items, linear search's counts 1 through 8 average 4.5;
another distribution or an absent key changes the claim.

A* runs on the complete supplied directed graph S-A=2,S-B=1,A-G=2,B-G=5.
With consistent h=(3,2,4,0), it expands S/A/G and returns cost 4. Dijkstra expands
S/B/A/G and finds the same optimum. The inadmissible h(A)=100 leads a fresh
first-goal run through S/B/G at cost 6. The implementation permits improved
g-values and ignores stale queue entries; it has no generic permanent closed-set
assumption for inconsistent heuristics. An independent path enumeration checks
this graph. No actual navigation data or real speed measurement is implied.

Toy vectors show dot product, cosine and squared Euclidean distance ranking
differently under a declared alphabetical tie rule. Cosine rejects zero norms
in this convention; ordinary Euclidean distance need not. Normalized dot equals
cosine for nonzero vectors. These coordinates are not measured semantic features,
relevance labels or evidence that any embedding model understands a question.

本例以虚构本地依赖、指定操作计数、固定有向图和明确二维向量，完整复算各篇结果。
不安装任何依赖或调用模型；不把摘要、有限图最优性或相似性分数扩成软件安全、真实
路线速度或语义正确性的保证。维护检查采用独立路径枚举与明确的指标边界。
