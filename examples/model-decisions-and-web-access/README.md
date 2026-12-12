# model-decisions-and-web-access

Fixed classification, distillation, authorization and web-request protection examples.

固定分类、蒸馏、授权与网页请求防护示例。

Articles 189–192. Eight invented classifications illustrate threshold changes, Brier score and a three-item calibration bin. They do not establish general calibration or deployment fitness. Distillation computes one prescribed soft-target loss and its logit gradient; it does not train a student. Quantized weight storage is a separate calculation with metadata omitted. Authorization uses already-authenticated symbolic identities. The web-request function enforces one declared POST/session/origin/token policy using fake identifiers, not real browser cookies, TLS or a complete production CSRF defense.

第189–192篇。八条虚构分类样本用于计算阈值影响、Brier分数和三样本校准分组，不证明模型普遍校准良好。蒸馏只计算指定软目标损失和梯度，没有训练学生模型；权重量化的存储计算另列且不含元数据。授权模型使用已认证的符号身份。网页请求模型只执行明确声明的POST、会话、来源和令牌规则，未操作浏览器Cookie、TLS或部署完整防护。


```sh
python3 demo.py
python3 -m unittest discover -v
```

The complete actual output is recorded in [expected-output.txt](expected-output.txt). Python 3.9+ and the standard library are used. The Git example also needs Git on PATH. No AI account, network access or reader assignment is required.

完整实际输出保存在 [expected-output.txt](expected-output.txt)。需要 Python 3.9 及以上版本和标准库；Git 示例还需环境中可调用 Git。不需要 AI 账号、网络访问或完成练习。
