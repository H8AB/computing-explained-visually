# Closed security-control fixture / 封闭的安全控制样例

Lesson 47 uses only synthetic data, no network, no installation and no secrets.
The script creates a `TemporaryDirectory`, writes its own teaching files and
removes that directory on exit. It does not inspect user files, scan a computer,
authenticate people or test a remote system. Standard library only; minimum
Python 3.9, checked with Python 3.9.6 on 2026-12-06.

第 47 课只用合成数据，不联网、不安装依赖、不使用秘密。程序在 `TemporaryDirectory`
创建并处理自己的教学文件，结束后删除该目录；不检查用户文件、不扫描电脑、不认证真人、
不测试远程系统。仅用标准库，最低 Python 3.9；2026-12-06 在 Python 3.9.6 实测。

From this directory / 在本目录运行：

```sh
python3 -m unittest -v
python3 check.py
```

`expected-output.txt` is captured from an actual run. Seven tests check the owner
read and minimum returned fields, wrong owner/role and export denials, consistent
unknown-resource denial, mock email/token omission, restored bytes and meaning,
refusal to overwrite, backup tampering before target creation, and unreviewed
dependency rejection.

`expected-output.txt` 保存实际输出。七项测试检查所有者读取与最少返回字段、错误所有者/
角色及导出拒绝、未知对象统一拒绝、邮箱/令牌省略、恢复字节与内容、不覆盖已有文件、篡改时
不创建恢复目标，以及未经审查的依赖清单拒绝。

The trusted **fixture principal**, not a request parameter, supplies identity and
role. Customer C1 owns O15 and may read its status; C2 is denied, analyst A1 is
denied, and export is denied for everyone. Even C1 with the analyst role is denied.
The caller/role fixtures illustrate authorization and are **not authentication**.
Denied access raises `PermissionError("forbidden")`; an unknown resource is also
denied, without revealing whether another customer's record exists.

身份与角色由可信**测试夹具**提供，不取自请求。C1 顾客拥有 O15，可读状态；C2、分析员
A1 不能读，所有人都不能导出；即使 ID 为 C1，角色改为分析员也被拒绝。夹具演示授权，
**没有实现认证**。拒绝抛出 `PermissionError("forbidden")`，未知对象同样拒绝。

`dependencies.json` names four standard-library modules with purposes and an
empty third-party list. The code compares it with the explicitly reviewed set;
it does not install packages, query vulnerability feeds, prove import provenance
or certify that an interpreter is patched. A real dependency review also needs
versions, provenance, maintainers, transitive dependencies, advisories and update policy.

`dependencies.json` 列出四个标准库模块及用途，第三方列表为空；代码对比明确审查过的集合，
不安装包、不查询漏洞库、不证明模块来源，也不保证解释器已修补。真实依赖审查还需核对版本、
来源、维护者、间接依赖、漏洞公告与更新策略。

The log constructs an allowlisted event schema and substitutes `[REDACTED]` for
the mock email and token. It retains actor, action, resource and result so the
decision remains explainable. There is no arbitrary message field. This does not
detect personal data hidden in arbitrary strings; it is a closed fixture, not a
general redaction library. Logs still need access controls, retention and inspection.

日志通过允许字段构造事件，将虚构邮箱和令牌替换为 `[REDACTED]`，保留行为者、动作、对象与
结果供解释。没有任意消息字段，也不会检测任意字符串内的敏感信息；它不是通用脱敏库。

Recovery keeps the original expected digest separately in memory, copies the
synthetic source into a new backup, damages the working copy, checks backup bytes
against the trusted reference and restores into a **new** file. Tests compare exact
bytes and parsed record meaning. The damaged working copy is retained until the
temporary directory exits. A changed backup raises `ValueError("backup integrity
mismatch")` before any restore target is created. Existing backup or restore paths
raise `FileExistsError`. Other I/O or malformed-data errors propagate rather than
being converted into a false success.

恢复流程在内存独立保留预期摘要，复制合成数据后损坏工作副本，再相对可信参照核对备份并写到
**新文件**；测试同时比较字节与解析内容。篡改备份在创建目标前报完整性错误，已有路径不覆盖。
其他 I/O 或格式错误向外报告，不伪装为成功。

A digest cannot establish backup origin when an attacker can replace both backup
and reference. One same-directory temporary copy proves neither off-site resilience,
encryption/key recovery, retention, crash consistency nor a recovery-time objective.
The test demonstrates this bounded path; production recovery needs independent
storage/access, trustworthy references and repeated restoration checks.

攻击者若能同时改备份和参照，摘要不能认证来源；同一临时目录的副本也不能证明异地恢复、加密
密钥可用、长期留存、断电一致性或恢复时限。生产恢复需要独立存储与权限、可信参照和重复验证。
