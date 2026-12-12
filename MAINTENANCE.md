# Maintenance / 维护机制

## Reading tools

Keep curriculum/paths.json, curriculum/search-aliases.json and curriculum/math-terms.json in sync with lesson IDs and section anchors. Order bilingual glossary pairs consistently. Check route sequences, optional background links and estimated times. Search data is generated from both editions. Avoid introducing personal data or analytics into the reader.

For a new or replaced poster, update its revision and provenance, run `python3 scripts/build.py`, then `python3 scripts/update_previews.py` with cwebp available. Inspect changed previews against their originals. Run the build again, then `python3 scripts/check_reading.py` and `python3 scripts/build.py --check`. CI checks the tracked WebP and PNG hashes without an image encoder. Test narrow screens, zoom, switching languages mid-example, bookmarks, disabled storage and script-free reading.

Dates use ISO 8601 calendar dates. Season 01 text sources were checked on
2026-12-02; seasons 02 and 03 sources and context were checked on 2026-12-06.
The v0.3.1 depth revision rechecks seasons 01/02; each lesson's `revised_at` and
source `checked` dates distinguish the content revision from the actual source checks.
Per-lesson records retain their actual verification dates rather than inheriting
a newer site-build date. The original visual release is dated 2026-12-06; later releases retain their actual dates below and in the per-lesson records.

- Foundations: season 01 review by 2027-06-02; seasons 02/03 by 2027-06-06,
  then every 6–12 months; fix known errors sooner.
- Code and browser examples: repeat checks quarterly or after relevant changes.
- AI notes: season 01 next review 2027-01-02; seasons 02/03 on 2027-01-06.
  Collect first-party evidence, explain what it changes, preserve publication
  dates and evidence limits, and keep each season's archive separately readable.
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

Before producing a later season, read `PROJECT_BRIEF.md`, `AGENTS.md`,
`EDITORIAL.md` and the original curriculum. Review information depth as well as
readability: the material must retain the mechanisms, assumptions, causal steps,
worked values, necessary terms, counterexamples and tradeoffs. Dated industry
signals supplement this stable account rather than replacing it with news.

This release has CI on repository changes. It does not contain a scheduled news
monitor or promise unattended factual updates. Independent technical and learner
review remain open contribution opportunities.

Season 06 (0.6.0) source checks: 2026-12-07. Dated current evidence is retained in `radar/2026-12-07-season6.json` with next review 2027-01-07. New durable explanations are due for foundation review by 2027-06-07, or earlier after a known error. Release review scope is recorded under `reviews/season-06-2026-12-07/`.

Season 07 (0.7.0) source checks: 2026-12-07. Dated current evidence is retained in `radar/2026-12-07-season7.json` with next review 2027-01-07. New durable explanations are due for foundation review by 2027-06-07, or earlier after a known error. Release review scope is recorded under `reviews/season-07-2026-12-07/`.

Season 08 (0.8.0) source checks: 2026-12-07. Dated current evidence is retained in `radar/2026-12-07-season8.json` with next review 2027-01-07. New durable explanations are due for foundation review by 2027-06-07, or earlier after a known error. Release review scope is recorded under `reviews/season-08-2026-12-07/`.

Season 09 (0.9.0) source checks: 2026-12-08. Dated current evidence is retained in `radar/2026-12-08-season9.json` with next review 2027-01-08. New durable explanations are due for foundation review by 2027-06-08, or earlier after a known error. Release review scope is recorded under `reviews/season-09-2026-12-08/`.

Season 10 (published with 0.13.0) source checks: 2026-12-10. Dated evidence: `radar/2026-12-10-season10.json`; current-context review due 2027-01-10; durable explanations due for review 2027-06-11, or sooner after a known error. Review scope: `reviews/season-10-2026-12-11/`.

Season 11 (published with 0.13.0) source checks: 2026-12-10. Dated evidence: `radar/2026-12-10-season11.json`; current-context review due 2027-01-10; durable explanations due for review 2027-06-11, or sooner after a known error. Review scope: `reviews/season-11-2026-12-11/`.

Season 12 (published with 0.13.0) source checks: 2026-12-11. Dated evidence: `radar/2026-12-11-season12.json`; current-context review due 2027-01-11; durable explanations due for review 2027-06-11, or sooner after a known error. Review scope: `reviews/season-12-2026-12-11/`.

Season 13 (published with 0.13.0) source checks: 2026-12-11. Dated evidence: `radar/2026-12-11-season13.json`; current-context review due 2027-01-11; durable explanations due for review 2027-06-11, or sooner after a known error. Review scope: `reviews/season-13-2026-12-11/`.

Season 14 (published with 0.15.0) source checks: 2026-12-11. Dated evidence: `radar/2026-12-11-season14.json`; current-context review due 2027-01-11; durable explanations due 2027-06-11, or sooner after a known error. Review scope: `reviews/season-14-2026-12-11/`.

Season 15 (published with 0.15.0) source checks: 2026-12-11. Dated evidence: `radar/2026-12-11-season15.json`; current-context review due 2027-01-11; durable explanations due 2027-06-11, or sooner after a known error. Review scope: `reviews/season-15-2026-12-11/`.

Seasons 14–15 publication crossed Shanghai midnight: released 2026-12-12 with source observations retained at 2026-12-11. Final verification is in `reviews/season-14-2026-12-12/` and `reviews/season-15-2026-12-12/`; prior-day author and initial-check records remain archived.

Season 16 (published with 0.17.0) source checks: 2026-12-12. Dated evidence: `radar/2026-12-12-season16.json`; current-context review due 2027-01-12; durable explanations due 2027-06-12, or sooner after a known error. Review scope: `reviews/season-16-2026-12-12/`.

Season 17 (published with 0.17.0) source checks: 2026-12-12. Dated evidence: `radar/2026-12-12-season17.json`; current-context review due 2027-01-12; durable explanations due 2027-06-12, or sooner after a known error. Review scope: `reviews/season-17-2026-12-12/`.

## M01–M08 · 配套数学图解

The original blueprint defines eight optional math cards. Keep the core unit links in
`curriculum/plan.json` and the supplementary lesson links in `curriculum/math.json`.
The 2026-12-12 edition is due for review by 2027-03-12. Recheck changing provider
documentation and technical standards against the dated records in `content/math/`.
Run `python3 scripts/check_math.py`, inspect both language editions, then rebuild
and check the site. Preserve prior prompts and any reference images used for edits.

数学图解单独统计。每次更新都要复核原始来源的版本、日期和适用范围，检查图文中的
公式、计量单位、方向、取整和假设，并保留图像生成记录。原有课程资料的核对日期
保持独立，不能用新版本的发布日期替代。
