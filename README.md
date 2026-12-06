# Computing, Explained Visually

[English course](https://h8ab.github.io/computing-explained-visually/en/)
· [中文课程](https://h8ab.github.io/computing-explained-visually/zh/)
· [中文项目说明](README.zh-CN.md)

[Season02: From organized data to reliable requests](https://h8ab.github.io/computing-explained-visually/en/seasons/02/) · [Original72-unit curriculum](https://h8ab.github.io/computing-explained-visually/en/curriculum/)

An open illustrated course connecting computer science to everyday life, real
work, and AI. Start with a familiar question, open the mechanism, follow a
complete example, and return to the real-world tradeoffs.

**Two seasons: 24 image-led lessons,48 GPT teaching posters, in selectable English and Chinese.**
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

## Run and maintain

Python 3.9+ and the standard library are sufficient. No install step is needed.

```sh
python3 scripts/check_content.py
python3 scripts/check_curriculum.py
python3 scripts/check_visuals.py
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
- `visual-assets/`: 48 GPT-generated PNG posters, exact prompts and per-image review records.
- `docs/`: generated visual gallery, image-led pages, PNG posters and supplementary SVG outputs.
- `examples/`: complete worked Python examples and synthetic CSV data.
- `radar/`: dated, bilingual AI observations with evidence limits.
- `curriculum/`: long-term 72-unit map, published vs planned.

## Editorial status and future scope

Version 0.2.0 (two seasons, 2026-12-06) was produced with AI assistance and checked for bilingual structure,
sources, internal links and example behavior. It has not undergone independent
expert peer review or a learner study. Corrections and independent reproduction
are welcome. Season01 sources were checked on2026-12-02; season02 sources and dated context on2026-12-06. A verification date is not a claim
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
