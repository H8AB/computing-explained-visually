# Order-language recognizer / 订单事件语言识别器

Complete offline demonstration for lesson 38. Python 3.9+ standard library only;
no installation, network, payment, persistence or student assignment. A currently
supported Python version is recommended; 3.9 is the syntax compatibility floor.

第 38 课的完整离线演示。仅用 Python 3.9+ 标准库，不安装依赖、不联网、
不付款、不持久化；不是读者作业。建议使用仍获支持的 Python，3.9 仅为语法兼容下限。

```sh
python3 world.py
python3 -m unittest -v
```

`expected-output.txt` was captured from the actual first command, without editing.
It contains the full successful trace, incomplete prefixes, cancellations, a
bad order, duplicate pay, an unknown token and the bounded enumeration result.

`expected-output.txt` 是上述首条命令的实际完整输出，包含成功轨迹、未完成前缀、
取消、顺序错误、重复付款事件、未知符号，以及有界枚举结果。

## Formal contract / 形式契约

Q = {NEW, PAID, SHIPPED, DELIVERED, CANCELED, ERROR};
Σ = {pay, ship, deliver, cancel}; start q₀ = NEW; F = {DELIVERED, CANCELED}.
One token such as `deliver` is one alphabet symbol; its letters are not separate
inputs. δ is the total mapping Q × Σ → Q. The table below specifies all 24 pairs.
The implementation initializes every pair to ERROR, then overrides five pairs.

每个 `deliver` 等事件词是一个符号，不按单个字母读取。
δ 是 Q × Σ → Q 的全函数，下表列出全部 24 对。实现先把所有转移设成 ERROR，
再覆盖五个允许的转移。

| State / 状态 | pay | ship | deliver | cancel |
|---|---|---|---|---|
| NEW | PAID | ERROR | ERROR | CANCELED |
| PAID | ERROR | SHIPPED | ERROR | CANCELED |
| SHIPPED | ERROR | ERROR | DELIVERED | ERROR |
| DELIVERED | ERROR | ERROR | ERROR | ERROR |
| CANCELED | ERROR | ERROR | ERROR | ERROR |
| ERROR | ERROR | ERROR | ERROR | ERROR |

`simulate` consumes the entire sequence before testing final-state membership in
F. The empty sequence ε and incomplete prefixes are rejected. A known event in
the wrong state enters the absorbing ERROR state; later events cannot repair it.
An unknown token is outside Σ and raises ValueError at the input boundary.
Passing one plain text string instead of a sequence of tokens also raises ValueError.

`simulate` 读完全部事件才检查是否在 F 中；空串 ε 和未完成前缀不被接受。
已知符号用错位置会进入吸收态 ERROR，后续事件不能补救；未知符号不属于 Σ，
在输入边界抛出 ValueError。不能把一个普通文本字符串当成事件序列传入。

The recognized language is exactly `{cancel, pay cancel, pay ship deliver}`.
Reason: the only accepting routes from NEW are its cancel edge, PAID's cancel
edge, and SHIPPED's deliver edge; both accepting states reject every extra token.
This structural argument describes arbitrary lengths in this model. Separately,
tests enumerate all 1 + 4 + 16 + 64 + 256 + 1024 = 1365 words of lengths 0–5,
comparing with an independently stated set of three words. Enumeration alone
does not establish agreement at every untested length or correctness of a real shop.

接受语言恰为 `{cancel, pay cancel, pay ship deliver}`：从 NEW 能到接受态的路线
只有直接取消、付款后取消、付款发货后送达；接受态之后任何事件都会拒绝。
这是根据转移结构对任意长度的解释。另有测试枚举长度 0–5 的 1365 个串，
与独立写出的三元素集合比较。有界枚举本身不证明未测长度，更不证明真实商店正确。

## Limits / 边界

This abstraction forgets amounts, order identities, timestamps, authorization,
refund effects and delivery evidence. `pay` is merely a symbol; PAID is a model
label. Rejecting repeated pay is this language's policy, not guidance for payment
retries. Real duplicated requests need an explicit idempotency contract (lesson
22). Acceptance means a complete permitted event sequence, not business success,
money movement or a trustworthy AI agent. A model-generated proposed event still
requires input checks and authorization before any real effect.

抽象省略金额、订单身份、时间、授权、退款和送达凭证；`pay` 只是符号，PAID
只是模型标签。重复 pay 被拒绝是本语言的规则，不是支付重试通则；真实重复请求
要有明确的幂等契约（第 22 课）。接受表示事件顺序完整合法，不等于现实成功、
转账或 AI 可信。模型提出的事件也仍须校验和授权，才能产生真实效果。
