# Release validation / 发布检查

## v0.4.1 · Titles and language across all seasons · 2026-12-07

- Read all 48 complete bilingual lesson editions, captions, examples, glossary and
  source notes, and individually inspected all 96 current/final posters. The exact
  per-lesson findings and revised/retained artwork decisions are recorded under
  `reviews/title-language-2026-12-06/`. Revised 94 posters with built-in image_gen;
  retained lesson 30 in both languages after inspection. Every final PNG is 1024×1536.
- Main titles directly name the computing topic, including “程序正确性证明” and
  “有限状态机”. Page titles, galleries, navigation and published curriculum links
  use the same names. Original unit identities, URLs, scope and prerequisites remain.
- Replaced invented everyday monetary labels with familiar units and explicit
  teaching assumptions: vending items cost 2 yuan, deposits add 1 yuan; the software/AI
  ledger uses illustrative yuan. All state transitions, balances and conditions
  were cross-checked. Corrected the ledger blurb: equal workload keeps the modeled
  cost unchanged while charging rules change revenue and the remaining balance.
- Natural Chinese/English edits preserve substantial mechanisms, concrete traces,
  exceptions and tradeoffs. Chinese source explanations are localized; original
  publication titles and actual verification dates stay traceable. The local
  assistant’s actual Chinese refusal and fictional client-photo question now match
  the course text, training/held-out data, poster and permission checks.
- 48/72 original-unit mapping, 48 title/language review records, 96 poster hashes,
  exact prompt paths, source shape and content checks passed. All 58 existing Python
  maintainer tests, actual recorded example outputs and six browser-model checks
  passed. Local Python 3.9.6; CI checks Python 3.12.
- 111 HTML pages, 96 poster-led language routes and 3,238 local references/assets/anchors
  checked. Chrome checks passed for exact displayed titles, closed supplements,
  section-preserving language choice, zoom, 390px mobile layouts, no-JS reading,
  search announcements, local continuation and blocked-storage fallback. No runtime errors.
- Permanent direct-title, natural-language, familiar-unit and whole-project review
  rules are saved in AGENTS.md, EDITORIAL.md, PROJECT_BRIEF.md and the course rule.
  This is AI-assisted editorial and technical review; no independent expert or
  learner validation is claimed.

## v0.4.0 · Season 04 and reading experience · 2026-12-06

- 48 cumulative bilingual lesson sources, 48/72 original units, exact prerequisite
  mapping and all 12 new units' knowledge scope checked. Each new lesson develops
  a mechanism, concrete trace, assumptions and meaningful counterexample/tradeoff.
- Added 24 GPT-generated bilingual posters at 1024×1536, with exact prompts,
  correction history and individual visual checks. Revised both lesson06 posters
  to integrate AI candidate code and independently specified boundary checks.
- Contemporary AI/industry situations appear inside the new teaching artwork;
  primary evidence, publication/verification/review dates and limits remain in
  closed supporting notes. Removed detached contemporary-connection text cards.
- Original selected images and earlier lesson sources were retained except the
  authorized lesson06 revision; historical depth-review records remain preserved.
- Six new complete examples reproduce actual recorded output: finite automaton,
  directed routes, CPU/cache, scheduling/queue, service release and security controls.
  Their 36 maintainer tests passed. The 22 existing Python tests and six browser-model
  geometry/state assertions also passed. Python checks ran locally on 3.9.6; CI uses 3.12.
- Graph validation includes 6,561 independent small-graph distance checks and 576
  unit-weight comparisons; finite enumeration is not presented as a universal proof.
  Service checks include real loopback HTTP and execution of a copied bundle in a
  fresh location. Security checks include object/action denial and actual byte restore.
- 111 generated HTML pages, 96 poster-led lesson routes and 3,238 local links,
  asset references and anchors checked. Chrome: English/Chinese, closed supplements,
  section-preserving language switching, zoom, 390px layouts and no-JS reading passed.
- Familiar-story and beginner entry points, browser-local reading continuation,
  search result announcements and blocked-storage fallback checked. Mobile header
  and entry copy are compact; prerequisites are available on demand. Only three
  gallery images request eager loading, rather than three in every season.
- Editorial review is AI-assisted. No independent expert peer review, learner
  study, formal accessibility audit or production security certification is claimed.

第四期新增 12 个原规划单元、24 张双语 GPT 主图及六套完整示例，累计 48 课。
图中直接联系当代 AI 与产业情境，详细证据仍可展开阅读；全站同步改进入口、
阅读续接和移动端体验。原始需求、完整规划和长期编辑规则持续保留。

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
