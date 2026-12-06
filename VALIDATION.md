# Release validation / 发布检查

## v0.3.1 · Seasons 01/02 depth revision · 2026-12-06

- Reviewed and substantively expanded all 24 first/second-season lessons in both
  languages against the original knowledge scope. Records cover each actual gap,
  changed mechanism/trace, assumptions, counterexample/tradeoff and source checks.
- Inspected all 48 first/second-season posters; revised 11 selected images:
  04/05/10/11/17 in both languages and 20 in English. Kept original artwork in Git
  history, original and correction prompts, and per-image review provenance.
- Corrected misleading compression of concepts, including rules/learning/generation,
  representation/logic/compression, threat modeling/privacy, recursive return state,
  shared mutable objects, HTTPS transport paths and conditional index usefulness.
- SQLite now imports a real CSV fixture with whitespace normalization, explicit
  date/integer/reference checks, conflicting-fact/duplicate rejection and whole-file
  rollback. It rejects an active caller transaction. Report totals remain Ana USD55.00,
  Bo USD12.00 and total USD67.00. Eight maintainer checks passed.
- HTTP example now includes actual post-commit response delay/client timeout and
  monotonic timing. Configured 0.15s server delay and 0.03s client timeout are separated
  from observed elapsed time. Both disconnect and timeout modes preserve the bounded
  in-memory idempotency example. Four maintainer checks passed.
- All 22 Python maintainer tests and six existing geometry/state assertions passed.
- 85 HTML pages, 72 poster-led lesson routes and 2458 local references/assets/anchors
  checked. All 36 lessons now connect to dated contemporary evidence; the first
  season's earlier evidence remains archived separately.
- Chrome checks passed for ordinary and JavaScript-disabled reading, same-lesson
  and open-section language switching, zoom, closed supplemental text and 390px
  layouts. No runtime errors. Generated output matches a fresh build.
- The original 36/72 publication map and all prerequisite mappings remain intact.
  Season 03 lesson sources and its 24 poster hashes are unchanged.
- Review checks verify scope and provenance, not editorial truth by metadata alone.
  Technical reading and visual cross-checks were AI-assisted; no independent human
  expert review, learner study or formal accessibility/security audit is claimed.

前两期 24 课均补入实质机制、完整推演、条件、反例与工程取舍。11 张主图修订与
两套完整示例增强随源码发布；逐课发现与修改见 `reviews/depth-2026-12-06/`。

## v0.3.0 · Season 03 · 2026-12-06

- 36 cumulative bilingual lesson sources; 36/72 original units published.
  Exact original unit IDs, titles, prerequisites and publication-map status checked.
- 72 final GPT-generated PNG posters, all 1024×1536. The previously published
  48 poster hashes are unchanged. Prompts, corrections and review metadata retained.
- 85 static HTML pages, 72 lesson routes and 2302 local references/assets/anchors checked.
- All 12 new lessons link to six dated first-party industry/AI/accessibility notes,
  with publication and verification dates, evidence limits and explicit course inference.
  Each season displays its own archived contemporary evidence.
- Chrome checks passed for every lesson route: poster first, supporting text closed,
  original unit labels, working prerequisite links, same-lesson/open-section language
  switching, zoom/Escape, 390px layout and JavaScript-disabled reading. No runtime errors.
- The optional triangle viewer passed geometry/state, keyboard Enter/Space,
  language/state retention, reduced motion, play/pause/end and narrow-layout checks.
  Its explicit inclusive center rule yields cells (2,2), (3,2), (2,3).
- The source-backed assistant passed four maintainer tests, including eight fixed
  bilingual cases, independent permission filtering, current-version selection,
  deletion and next-request permission/update effects. It runs offline, quotes
  synthetic source text and does not call an LLM. These cases do not estimate general accuracy.
- All 13 existing Python maintainer tests passed. The new assistant's four tests
  and six geometry/state assertions passed; the clean-source build matches `docs/`.
- AI-assisted source reading, bilingual review and cross-reading covered mechanism
  depth, assumptions, causal steps, worked values, exceptions and tradeoffs.
  Corrected half-adder wiring, cache-hit arrows, sampled-cell placement, ray direction,
  gradient wording, source IDs and generated text artifacts before release.
- Original brief, full 72-unit plan and all-season rules retained, including the new
  requirement for substantial information without excessive simplification.
- No independent human expert peer review, learner study or formal accessibility
  audit is claimed. Earlier validation remains below and in the release history.

第三期新增 12 个原规划单元、24 张双语 GPT 图解，累计 36 课、72 张主图。
通过分层解释保留关键机制、条件、因果过程、数值、例外与工程取舍；最新一手资料
与基础知识分别记录日期和证据边界。图形为主要学习内容，详细文字和代码默认折叠。

## Previous release / 前一版本

v0.2.0 · Season02 · 2026-12-06

- 24 cumulative lesson sources, each with aligned English and Chinese structures.
- 24 of72 original units published; exact new titles, unit IDs and prerequisites checked.
- 48 final GPT-generated PNG posters, all1024×1536; all24 season-one PNG hashes unchanged.
- Selected images, exact prompt/correction histories, metadata and SHA-256 inventory saved.
- 58 static HTML pages, including48 lesson routes, four season galleries and two curriculum maps.
- 1593 local links/assets/anchors checked.
- Every lesson remains image-led; detailed explanations, code, terms and sources are closed by default.
- Every new lesson links to dated society/industry/AI context, with publication date, verification date,
  source identity, evidence limits and explicit course inference.
- The curriculum pages show all72 units and24 working published-unit links.
- Chrome checks passed for48 lesson routes, bilingual switching and open-section retention, image zoom,
  390px mobile layout, and JavaScript-disabled reading/navigation. No page runtime errors.
- SQLite report: AnaUSD55.00, BoUSD12.00, totalUSD67.00; historical prices, foreign keys, integer-cent
  constraints and transactional rollback verified in four maintainer checks.
- Retry service: committed order followed by deliberately lost response, same-key retryHTTP200/order-1,
  one creation, input-mismatch409 and invalid-input protection verified in three maintainer checks.
- Existing bill-analyzer checks remain in CI, alongside content, original-plan, visual and fresh-build checks.
- New artwork received AI-assisted visual/cross-reading checks, including search counts, FIFO direction,
  Git parent pointers, DNS/path distinctions, transaction totals and training/test separation.
- Original brief, complete planning archive and permanent all-season editorial policy retained.
- No claim of independent human expert peer review, a learner study or formal accessibility audit.

第二期沿原规划发布12个单元，两期累计24课。基础知识与当下社会、产业和AI动态的
结合要求已写入AGENTS.md、PROJECT_BRIEF.md、EDITORIAL.md和常驻规则，适用于所有后续期次。
