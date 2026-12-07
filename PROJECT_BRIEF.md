# Project brief and retained decisions / 项目原始需求与已确认要求

This is durable project context for all future seasons. Read it together with
`AGENTS.md`, `EDITORIAL.md` and the curriculum files before continuing.

## Original user request / 最初需求原文

> 规划一个项目：用图解的形式向大众传达计算机科学技术相关的知识，帮助对计算机科学技术感兴趣的人进行学习，要有系统性，由浅入深，理论联系实际生活和工作、产业情况，融入最新AI发展信息，保持信息最新状态。你可以先规划设置哪些方向的课，用什么层次展开，各个层次设置哪些知识，最终计划开源到GitHub。可以参考斯坦福、MIT、普林斯顿、卡内基梅隆等大学的相关课程，但是要有自己的思路和风格。

## Accepted plan / 已有内容规划

- Name: 图解计算机世界 / Computing, Explained Visually.
- 12 directions × six depths = 72 planned teaching units.
- Depths: notice phenomena, build concepts, explain mechanisms, follow complete
  implementations, compare system tradeoffs, and judge frontiers/industry evidence.
- Four recurring cases: a message's journey, a purchase/bill, a photo's life,
  and a reliable knowledge assistant.
- Mathematics is supplied when needed through eight supporting concept cards.
- First release: 12 lessons. Later seasons extend existing units, initially
  prioritizing message and shopping cases, then photos and knowledge assistants.
- Main teaching method: familiar problem, intuition, mechanism, complete example,
  tradeoffs, and a return to real-world decisions.
- Reference universities: Stanford, MIT, Princeton, CMU; use them to check coverage,
  dependencies and rigor while retaining original explanation, artwork and style.

The COMPLETE original planning artifact is retained verbatim as
[`curriculum/original-blueprint.json`](curriculum/original-blueprint.json).
The canonical extracted unit/dependency map is
[`curriculum/plan.json`](curriculum/plan.json).
The bilingual published/planned map is
[`curriculum/roadmap.json`](curriculum/roadmap.json).
Release allocations are in [`curriculum/seasons.json`](curriculum/seasons.json).

The archive includes early exercise/experiment and implementation proposals.
The later confirmed requirements below take precedence where they differ;
the archive remains an honest record of the accepted planning work.

## Confirmed production requirements / 后续已确认的制作要求

- Make core lessons predominantly integrated graphics and text inside real
  GPT-generated teaching posters. A text-first article with a small box diagram
  does not meet the requested format.
- Long-form prose, code, glossary and references supplement the graphics and are
  collapsed by default. Complete examples remain; exercises/quizzes are omitted.
- English and Chinese are selectable, each with its own localized poster and text.
- Produce and publish requested completed seasons directly to
  `https://github.com/H8AB/computing-explained-visually` and its GitHub Pages site.
- Follow the prior curriculum overall. Each season records exact original unit
  IDs, prerequisites and published status instead of replacing the plan.

## Permanent contemporary-context requirement / 后续所有期次的长期要求

> 内容在普及长期通用的底层常识的同时，也要紧跟时代变化，结合当下社会情况和产业发展新动态。

The user explicitly confirmed this applies to ALL later seasons and asked that
both the original request and previous content plan be retained.

Each season must therefore combine durable fundamentals, concrete daily/work
contexts, and current industry/society/AI evidence. Clearly explain their
connection. Do not turn the course into either timeless abstractions without
real context or short-lived news without an underlying mechanism.

Current evidence needs publication/verification dates, source and uncertainty;
update it without rewriting stable principles merely to chase a headline.

## Permanent information-depth requirement / 长期信息充实度要求

> 通用的新要求：信息要有足够的充实度，不要为了易懂太过于简化

This applies to every future season. Explain in accessible language while
retaining essential technical content. The core illustrations must teach actual
mechanisms and meaningful relationships, not just category labels or analogies.
Supporting material should carry the complete causal process, necessary terms,
assumptions, worked values or states, exceptions, and engineering tradeoffs.
Stage the detail from intuition to mechanism and limits; do not equate brevity,
word count or a long glossary with sufficient explanation.

后续各期以分层解释降低门槛，不删掉决定结论的条件、机制、例外与取舍。
需要读者补齐的前置知识应明确链接；不把一个生活比喻当作完整技术解释。

The user subsequently requested that this depth standard also be applied
retroactively to seasons 01 and 02. The v0.3.1 revision reviews all 24 lessons,
records gaps and changes, and improves explanations, affected GPT posters and
complete examples while retaining the original units, URLs and bilingual format.

## Publication and review / 发布与审校

Keep original prompts, selected images, review notes and exact example outputs.
Run relevant checks, preserve prior season URLs, and verify publication.
The course has AI-assisted editorial checks; independent human expert review
and learner-study validation must not be implied without actual evidence.

## Reading experience / 阅读体验

The user requires the whole project to be welcoming and worth spending time with.
Use familiar questions and a meaningful visual process, clear entry points, easy
zoom and language switching, and optional depth. Integrate contemporary AI and
industry situations into the core illustrations; do not use a detached
“当下连接” / “contemporary connection” text card as a substitute. Keep dates,
primary sources and evidence limits in the supporting notes. Preserve technical
substance while reducing navigation and reading friction.

## Clear titles and natural language / 标题与语言长期规则

The user requires this permanently for the whole project and every later season:
- Main titles name the actual computing topic directly. A reader should recognize
  the subject immediately. Put a case, question or explanatory method in the
  subtitle when useful; do not make the reader decode a metaphor or vague referent.
- Check the title inside each GPT poster as well as page headings, gallery cards,
  navigation, curriculum labels and both language editions. Preserve original unit
  IDs, scope, prerequisites and stable URLs; original plan wording is traceability,
  not a requirement to keep an unclear public display title.
- Read all user-facing language for fluency, suitability and technical precision.
  Use natural Chinese and idiomatic English, clear subjects, familiar expressions
  and units, and consistent terminology. Explain an unfamiliar technical term where
  it first matters. Do not remove mechanisms or conditions to make wording shorter.
- Avoid invented everyday units such as “2币”. For the vending example, say
  “每件2元” and define all monetary quantities consistently. Mark synthetic prices
  as teaching assumptions. Keep units, arithmetic and meaning aligned across text,
  images and examples.
- Vague labels such as “计算过程的正确性” still leave the object unclear.
  Name the subject directly, for example “程序正确性证明”; explain the example
  and method in the subtitle.
- Examples of direct topic titles: “程序正确性证明” and “有限状态机”. Cases and
  methods can appear below them. These replace vague titles such as “怎样相信
  一个过程是对的” and “亲手造一个规则世界”.
- The review applies to all existing seasons as well as future content. Record
  reviewed scope, decisions and actual corrections; do not claim human validation.


## Core units and integrated case articles / 基础单元与综合案例

The original blueprint explicitly says a unit may have 1–3 illustrated articles
and “72 不是最终文章总数”. Season 06 completes the 72 canonical units. Season 07
follows the four original recurring cases across twelve additional illustrated
articles. These reuse original unit IDs and link their canonical background
lessons; they do not add or replace core units. `curriculum/casebook.json` records
the original-case trace. Keep curriculum coverage separate from article count,
preserve all canonical URLs, and distinguish a new case application from a new
fundamental topic. No exercises are introduced.

原规划明确允许单元拆成多篇图解；第六期补齐72个单元，第七期依原有四条案例
综合运用。综合案例标记为`case-study`，保留所复用的原单元与前置课程链接；
课程地图仍按72个基础单元统计，不能把文章总数当作基础知识覆盖数。


## Additional topic articles / 单元内的专题详解

From Season 08, `deep-dive` articles expand mechanisms inside existing original
units. `curriculum/deep-dives.json` records primary and related unit IDs and their
canonical prerequisites. These articles are listed separately on the course map;
the canonical map remains 72 units. Keep the original limit of 1–3 primary
articles per unit across core lessons, case studies and deep dives.

第八期起用`deep-dive`专题展开原单元内部机制，保留原单元、相关单元和基础课
前置链接。课程地图分开列出专题，仍按72个基础单元统计；基础课、综合案例和
专题合计，每个主归属单元仍遵守原规划的1–3篇范围。
