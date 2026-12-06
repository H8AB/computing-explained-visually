# Maintenance / 维护机制

Dates use ISO 8601 calendar dates. The text-source verification date is 2026-12-02; the visual edition is dated 2026-12-06.

- Foundations: review by 2027-06-02, then every 6–12 months; fix known errors sooner.
- Code and browser examples: repeat checks quarterly or after relevant changes.
- AI notes: next review 2027-01-02; collect first-party evidence, explain what it
  changes, and preserve the original publication date.
- Industry data: preserve the data coverage period, units, geography, definitions
  and source version. Do not equate a report's publication year with measurement.

每次更新区分事件日、发布日、核对日与数据覆盖期。厂商声明、独立评估与本项目
复现分别标注。过期内容应标为待复核，失效案例保留历史说明并给替代入口。

## Update workflow

1. Record the first-party source, event/publication dates and evidence limits.
2. Identify affected lesson IDs. Create an Issue stating the changed claim.
3. Update both languages, poster prompts and selected images, supplementary diagram data, examples and source metadata in a PR. Inspect text and arrows in every regenerated poster.
4. Rebuild, verify and record the actual scope of review in `CHANGELOG.md`.
5. Publish source and generated pages together. Never auto-publish unreviewed
   rewritten factual claims.

This release has CI on repository changes. It does not contain a scheduled news
monitor or promise unattended factual updates. Independent technical and learner
review remain open contribution opportunities.
