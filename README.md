# Computing, Explained Visually

[English course](https://h8ab.github.io/computing-explained-visually/en/)
· [中文课程](https://h8ab.github.io/computing-explained-visually/zh/)
· [中文项目说明](README.zh-CN.md)

[Season 09: Network, data and AI system mechanisms](https://h8ab.github.io/computing-explained-visually/en/seasons/09/) · [72-unit curriculum](https://h8ab.github.io/computing-explained-visually/en/curriculum/)

An open illustrated course connecting computer science to everyday life, real
work, and AI. Start with a familiar question, open the mechanism, follow a
complete example, and return to the real-world tradeoffs.

**9 seasons: 108 image-led lessons, 216 GPT teaching posters, in selectable English and Chinese.**

**v0.4.1 reviewed the titles and language of all 48 then-published lessons.** Main titles name the computing topic directly; case studies and methods appear below them. Chinese and English wording, units and source explanations are reviewed together.

**v0.3.1 revisits all 24 lessons in seasons 01/02 for explanatory depth.**
The revision fills missing mechanisms and complete traces, states assumptions
and tradeoffs, revises affected GPT posters, and extends the CSV/database and
timeout demonstrations. The [lesson review records](reviews/depth-2026-12-06/README.md)
explain what was changed and why. More words alone are not the quality criterion.
Each language has its own GPT-generated teaching poster with integrated explanations, examples and illustrations. The poster is the main reading surface; long-form text, terms, code and sources stay in a closed supporting section. Posters can be enlarged and downloaded. Editable SVG mechanism maps are retained as supplementary source assets. Switching languages keeps the
current lesson and, with JavaScript enabled, its current section. There are no
student exercises, quizzes, assignments, sign-ins or AI API requirements.

## The first season

1. Computers, networks, software and data
2. Computer input, processing and output
3. Programs, algorithms and runtime environments
4. AI answers: rules, classification and generation
5. Information encoding and compression
6. Programming fundamentals
7. Computer hardware and performance
8. How network messages travel
9. What a database does
10. Trust boundaries in computer systems
11. How programs execute
12. Processing bills with Python

Lessons combine original explanations, a GPT-generated teaching poster, worked walkthroughs,
conceptual distinctions, industry and AI connections, terms and primary sources.
The last lesson includes complete Python code and checked synthetic results.

## The second season · original-plan units

13. **T03-L0** — Algorithm efficiency
14. **T03-L1** — Common data structures
15. **T08-L0** — The software development process
16. **T08-L1** — Version control with Git
17. **T06-L1** — Internet addresses and protocols
18. **T06-L2** — Network requests and caching
19. **T07-L1** — Relational databases and SQL
20. **T07-L2** — Database indexes and transactions
21. **T07-L3** — Importing and querying data with SQLite
22. **T06-L3** — Network timeouts, retries and idempotency
23. **T10-L1** — Cryptography fundamentals
24. **T09-L1** — Training and evaluating machine learning

The SQLite order example and lost-response retry example are complete, checked demonstrations, not assignments. Each new lesson links to dated contemporary industry/society/AI evidence.

## The third season · original-plan units

25. **T04-L1** — The parts of a computer
26. **T04-L2** — CPU instructions and caches
27. **T05-L0** — Multitasking in an operating system
28. **T05-L1** — Processes, threads and files
29. **T11-L0** — User interface design
30. **T11-L1** — Pixels, coordinates and interaction state
31. **T11-L2** — Graphics rendering and event loops
32. **T11-L3** — Interactive graphics and accessibility
33. **T09-L2** — Neural networks and generative models
34. **T07-L4** — Data processing and search systems
35. **T07-L5** — Data governance for AI
36. **T09-L3** — AI classification and document retrieval

The accessible triangle-to-pixel stepper and offline source-backed assistant are complete demonstrations. The assistant combines a tiny trained topic router with permission/version/deletion filtering and exact source quotations; it does not call an LLM. Every new lesson includes dated contemporary evidence.

## The fourth season · original-plan units

37. **T01-L2** — Proving program correctness
38. **T01-L3** — Finite-state machines
39. **T03-L2** — Sorting, searching and graph algorithms
40. **T03-L3** — Route-planning algorithms
41. **T04-L3** — A CPU simulator and cache model
42. **T05-L2** — Operating system resource management
43. **T05-L3** — CPU scheduling and thread communication
44. **T08-L2** — Software testing and continuous integration
45. **T08-L3** — Releasing and rolling back an HTTP service
46. **T10-L2** — TLS, sessions and access control
47. **T10-L3** — Access checks and backup restoration
48. **T12-L1** — Costs and revenue of software and AI services

Six complete demonstrations cover a finite-state recognizer, directed routes, a tiny CPU/cache, scheduling/queues, loopback service delivery and closed security checks. Current AI/industry situations belong inside the illustrations; dated evidence remains in supporting notes. Familiar-story entry points and a local reading bookmark make the growing course easier to enter.

## The fifth season · original-plan units

49. **T01-L4** — Computational complexity and computability
50. **T02-L4** — Program interfaces, types and memory safety
51. **T02-L5** — Reviewing and checking AI-generated code
52. **T03-L4** — Greedy algorithms and dynamic programming
53. **T04-L4** — Compute performance and hardware bottlenecks
54. **T05-L4** — Processes, containers and virtual machines
55. **T06-L4** — Distributed systems and consistency
56. **T08-L4** — Service reliability, capacity and cost
57. **T09-L4** — Training and using AI models
58. **T10-L4** — Security for AI tool calls
59. **T11-L4** — Evaluating AI product usability
60. **T12-L2** — Computing standards and social effects

The illustrations compare concrete computational and system tradeoffs, trace AI
applications through data and permission boundaries, and connect current industry
evidence to durable principles. Two complete standard-library examples reproduce
task selection and performance/service-indicator calculations; they are optional
worked examples, with no exercises or model API requirements.

## The sixth season · original-plan units

61. **T01-L5** — Computational limits and quantum computing
62. **T03-L5** — Vector search and approximate nearest neighbors
63. **T04-L5** — The AI chip supply chain
64. **T05-L5** — Scheduling AI workloads and GPU memory
65. **T06-L5** — Real-time AI and global service deployment
66. **T08-L5** — AI-assisted software delivery and verification
67. **T09-L5** — AI advances and evaluation evidence
68. **T10-L5** — Security governance and post-quantum migration
69. **T11-L5** — Generative, voice and spatial interfaces
70. **T12-L3** — Investigating computing technology with statistical evidence
71. **T12-L4** — Evaluating AI project costs and benefits
72. **T12-L5** — Analyzing computing and AI industry trends

This season completes the original 72-unit map. Concrete calculations and traced examples connect computational limits, approximate retrieval, AI infrastructure, verified delivery, security, interfaces and industry evidence. Current claims retain dates and evidence limits; supplier announcements are not independent performance validation.

## The seventh season · integrated system cases

73. **T06-L2** — Message sending, delivery and read receipts
74. **T06-L4** — Message transactions, retries and deduplication
75. **T08-L4** — Message service reliability and privacy
76. **T07-L2** — Shopping orders and inventory transactions
77. **T10-L4** — Payments, refunds and reconciliation
78. **T12-L4** — Shopping service costs and release validation
79. **T11-L2** — Photo orientation, color and thumbnails
80. **T04-L4** — Photo processing memory, caches and performance
81. **T07-L5** — Photo search, deletion and provenance
82. **T07-L4** — Knowledge assistant updates and retrieval
83. **T09-L4** — Knowledge assistant citations, abstention and evaluation
84. **T08-L5** — Knowledge assistant tool permissions and release

These twelve articles follow the four complete cases in the original blueprint: messages, shopping, photos and a knowledge assistant. They reuse the existing 72 units rather than adding a new core curriculum. Four complete offline implementations retain actual outputs and failure cases; no model API, payment service or learner exercises are required. The curriculum keeps 72 canonical links and lists case articles separately.

## The eighth season · topic deep dives

85. **T01-L1** — Unicode and UTF-8 text encoding
86. **T01-L1** — Integer overflow and floating-point error
87. **T01-L2** — Loop invariants and binary-search correctness
88. **T01-L3** — Finite-state machines and protocol validation
89. **T02-L2** — Function calls, recursion and the call stack
90. **T02-L2** — Parsing, syntax trees and execution
91. **T02-L4** — Types, interfaces and memory ownership
92. **T03-L1** — Hash tables, collisions and resizing
93. **T03-L2** — Sorting, stability and search
94. **T03-L4** — Dynamic programming and text edit distance
95. **T04-L2** — CPU caches and memory locality
96. **T05-L2** — Virtual memory, address translation and page faults

These twelve articles expand existing original-plan units, retaining the canonical 72-unit map and their background links. Three complete offline examples follow text/number representation, program structures, algorithms and memory models. Mechanisms include full traces, assumptions, counterexamples and dated AI/industry evidence; there are no reader exercises.

## The ninth season · topic deep dives

97. **T06-L1** — DNS resolution and caching
98. **T06-L2** — HTTP caching, freshness and validators
99. **T06-L4** — Replication, quorums and stale reads
100. **T07-L1** — Relational databases, joins and null values
101. **T07-L2** — Database indexes and query plans
102. **T07-L4** — Data pipelines, event time and late data
103. **T09-L1** — Model training, data splits and data leakage
104. **T09-L2** — Tokens, attention and KV caching
105. **T04-L4** — Model quantization, numerical error and inference memory
106. **T10-L1** — Authentication, authorization and passkeys
107. **T11-L3** — Accessible interfaces and AI action feedback
108. **T12-L4** — AI service costs and verified task outcomes

These twelve articles expand existing network, database, AI, security, interaction and technology-decision units. Complete offline examples reproduce cache/replica states, SQL results, numerical AI mechanisms and synthetic task costs. An optional bilingual interactive demonstration follows preview, confirmation, cancellation and versioned undo. No model API or production benchmark is implied.

## Run and maintain

Python 3.9+ and the standard library build the course and run the Python demonstrations. No install step is needed. The optional browser-demo maintainer check uses Node.js 18+.

```sh
python3 scripts/check_content.py
python3 scripts/check_curriculum.py
python3 scripts/check_visuals.py
python3 scripts/check_examples.py
python3 -m unittest discover -s examples/bill-analyzer -v
python3 scripts/build.py
python3 -m http.server 8000 --directory docs
```

Open `http://localhost:8000/`. `docs/` is generated and published by GitHub Pages
from `main:/docs`. GitHub Actions validates content, the runnable example, and
generated-file consistency on pushes and pull requests. Plain HTML keeps the
whole course readable without JavaScript; JavaScript adds course search and
section-preserving language switching.

## Layout

- `content/lessons/`: bilingual structured source, diagrams and source records.
- `scripts/`: static publisher and release checks.
- `site-assets/`: CSS, small browser enhancements and project artwork.
- `visual-assets/`: 216 GPT-generated PNG posters, exact prompts and per-image review records.
- `docs/`: generated visual gallery, image-led pages, PNG posters and supplementary SVG outputs.
- `examples/`: complete Python/browser demonstrations and synthetic data.
- `radar/`: dated, bilingual AI observations with evidence limits.
- `curriculum/`: long-term 72-unit map, published vs planned.

## Editorial status and future scope

Version 0.9.0 (9 seasons, 2026-12-08) was produced with AI assistance and checked for bilingual structure,
sources, internal links and example behavior. It has not undergone independent
expert peer review or a learner study. Corrections and independent reproduction
are welcome. Current sources for seasons 01–04 were checked on 2026-12-06, and seasons 05–08 sources and dated context on 2026-12-07. Season 09 research and source checks span 2026-12-07–08, with actual dates retained per record. Earlier observations remain archived. A verification date is not a claim
that the underlying source was published that day.

The long-term map has 12 directions and six depths: notice, name, explain, follow
implementation, compare systems, and assess frontiers. Future releases can
deepen the shared stories of messages, purchases, photos, and knowledge assistants.
University references inform coverage and dependencies; the explanations, diagrams
and sequencing are original.

See [maintenance](MAINTENANCE.md), [contributing](CONTRIBUTING.md), and
[release history](CHANGELOG.md). No unattended news-monitoring schedule is set up.

## Licenses

Original prose and diagrams: [CC BY 4.0](LICENSE-CONTENT).
Source code, including site-generation and diagram-rendering code: [MIT](LICENSE-CODE).
The content license applies to educational text embedded in generated HTML and
SVG outputs; the code license applies to their implementation.
Sources and names retain their own terms: [third-party notices](THIRD_PARTY_NOTICES.md).

## Retained project requirements

Read [PROJECT_BRIEF.md](PROJECT_BRIEF.md), [AGENTS.md](AGENTS.md), and [EDITORIAL.md](EDITORIAL.md). The original user brief and full 72-unit plan are retained under `curriculum/`; future seasons must follow them and combine durable fundamentals with contemporary society, work, industry and AI. This is a permanent requirement, not only a season-two theme.

The permanent depth requirement also applies: explanations must be substantial. Use staged detail while retaining mechanisms, assumptions, causal steps, terms, exceptions and tradeoffs; accessibility is not a reason to remove essential knowledge.
