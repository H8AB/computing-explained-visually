# Evidence, migration and decisions / 证据、迁移与决策

Complete offline worked examples for articles 152–156. Python 3.9+ standard
library only; no model, vendor service, network request or credentials.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The fictional cost comparison uses the same supplied 1,000 tasks/day: self-hosting
has daily amortized setup 1 USD, compute 12, storage 3 and review 2, totaling 18;
the managed option has service 10 and review 2, totaling 12. These supplied costs
are not market prices or evidence of matched quality. Code, weights and data
can have different licenses; this arithmetic does not grant use or redistribution
rights, establish OSI conformance, or clear a real deployment legally.

The migration actually serializes Alice's live D1 and deleted D3, excludes Bob's
D2, then maps Alice to acctA explicitly. It preserves identifiers, versions,
permissions and deletion tombstones. A missing identity mapping fails instead of
silently widening access. D1 is readable only by acctA and D3 is not resurrected.
This supplied metadata model is not a general import validator, production
authorization service, portable model format or complete provider migration.

The paired table has both systems correct on 14 tasks, baseline alone on 1,
candidate alone on 4, and neither on 1. Baseline 15/20 and candidate 18/20 differ
by 15 percentage points, or 20% relative to the baseline. The illustrative Wilson
interval for 18/20 is conditional on independent, representative Bernoulli trials.
It is not an interval for the paired difference and does not turn a hand-picked
task set into a population estimate. No benchmark or AI system was run.

Energy uses an average IT load of 60 MW and a matched-period facility/IT energy
ratio (PUE) of 1.2. Over 8,760 hours, IT energy is 525,600 MWh and facility energy
630,720 MWh = 630.72 GWh. A 100 MW nameplate alone cannot supply either number.
Half the operating hours halves energy at the same supplied average load and
PUE. These are synthetic accounting inputs, not measurements or an AI forecast;
facility energy also includes non-IT overhead and need not all serve AI.

The cryptographic migration example only negotiates symbolic profile H. When H
is required, both peers must support H; every other pair rejects, without silently
falling back to legacy. Confidentiality lifetime 15 years plus migration lead time
5 years gives a hypothetical 20-year horizon, compared with a hypothetical 10-year
threat horizon. Neither horizon predicts a quantum computer. The model implements
no encryption, TLS, hybrid construction, security proof or compliance assessment.

本例复算假设成本、带权限与删除标记的数据迁移、成对评估计数、能源单位及必须满足的
符号化安全配置。全部输入均为明确的教学条件，不调用AI或厂商服务，不进行价格、
能耗、量子计算能力或法律合规测量。统计区间有独立且有代表性的采样前提，不能充当
成对差值区间，也不能为人工挑选的任务集自动赋予总体代表性。
