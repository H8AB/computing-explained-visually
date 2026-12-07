# AI numerical mechanisms / AI数值机制

Run `python3 numerics.py` with Python 3.9+ and the standard library. Actual stdout
is saved in `expected-output.txt`; `python3 -m unittest -v` runs six maintainer
checks. The examples have independent synthetic inputs and explicit units. There
is no model API, tokenizer, neural-network training, GPU tensor kernel or actual
AI-service evaluation. Reading the examples requires no setup or assignment.

The scalar model predicts `w*x+b` for x=[1,2], y=[2,4]. Mean squared error has no
one-half factor. At w=b=0, MSE 10 gives gradients dw=-10, db=-6. One simultaneous
full-batch update with learning rate 0.1 produces w=1, b=0.6 and training MSE 1.06.
These printed values are rounded for teaching; binary floating-point arithmetic
is not exact decimal arithmetic. Lower loss on two training points proves no
generalization or fairness. The lesson's data-split diagram is conceptual, not a
dataset benchmark executed here. Preprocessing and settings selection must not
consume a held-out final test set.

Attention receives specified Q/K/V vectors for three symbolic positions A/B/C.
One head scales dot products by sqrt(2), applies the causal prefix and computes
softmax weights and weighted values. Row 2 has weights approximately
0.66976155/0.33023845 and output [1.33952310,1.32095380]. These outputs are not token
probabilities. Embeddings, learned projections, positions, multiple heads/layers,
residuals, normalization, MLP and vocabulary sampling are omitted. The tests also
compare full causal-prefix results with sequentially retained K/V vectors.
The separate storage calculation assumes one layer, one KV head, dimension 2,
batch 1 and packed float32 elements: two positions require 32 raw bytes and three
require 48. Arithmetic uses Python float, while that storage estimate specifies
four-byte elements; neither is an actual tensor allocation. Weights, metadata,
activations and allocator overhead are additional.

Unsigned four-bit affine quantization explicitly uses scale 0.5, zero point 8,
nearest/ties-even rounding and clipping to [0,15]. Inputs [-5,-1.2,0,1.3,5]
reconstruct as [-4,-1,0,1.5,3.5], with signed errors [1,0.2,0,0.2,-1.5]. Maximum
absolute error is 1.5 and mean absolute error 0.58. For in-range values, nearest rounding has error at most half the scale; clipping of out-of-range inputs can exceed that bound. Decimal arithmetic makes these
specified fixture calculations exact; it does not emulate a hardware kernel.
One million weights need 500,000 globally packed four-bit bytes plus 15,625 groups
of three metadata bytes, totaling 546,875 bytes. No alignment or runtime overhead
is included, so this is not a complete inference-memory or speed estimate.

Cost accounting uses fictional CNY prices per call/minute and 100 proposed tasks.
The batch pays for 120 model calls (including 20 retries), 100 tool calls, 30 reviews
of two minutes at CNY 1/minute and CNY 11 allocated overhead:24+5+60+11 = CNY 100.
Only 80 tasks meet the stipulated verification criteria, so cost per verified
task is CNY 1.25, not total cost divided by calls. The synthetic manual baseline
costs CNY 180 for 90 verified tasks, or CNY 2 each, under the same acceptance criteria.
If 85 verified tasks are required, the AI batch fails that requirement despite
its lower cost per result. Review-time and success-count sensitivities are printed;
zero verified results have no defined per-success ratio. These are assumptions,
not provider prices, workforce measurements, full ownership costs or measured ROI.

运行`python3 numerics.py`可查看实际输出，维护测试用`python3 -m unittest -v`运行。
不同小例子使用各自的合成输入，未调用模型接口、分词器或GPU内核，也未评测实际AI服务。

两点线性模型实际复算MSE与梯度，同时更新后训练损失从10变为1.06；这不能证明泛化、收敛或公平。
数据划分在课文中解释，没有冒充已执行的数据集基准。注意力例子使用给定Q/K/V和因果前缀，
输出是向量而不是词概率；KV缓存估算另假设float32，每个元素4字节，32到48字节不含其他内存。

量化明确指定4位无符号格式、步长0.5、零点8和裁剪，复算每项误差。超出范围的裁剪误差不受半步长界限约束。
权重载荷加分组元数据共546875字节，不等于整套推理内存。成本例子使用虚构人民币单价，
计入重试、失败和人审：总100元除以80个核验成功任务为1.25元/成功任务。
基线为180元/90个成功任务；若至少要85个成功任务，AI方案不达标。未测量真实模型质量或产业投入回报。
