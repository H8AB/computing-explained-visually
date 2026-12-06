# Contributing / 贡献指南

Corrections, clearer diagrams, source updates, translations and reproducibility
reports are welcome. Open an Issue describing the lesson ID, language, exact
passage, proposed change and supporting source. Do not include personal data.

欢迎纠错、改图、补充来源和改善翻译。Issue 请写明课程编号、语言、具体段落、
修改建议与依据，不要附带个人敏感数据。

## Editing

- Edit `content/lessons/NN.json`, keeping `zh` and `en` structurally aligned.
- Each lesson is an image-led, integrated text-and-illustration poster, with long-form supporting text in a closed supplement. This edition
  intentionally has no quizzes, assignments, or exercise requirements.
- Explain assumptions, distinguish facts from analogies, and prefer primary sources.
- Preserve Unicode code points vs encoding, authentication vs authorization,
  training vs inference, and sample behavior vs universal claims.
- Use the built-in GPT image-generation tool for poster changes; retain the selected image, exact prompt and review notes under `visual-assets/`. Check wording, numbers and arrow directions visually.
- Keep diagram labels short. Data-driven SVG source is in `scripts/build.py` plus
  each lesson's `diagram` object; generated SVG is in `docs/diagrams/`.
- Disclose substantial AI assistance. All facts, translations and outputs still
  need checking. Do not claim independent expert review unless it happened.

## Checking and rebuilding

Python 3.9+ is sufficient; no packages or API keys are needed.

```sh
python3 scripts/check_content.py
python3 scripts/check_curriculum.py
python3 scripts/check_visuals.py
python3 -m unittest discover -s examples/bill-analyzer -v
python3 scripts/build.py
python3 scripts/build.py --check
python3 -m http.server 8000 --directory docs
```

Check both languages and the same-lesson language switch. Commit source and
generated `docs/` together. CI checks the example and generated-file consistency.

## Review and conduct

Be specific, patient and evidence-based. Challenge explanations and claims rather
than people. Maintainers may remove harassment, spam, private data or unrelated
promotion. Bilingual editing, technical review and first-time-reader feedback are
distinct contributions; record which actually occurred.

Original content and diagrams are CC BY 4.0; source code is MIT. By contributing,
you agree to license your original contribution under the applicable project
license. Mark and clear any third-party material separately.

Before a new season, read PROJECT_BRIEF.md, AGENTS.md and EDITORIAL.md. Preserve the original72-unit map and record the source/date/limits and lesson connections of contemporary society/industry/AI context. The requirement applies to every future season.
