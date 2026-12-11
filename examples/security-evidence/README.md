# Security and recovery evidence / 安全与恢复证据

Complete offline examples for articles 141–144. Python 3.9+ standard library;
no accounts, AI API, external requests, encryption/signature implementation or
third-party packages. The demonstration uses actual SHA-256 and in-memory SQLite.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The ASCII strings `invoice:6000` and `invoice:6500` produce the complete recorded
64-hex-character digests. A changed message can match an attacker-supplied new
hash; it does not match the independently trusted original digest. A plain hash
supplies neither sender identity nor confidentiality. Poster prefixes are visual
labels, never a recommendation to compare truncated hashes for security.

The TLS example is a conjunction of explicitly supplied validation predicates:
expected host, chain signatures, locally trusted root, validity, constraints and
handshake key possession. It rejects selected wrong-name/expired/untrusted cases.
It does not parse certificates, implement X.509 path validation, wildcard/IDNA
matching, revocation or a TLS handshake. Encryption and digital signatures are
explained conceptually in the article and are not replaced with homemade crypto.

Recovery actually creates 100 synthetic order IDs in SQLite, replays the ordered
archive 101–110 atomically, and verifies 110 restored IDs. A missing archive link
rolls back the attempted replay. These order IDs stand in for a selected teaching
log sequence; this is not SQLite's own WAL or a complete database-backup tool.
The supplied clock has recovery point 09:10, unrecoverable loss of the primary
datastore at 09:12, and restored service 09:40. This is not an ordinary process
crash with the primary storage still available. Unarchived IDs 111/112 were
committed before that loss. The recovery gap is 2 minutes,
and outage 28 minutes, meeting the fictional objectives 5/30 minutes. No physical
backup, key recovery, power failure or real RPO/RTO measurement occurs.

Tool-policy decisions use a trusted actor separate from retrieved document text.
Alice can read policy D1; export to `attacker.example`, Bob's order and other
records are denied. Proposals are fixed fixtures. No model proposes actions, no
network request is sent and the code does not claim complete prompt-injection
prevention. A document instruction cannot expand the policy's allowed actions.

本例实际复算SHA-256和内存SQLite事务。TLS证书条件与工具授权采用明确的逻辑模型，
不实现密码算法、完整证书验证或模型运行。恢复时间来自教学时钟，数据编号代替选定
日志序列，不代表SQLite自身日志格式，也不构成真实备份恢复或服务性能测量。
