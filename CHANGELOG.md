# Changelog

## 1.0.0 (2026-12-05)

The first public release. It builds on the first internal version and adds what came out of using it on real reports.

### Languages

- Reports are written in the user's language. `locales/<code>/strings.json` holds the fixed labels, page script text, chart and period text, number, date and currency formats, the role table, and the checker's vocabulary and writing rules; `locales/<code>/glossary.md` holds the glossary. Korean, English, French, German, Japanese and Brazilian Portuguese (`pt-BR`, region folders are supported) are included; other languages get English labels with their own `<html lang>`.
- `scripts/l10n.py` formats numbers per language (13.6% / 13,6 % / 1.234,5) and reads them back to one plain form, so `scripts/check` runs the same arithmetic checks in every language. Writing rules apply per language: Korean keeps its polite-ending and particle rules; English, French, German, Japanese and Brazilian Portuguese have their own banned words, adverb lists, sentence-length limits and gloss patterns.
- `fill.py --lang <code>` (or a `.<code>.` file name) sets `<html lang>` and the page strings; `fill.py --skeleton --lang <code>` prints the body skeleton with the labels of that language.
- The template picks a font stack per language (Korean, Japanese, Chinese, Latin), keeps whole words for Korean, uses strict line breaking for Japanese and Chinese (with phrase-aware wrapping for Japanese, and sentences split on 。 for the length rule) and hyphenation for French and German. Signed ranges read "−8.8 to −5.9" instead of two dashes.
- Examples come in several languages: the one-year store report in Korean, English, French, German, Japanese and Brazilian Portuguese, the A/B test and the weekly OKR review in Korean and English. All docs, comments, help and checker messages are in English.

### The first screen

- The first screen is defined as the verdict, the three key number cards, and the recommendation sentence. On a 1440x900 window they fit in the first 810px. The rest of the decision panel (reasons, threshold, next actions) follows right below. `__reportCheck()` reports `fitsFirstScreen` by that rule and keeps the whole panel's bottom as a reference value.
- Spacing follows six tokens, multiples of 4px. Cards keep 16px between them and 12px between blocks inside. `__reportCheck()` reports gaps that are too tight.

### Color

- Series and status colors share one lightness step in OKLCH, so no series stands out by accident and both themes keep the same contrast.
- Emphasis goes to the verdict band alone. A selected role chip uses a light tint, a dark border, a check mark, and bold text rather than a solid fill.

### Content

- Shorter text no longer means less content. Analysis, data, sources, interpretation, metrics, measurement conditions, and actions all stay; long explanations move into collapsible panels or the appendix.
- Terms are underlined once per section with a tooltip, and a collapsible glossary at the end lists only the terms the report uses.

### Perspectives and periods

- Metrics are read from five perspectives: acquisition and cost, experience and behavior, business and strategy, experiment and trust, and segments. A table at the end says which perspectives the report covered and what data each missing one would need, per role.
- With daily data, `scripts/stats.py period` finds the smallest unit and regroups into week, month, quarter, and year. It compares like with like, computes DoD to YoY, a 7-day moving average, and a day-of-week index, and marks unfinished periods. Charts get a tab per unit.

### Charts

- New chart kinds: a line with its interval band, a year-over-year overlay, a dumbbell for two values per row, and a slope chart for two periods.
- Labels at the left and right edges of a chart stay inside it on a 390px screen.

### Role chips

- Readers can filter the report by role: executive, marketing, product, and strategy up front, and five more (finance, data, UX, engineering, CS and operations) under one toggle. Each chip shows how many blocks it keeps, and a chip with none is dimmed with a tooltip that points to the gaps section.
- Several roles combine as a union, and "All" is exclusive. The choice stays in the URL (`#roles=...`). Hidden blocks are collapsed, never removed, and a link into a collapsed block opens it.
- A status line always says which roles are on and how many blocks are hidden, on screen, for a shared link, and in print.
- Role chips and section links sit on a sticky two-row bar under the header. Each row scrolls sideways when it overflows, by drag, wheel, swipe, keyboard, or arrow buttons, with fades at the edges. The current section is marked as you scroll. Scrolling down collapses the chip row, and scrolling up or focusing the bar expands it.

### Gathering the data

- Step 0 runs before every report. The skill first looks for data within reach without asking: attachments, data files in the working folder, connectors (MCP servers, including deferred tools), signed-in command-line tools such as `bq` and `psql`, context sources (issue trackers, chat, release notes) and the ledger. It then asks one round of questions (decision, period, sources to pull, grouped by kind) and pulls the chosen sources read-only, aggregated at the source, with the comparison period and one before it. Each pull is recorded in the "Sources" section of the data table. A source that needs sign-in is reported and skipped. `references/sources.md` holds the procedure.

### Checks

- `scripts/check` checks role tags and period tabs. `scripts/selftest.py` covers chips, the bar, periods, and the new charts.
- Step 8 adds an independent review. `scripts/review.py brief` gives a second analyst the verdict, reasons, threshold, key numbers, conditions and data table, but not the traps or the metric readings, so it finds its own alternative explanations. The reviewer follows `references/review.md`: recount, decision rule, up to five alternative explanations, the strongest case for the opposite verdict. `review.py done` passes only when every finding is fixed or rebutted with evidence. The ledger records the report after the review.
- `scripts/ledger.py` keeps one decision ledger for every project that uses the skill (in the per-user data folder of the OS: `%APPDATA%` on Windows, `~/Library/Application Support` on macOS, `$XDG_DATA_HOME` or `~/.local/share` on Linux; one append-only file per project with a name valid on every OS; `$MDR_HOME` or `--home` moves it). The project comes from the report folder's git remote, read from `.git/config`, or from a name given once with `--project`, which sticks to that folder. Each built report is recorded with its verdict, threshold and review date; later reports list decisions past review (`due`, `due --all`), record what really happened, and take that project's A/B success rate from its own outcomes. `projects` shows every project at a glance, `rename` fixes a name, and `import` moves an old per-folder ledger in.
- `stats.py fpr` gives the false positive risk of a significant win from the team's past success rate, or the published range marked assumed (X61). A risk of 20% or more, or a surprising lift, caps an A/B verdict at `warn` until a rerun or holdout. Step 1 now records whether the decision rule was set before the data; a rule set after it counts as assumed.
- `__reportCheck()` also reports headings hidden under the sticky bar after a jump, dead links, bar rows that overflow without scrolling, and items the keyboard cannot reach.
- New principles cover time-series decomposition, same-period baselines, moving averages, and revenue growth accounting (data), contribution margin, sensitivity analysis, payback period, and refund liabilities (strategy), and color systems, mode errors, and faceted filters (UI).

### Sources

- The knowledge files hold 409 principles. Every source is a paper, an official doc or standard, or a free public post, with a URL or DOI, an access date, and short phrases you can find on that page. Books are not used.
- Principles whose only support was a book were moved to a public source when one backed the same claim, and dropped otherwise. Numbers are kept, so some are skipped.
- `scripts/verify_sources.py` checks the URL or DOI form, the access date, and the check phrases. It no longer reads a local database.
- New sources fill earlier gaps: geo experiment design (M45), six-page narrative memos (W65), dual axes (U75), tabular figures (U76) and rage clicks (U77). Other additions cover false positive risk (X61), the cumulative impact of winning experiments (X62), comparing significance across segments (X63), checking that a change shows up in its own metrics (X64), an experiment archive (D46), and six-month retention baselines by business type (V54). Smart Brevity stays a gap because the only public description is a product page.
