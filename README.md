# Computing, Explained Visually

[English course](https://h8ab.github.io/computing-explained-visually/en/)
· [中文课程](https://h8ab.github.io/computing-explained-visually/zh/)
· [中文项目说明](README.zh-CN.md)

[Season 04: From verified rules to delivered services](https://h8ab.github.io/computing-explained-visually/en/seasons/04/) · [Original72-unit curriculum](https://h8ab.github.io/computing-explained-visually/en/curriculum/)

An open illustrated course connecting computer science to everyday life, real
work, and AI. Start with a familiar question, open the mechanism, follow a
complete example, and return to the real-world tradeoffs.

**Four seasons: 48 image-led lessons, 96 GPT teaching posters, in selectable English and Chinese.**

**v0.3.1 revisits all 24 lessons in seasons 01/02 for explanatory depth.**
The revision fills missing mechanisms and complete traces, states assumptions
and tradeoffs, revises affected GPT posters, and extends the CSV/database and
timeout demonstrations. The [lesson review records](reviews/depth-2026-12-06/README.md)
explain what was changed and why. More words alone are not the quality criterion.
Each language has its own GPT-generated teaching poster with integrated explanations, examples and illustrations. The poster is the main reading surface; long-form text, terms, code and sources stay in a closed supporting section. Posters can be enlarged and downloaded. Editable SVG mechanism maps are retained as supplementary source assets. Switching languages keeps the
current lesson and, with JavaScript enabled, its current section. There are no
student exercises, quizzes, assignments, sign-ins or AI API requirements.

## The first season

1. The computing world behind a click
2. What does a computer compute?
3. From intent to a program
4. How AI produces an answer
5. How information becomes bits
6. Five building blocks of a program
7. Why devices get fast, slow, and hot
8. A message's journey
9. When orders outgrow a spreadsheet
10. Where systems place trust
11. How code runs
12. A small tool for everyday work

Lessons combine original explanations, an editable diagram, worked walkthroughs,
conceptual distinctions, industry and AI connections, terms and primary sources.
The last lesson includes complete Python code and checked synthetic results.

## The second season · original-plan units

13. **T03-L0** — Why can the same task take different amounts of time?
14. **T03-L1** — Which container should hold the data?
15. **T08-L0** — Why can a small feature involve a whole team?
16. **T08-L1** — The shared language of collaborative development
17. **T06-L1** — Internet addresses and rules
18. **T06-L2** — The life of a request
19. **T07-L1** — Tables, relationships, and queries
20. **T07-L2** — Fast queries, correct records
21. **T07-L3** — Build a small queryable world
22. **T06-L3** — Observe a service failure
23. **T10-L1** — The building blocks of security
24. **T09-L1** — What does a machine learn?

The SQLite order example and lost-response retry example are complete, checked demonstrations, not assignments. Each new lesson links to dated contemporary industry/society/AI evidence.

## The third season · original-plan units

25. **T04-L1** — From switches to a computer
26. **T04-L2** — How an instruction executes
27. **T05-L0** — Why music can play while you work
28. **T05-L1** — Processes, threads and files
29. **T11-L0** — Why some interfaces feel understandable
30. **T11-L1** — Pixels, coordinates and interaction state
31. **T11-L2** — How an image and an interface are formed
32. **T11-L3** — Making an accessible interactive explanation
33. **T09-L2** — From vectors to generative models
34. **T07-L4** — From databases to data and search systems
35. **T07-L5** — Why AI needs continuously governed data
36. **T09-L3** — Following an AI workflow end to end

The accessible triangle-to-pixel stepper and offline source-backed assistant are complete demonstrations. The assistant combines a tiny trained topic router with permission/version/deletion filtering and exact source quotations; it does not call an LLM. Every new lesson includes dated contemporary evidence.

## The fourth season · original-plan units

37. **T01-L2** — Why a procedure can be trusted
38. **T01-L3** — Build a small rule-based world
39. **T03-L2** — Following an algorithm through a graph
40. **T03-L3** — A measurable route planner
41. **T04-L3** — Inspecting a miniature CPU
42. **T05-L2** — Scheduling and protecting resources
43. **T05-L3** — Following a scheduling and concurrency example
44. **T08-L2** — Changing software reliably
45. **T08-L3** — Delivering a small service
46. **T10-L2** — Why one lock is not enough
47. **T10-L3** — Checking a design in a closed teaching environment
48. **T12-L1** — How computing creates and captures value

Six complete demonstrations cover a finite-state recognizer, directed routes, a tiny CPU/cache, scheduling/queues, loopback service delivery and closed security checks. Current AI/industry situations belong inside the illustrations; dated evidence remains in supporting notes. Familiar-story entry points and a local reading bookmark make the growing course easier to enter.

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
- `visual-assets/`: 96 GPT-generated PNG posters, exact prompts and per-image review records.
- `docs/`: generated visual gallery, image-led pages, PNG posters and supplementary SVG outputs.
- `examples/`: complete Python/browser demonstrations and synthetic data.
- `radar/`: dated, bilingual AI observations with evidence limits.
- `curriculum/`: long-term 72-unit map, published vs planned.

## Editorial status and future scope

Version 0.3.1 (three seasons, 2026-12-06) was produced with AI assistance and checked for bilingual structure,
sources, internal links and example behavior. It has not undergone independent
expert peer review or a learner study. Corrections and independent reproduction
are welcome. Season01 sources were checked on2026-12-02; season 02/03 sources and dated context on 2026-12-06. A verification date is not a claim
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

Read [PROJECT_BRIEF.md](PROJECT_BRIEF.md), [AGENTS.md](AGENTS.md), and [EDITORIAL.md](EDITORIAL.md). The original user brief and full72-unit plan are retained under `curriculum/`; future seasons must follow them and combine durable fundamentals with contemporary society, work, industry and AI. This is a permanent requirement, not only a season-two theme.

The permanent depth requirement also applies: explanations must be substantial. Use staged detail while retaining mechanisms, assumptions, causal steps, terms, exceptions and tradeoffs; accessibility is not a reason to remove essential knowledge.
