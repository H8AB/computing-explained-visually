# 图解计算机世界

[中文课程](https://h8ab.github.io/computing-explained-visually/zh/)
· [English course](https://h8ab.github.io/computing-explained-visually/en/)
· [English README](README.md)

[第二期：从数据组织到可靠请求](https://h8ab.github.io/computing-explained-visually/zh/seasons/02/) · [原规划72单元课程地图](https://h8ab.github.io/computing-explained-visually/zh/curriculum/)

面向有好奇心的大众，把计算机科学连接到日常生活、现实工作和 AI。
从熟悉的问题出发，通过图解打开机制，跟踪完整示例，再理解现实中的适用条件。

**两期累计 24 课、48 张 GPT 图文信息图，中英文可切换。核心原理、过程和例子放在图中，长文字、代码、术语和来源默认折叠作为补充。主图可以放大和下载。**
切换语言保留当前课程，启用 JavaScript 时也保留当前章节。
按项目要求，没有练习、测验和作业。阅读无需登录、安装软件或使用 AI API。

## 首期课程

1. 一次点击背后的计算机世界
2. 计算机究竟在“计算”什么
3. 程序怎样把想法变成动作
4. AI 是怎样参与一次回答的
5. 信息怎样变成比特
6. 程序的五块积木
7. 手机为什么会快、卡、热
8. 一条消息怎样到达朋友手机
9. 为什么订单不能只放在一个表格里
10. 系统为什么会信错人
11. 代码为什么这样运行
12. 做一个生活自动化工具

每课包括原创讲解、可编辑图解、完整过程示例、概念辨析、产业与 AI 联系、
术语和一手来源。最后一课附完整 Python 程序与已核对的虚构数据运行结果。

## 第二期 · 对应原规划

13. **T03-L0** — 同一件事为什么有不同快慢
14. **T03-L1** — 数据要放在哪一种容器里
15. **T08-L0** — 一个小功能为什么需要一群人
16. **T08-L1** — 协作开发的共同语言
17. **T06-L1** — 互联网的地址与规则
18. **T06-L2** — 一个请求经历了什么
19. **T07-L1** — 表、关系和查询
20. **T07-L2** — 为什么查得快，还不能记错账
21. **T07-L3** — 建立一个可查询的小世界
22. **T06-L3** — 观察一次服务失败
23. **T10-L1** — 安全的基础积木
24. **T09-L1** — 机器“学习”了什么

SQLite 订单查询和响应丢失重试均为完整示例，不是作业。每课关联有日期的当代产业、社会或AI证据。

## 本地浏览与维护

Python 3.9 及以上版本即可，不依赖第三方包。

```sh
python3 scripts/check_content.py
python3 scripts/check_curriculum.py
python3 scripts/check_visuals.py
python3 -m unittest discover -s examples/bill-analyzer -v
python3 scripts/build.py
python3 -m http.server 8000 --directory docs
```

打开 `http://localhost:8000/`。GitHub Pages 从 `main` 分支的 `/docs` 发布。
GitHub Actions 在提交和 PR 时检查内容、示例与生成文件一致性。
禁用 JavaScript 仍可阅读完整课程并切换语言；脚本只增强搜索和章节定位。

GPT 生成主图位于 `visual-assets/`，其中 `prompts/` 保留实际提示词，每张图另有来源与校对记录。
正文源文件位于 `content/lessons/`，图解源数据由同一文件中的 `diagram` 对象保存，
SVG 由 `scripts/build.py` 渲染，成品在 `docs/diagrams/`。`examples/` 保存完整示例，
`radar/` 保存有日期的 AI 观察，`curriculum/` 保存长期课程地图。

## 编辑与更新状态

v0.2.0 两期图文版（2026-12-06）由 AI 辅助制作，已检查双语结构、来源、内部链接和程序行为；尚未经过
独立专家同行审阅或读者试学。欢迎纠错与独立复现。第一期资料核对日为2026-12-02，第二期与时代信息为2026-12-06；
核对日不代表来源发布日期。

长期地图为 12 个方向、6 种深度、72 个单元。后续围绕消息、购物、照片和知识助手
逐步加深。大学课程用于核对覆盖面与依赖关系，正文、图解与编排原创。

参见[维护机制](MAINTENANCE.md)、[贡献指南](CONTRIBUTING.md)与[变更记录](CHANGELOG.md)。
当前版本没有无人值守的新闻抓取或自动事实改写任务。

## 开源许可

原创正文与图解采用 [CC BY 4.0](LICENSE-CONTENT)，代码采用 [MIT](LICENSE-CODE)。
生成 HTML/SVG 中的教学文字与图解属于内容许可，生成器和界面实现属于代码许可。
第三方来源保留其原有条款，参见[第三方说明](THIRD_PARTY_NOTICES.md)。

## 原始需求和长期规则

[PROJECT_BRIEF.md](PROJECT_BRIEF.md) 保存最初需求与后续已确认要求，`curriculum/original-blueprint.json` 保存完整原规划，`curriculum/plan.json` 保存72单元和前置关系，`curriculum/seasons.json` 保存各期分配。[AGENTS.md](AGENTS.md)、[编辑规范](EDITORIAL.md)与常驻规则要求后续所有期次承接原规划，同时连接通用基础、生活工作、当下社会、产业和AI动态。
