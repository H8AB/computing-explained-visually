# Curriculum map / 课程地图

`roadmap.json` is a bilingual map of 72 planned units: 12 directions × 6 depths.
Its `status` and `lesson_id` distinguish published material across seasons from future
scope. A unit is a teaching module, not a promise of a single article or a fixed
number of study hours.

`roadmap.json` 保存 12 个方向、6 种深度的双语地图。`status` 与 `lesson_id` 区分
已发布内容和未来规划。教学单元可以拆成多篇文章，不代表固定学习时长。

## Organizing idea / 编排方法

Notice a phenomenon, build vocabulary, explain its mechanism, follow a complete
implementation, compare system tradeoffs, and assess frontiers. Revisit messages,
purchases, photos and AI assistants at increasing depth. This edition uses
complete examples and deliberately omits exercises and quizzes.

从现象、概念和机制出发，跟踪完整实现，再比较系统取舍、判断前沿。
反复打开消息、购物、照片和 AI 助手四条生活线索。本版采用完整示例，不设练习和测验。

## Coverage references / 覆盖面参考

- [Stanford undergraduate requirements](https://www.cs.stanford.edu/bs-degree-requirements): foundations, core, depth and projects.
- [MIT 6-3](https://catalog.mit.edu/degree-charts/computer-science-engineering-course-6-3/): programming, algorithms, computation structures and systems.
- [Princeton undergraduate requirements](https://www.cs.princeton.edu/ugrad/undergraduate-degrees-requirements): introductory, systems and algorithm foundations, with independent work.
- [CMU computer science](https://coursecatalog.web.cmu.edu/schools-colleges/schoolofcomputerscience/undergraduatecomputerscience/computer-science-bs/): programming paradigms, systems, algorithms and theory.
- [Stanford CS336](https://cs336.stanford.edu/): the full language-model creation chain as a deeper reference.

Checked 2026-12-02. Requirements can vary by year/cohort. These inform coverage
and prerequisite thinking; the prose, diagrams, examples and sequencing are
original. No university endorsement or degree equivalence is implied.

## Retained plan and release mapping

`original-blueprint.json` is the complete original planning archive; later confirmed requirements override exercise/format proposals in that archive. `plan.json` extracts all72 original units and prerequisites. `seasons.json` assigns original units to releases. `scripts/check_curriculum.py` checks that new titles, units and prerequisites follow the accepted plan and each new season includes dated contemporary context.

原始需求与长期要求见项目根目录 `PROJECT_BRIEF.md`、`AGENTS.md` 与 `EDITORIAL.md`。第二期按照原有消息/购物优先案例展开，不另建替代课程结构。

第三期按原规划继续相册与知识助手案例，包含硬件/系统、图形/交互、生成模型和
数据/检索治理 12 个单元，累计发布 36/72 单元。信息充实度是长期要求：分层解释，
保留完整机制、条件、因果过程、必要术语、例外和取舍，不为易懂而过度简化。

Seasons 10–13 add 48 topic articles within the original units. The 72 canonical units, 12 case articles and 72 deep dives are counted separately; there are 156 primary articles in total. Each primary unit still has at most three articles.

第十至十三期在原单元内增加48篇专题；72个基础单元、12篇综合案例和72篇专题详解分开统计，累计156篇主文章，各主归属单元最多三篇。

Seasons 14–15 add 24 topic articles within the original units. The 72 canonical units, 12 case articles and 96 deep dives are counted separately; there are 180 primary articles in total. Each primary unit still has at most three articles.

第十四至十五期在原单元内增加24篇专题；72个基础单元、12篇综合案例和96篇专题详解分开统计，累计180篇主文章，各主归属单元最多三篇。

Seasons 16–17 add 24 topic articles within the original units. The 72 canonical units, 12 case articles and 120 deep dives are counted separately; there are 204 primary articles in total. Each primary unit still has at most three articles.

第十六至十七期在原单元内增加24篇专题；72个基础单元、12篇综合案例和120篇专题详解分开统计，累计204篇主文章，各主归属单元最多三篇。
