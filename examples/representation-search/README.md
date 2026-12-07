# Text, numbers and search / 文字、数值与查找

Run `python3 represent.py` with Python 3.9+ and its standard library. The exact
stdout is retained in `expected-output.txt`; `python3 -m unittest -v` runs
maintainer checks. Reading the worked example requires no installation or task.

`Aé中👩‍💻` has six Unicode code points and 17 UTF-8 bytes. The program prints each
code point's bytes and normalizes decomposed `e` plus U+0301 to composed `é`.
The four grapheme clusters shown in the lesson are a specified segmentation of
this one example: this program does not implement general Unicode grapheme
segmentation, render fonts, or run a model tokenizer. Splitting byte streams
inside a multibyte character requires incremental buffering in a real receiver.

The unsigned eight-bit model wraps 250+10 to 4; a separate checked model rejects
260. Python integers themselves remain arbitrary precision. `float32` explicitly
rounds through a 32-bit IEEE representation; binary64 demonstrates why
0.1+0.2 differs from 0.3. Decimal values are constructed from decimal strings;
currency applications additionally require a defined rounding policy and unit.

Binary search returns the first insertion position whose value is at least the
target, using `[lo,hi)`. Its precondition is an ascending array and consistent
comparison. A returned insertion point is not necessarily an equal element.
Every loop step preserves the left/right partition and reduces the interval.
The library oracle and exhaustive small sorted inputs check this implementation.

The protocol DFA accepts `HELLO AUTH DATA* FIN CLOSE` and rejects incomplete,
out-of-order and unknown events. `AUTH` is an abstract trusted event; credentials,
network packets and real protocol authentication are outside this model. The
19,531 words checked through length six are bounded evidence, not an infinite
language proof. All examples use original synthetic inputs.

使用Python 3.9及以上版本运行`python3 represent.py`，实际输出保存在
`expected-output.txt`。维护测试由`python3 -m unittest -v`执行，读者无需完成练习。

文字示例有6个码点、17个UTF-8字节；程序逐项打印编码并运行NFC规范化。
图中的4个扩展字素是该固定例子的分组，程序未实现通用字素分割，也不计算模型token数。
整数环绕与越界拒绝是两种明确的教学策略，不能推断所有语言都会环绕；Python整数不按8位溢出。
浮点示例区分binary32、binary64和从十进制字符串建立的Decimal。

二分查找要求数组按同一比较规则升序排列，返回插入位置；还要检查边界与相等，才能判断是否存在。
有限状态机检查事件顺序，不能据此认定身份、载荷安全或网络可靠。维护测试枚举了设定长度内的词，
不把有限测试当作所有输入的证明。
