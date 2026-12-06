# Teaching posters / 图文信息图

The PNG images in `en/` and `zh/` are the primary teaching materials for the
visual edition. They were made with the built-in GPT image-generation tool,
including text-localization and targeted correction edits. They are not
screenshots of HTML or programmatically assembled SVG replacements.

`en/` 与 `zh/` 中的 PNG 是图文版课程的主要教学材料，使用内置 GPT 作图功能制作，
包括中英文图中文字本地化和定点修正。它们不是网页截图，也不是用代码拼装后冒充的生成图。

## Files

- `NN-language.json`: selected output path, prompt path, generation mode/date and review notes.
- `prompts/NN-language.txt`: the generation or final localization prompt.
- `en/NN.png`, `zh/NN.png`: final selected images, kept at generated resolution.

For a revision, read the relevant lesson JSON and prompt, inspect the current
image, then request a focused built-in edit. Recheck numbers, arrow directions,
identifiers, technical boundaries and both languages. Record material corrections
in the image metadata. Do not silently regenerate a correct diagram just for
cosmetic variation.

修订时先读对应课程源文件和提示词、查看当前图片，再用内置图像编辑进行定点修改。
重点核对数值、箭头、标识符、技术边界和双语含义。图解是简化的教学模型，不是
物理距离、内存地址、实际网络延迟或生产系统结构的精确测量。

The supplementary text remains in `content/lessons/`. Editable SVG mechanism
maps are retained under generated `docs/diagrams/` as an additional explanatory
resource, while the poster is the default visual reading surface.

This edition has AI-assisted editorial checks. It does not claim independent
expert peer review or a formal learner study. Original project content is shared
under the content license; source references retain their own terms.
