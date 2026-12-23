# no-cap-metrics

**English** | [한국어](docs/readme_ko.md)

**Bring the metrics. Leave with the decision.** No cap: every number is recomputed, every rate carries its denominator, and you get one verdict you can act on.

A Claude Code skill that turns metric data (dashboard captures, CSV, SQL results, OKR status) into **a decision**: a short answer in chat, a one-page brief, or a full HTML report, whichever the question needs. It recomputes every number, then writes a verdict, a recommendation, and next actions that a team can act on.

Most readers open the report, read the first screen, and close it. So the first screen holds the verdict, three key numbers, and the recommendation. Calculations, definitions, and evidence sit below it or in collapsible panels.

![First screen of a report: the verdict under a small masthead, a ruled row of three key numbers with intervals and confidence, the decision panel with the recommendation and five next actions](docs/images/en/first-screen.png)

The report is written in the user's language. Fixed labels, writing checks, and number, date and currency formats follow that language (`locales/<code>/`).

Example reports (synthetic data). The same data and analysis in each language:

| Report | What it shows | English | 한국어 | Français | Deutsch | 日本語 | Português |
|---|---|---|---|---|---|---|---|
| Online store, one year of daily data | period tabs, year-over-year, device mix shift, holdout-measured incremental ROAS, all five perspectives and nine roles | [en](examples/2026-12-05-sample-commerce-year.en.html) | [ko](examples/2026-12-05-sample-commerce-year.ko.html) | [fr](examples/2026-12-05-sample-commerce-year.fr.html) | [de](examples/2026-12-05-sample-commerce-year.de.html) | [ja](examples/2026-12-05-sample-commerce-year.ja.html) | [pt-BR](examples/2026-12-05-sample-commerce-year.pt-BR.html) |
| Checkout A/B test | sample ratio mismatch, so the verdict is on hold; a guardrail metric that got worse | [en](examples/2026-12-04-sample-checkout-ab.en.html) | [ko](examples/2026-12-04-sample-checkout-ab.ko.html) | | | | |
| Weekly OKR review | a 0/40 cohort and its upper bound, a sign-up rate that jumped, WAU lifted by new users, and its [independent review](examples/2026-12-04-sample-weekly-okr.en.review.md) | [en](examples/2026-12-04-sample-weekly-okr.en.html) | [ko](examples/2026-12-04-sample-weekly-okr.ko.html) | | | | |

## Quick start

```bash
npx skills add chordpli/no-cap-metrics -g -a claude-code
```

As a Claude Code plugin:

```text
/plugin install no-cap-metrics --marketplace chordpli/no-cap-metrics
```

Or clone it yourself:

```bash
git clone https://github.com/chordpli/no-cap-metrics.git ~/.claude/skills/no-cap-metrics
```

`-g` installs it at user level, for every project. Leave it out to install into the current project only. Restart Claude Code after installing.

Then ask in plain words and attach the data, or attach nothing.
Recurring metrics are judged the way metric reviews are run: a signal only when a value leaves its own natural process limits, and a bullet graph against the target, so routine weekly noise is not read as news. Before anything else, the skill reads what the service or attempt is for: a PRD, strategy report, service deck, repo or product page you attach or link. It writes the goal and the metric that judges it, marked as set before the data, direction only, or assumed; only a goal set as a number beforehand allows a "go". Then it looks for data already within reach: files in the folder, connected tools (MCP servers such as analytics, warehouses, sheets, ad platforms, issue trackers) and signed-in command-line tools. It asks once which decision, period and sources to use, then pulls them read-only and aggregated, and lists each pull in the data table.

```text
Analyze these metrics and tell me what to do
```

The same skill answers requests like these.

```text
Review this A/B test
Write a weekly metrics report from this CSV
Conversion went up. Is this lift real?
Should we spend more on ads?
Read this retention cohort table for me
이 지표 분석해 줘
Analyse ces indicateurs et dis-moi quoi faire
Analysiere diese Kennzahlen und sag mir, was zu tun ist
この指標を分析して、何をすべきか教えて
Analise estas métricas e diga o que fazer
```

You can also call it directly with `/no-cap-metrics`. The report is written in the language you ask for; if you name none, in the language of your request.

### Languages

| Code | Language | Status |
|---|---|---|
| `en` | English | full: labels, number format, glossary, roles, writing checks; default for unknown languages |
| `ko` | Korean | full, plus Korean-only rules (polite 해요체 endings, particle line-break glue) |
| `fr` | French | full |
| `de` | German | full |
| `ja` | Japanese | full, with Japanese line breaking (strict kinsoku, phrase-aware wrapping, Japanese font stack) |
| `pt-BR` | Portuguese (Brazil) | full |

The extra languages follow two public measures of AI use:
- AI use as a share of the working-age population ([Microsoft AI Diffusion Report 2026 Q1](https://www.microsoft.com/en-us/research/wp-content/uploads/2026/05/Microsoft-AI-Diffusion-Report-2026-Q1.pdf)): France (47.8%), Belgium, Switzerland, Canada rank in the top 15, Austria and Germany in the top 25, so French and German. The [Anthropic AI Usage Index](https://www.anthropic.com/research/how-australia-uses-claude) per-capita ranking also has Luxembourg and Switzerland near the top.
- Total Claude use ([Anthropic Economic Index, September 2025](https://www.anthropic.com/research/anthropic-economic-index-september-2025-report)): after the United States and India, Brazil has 3.7% of all use, and Japan is among the top countries in the report's chart, so Brazilian Portuguese and Japanese.

Any other language gets English labels with its own `<html lang>`, and the report text is in that language. To add one, copy `locales/en/` to `locales/<code>/` (a region such as `pt-BR` gets its own folder) and translate `strings.json`, `glossary.md` and `style.md`.

## What you get

### An answer the size of the question

| You ask | You get |
|---|---|
| "Is this lift real?" with two numbers | A few sentences in chat with the interval and what would settle it. No file |
| One decision: raise a budget, ship a variant | A brief: the first screen and the one or two charts that decide it. Definitions and caveats are closed to one line each, and a diagnosis is added when the cause is open |
| A review with several goals, segments or teams | The full report below |

### A verdict on the first screen

- **One verdict line** with a badge: go, conditional, stop, or hold.
- **Three key numbers.** Each card shows the value, the change, the sample, and a confidence level in words, not by color alone.
- **The decision panel.** One recommendation, up to three reasons, the threshold that would change the decision, and up to five next actions with owner, due date, and done-when. When there is a real choice, a table compares the options, "no change" among them.
- On a 1440x900 window, the verdict, the three cards, and the recommendation fit in the first 810px.

### A reading for every chart

The evidence under the first screen falls into four groups: Performance, Diagnosis, Recommendations, and Methodology and caveats. On a wide screen they are a menu beside the text, with the state of each section next to its name; on a phone they are a row that scrolls.

- Every section opens with its claim, then a three-part reading before any chart: **what we see**, **so what** (a state and how certain it is), and **now what** (the next action it leads to, with owner and date). A chart never stands alone.
- Charts for each question: a scorecard, signals against each metric's own variation, progress to a dated target, a funnel (a trapezoid, with bars and a flow behind a switch), step conversion against the previous period, the last state of the people who left, small funnels and a step table per segment, the size of each step's opportunity, a cohort table, a campaign table, changes and their before and after, an experiment portfolio.
- **Calls wait for data.** Under 8 points there is no trend and no "on track". A rate on fewer than 30 is not judged. A change that overlaps another is not credited with an effect. Without ad spend no campaign is called for scaling up or cutting, and the report says what is missing.
- One metric keeps one name, one definition and one value per period: a metric dictionary in the report, checked across every chart.

### Numbers recomputed, not copied

- Every ratio carries its numerator and denominator, and every metric a 95% interval (Wilson for proportions).
- A count of zero is written with its rule-of-three upper bound, so "0 of 141" never reads as "0%".
- A/B tests are read in a fixed order: sample ratio mismatch, how early the test is being read, whether the lift lasted past its first days, the interval of the difference, the practical significance boundary, then guardrail metrics.
- Cost per result carries an interval too, and more budget is judged by what the last increase bought, not by the average cost.
- Before/after comparisons split a rate change into mix effect and rate effect, and say that the cause is not proven.
- `scripts/check` recomputes each ratio from its numerator and denominator and fails the report if they disagree.

### Period units

When the data is daily, the skill finds the smallest unit and regroups it into week, month, quarter, and year. Charts get a tab per unit, compare like with like (same days of the week, same days of the month), leave out an unfinished period, and overlay the same period last year.

![Period tabs on a chart: day, week, month, quarter, year, with the month view selected and the unfinished month left out](docs/images/en/period-tabs.png)

### Five perspectives and nine roles

Metrics are read from five perspectives: acquisition and cost, experience and behavior, business and strategy, experiment and trust, and segments. The report says which perspectives it covered and what data each missing one would need.

Readers can filter the report by role. The chips (executive, marketing, product, strategy, and five more under one toggle) show only the blocks a role reads. Verdict, key numbers, decision, and trust warnings stay visible. A status line always says which roles are on and how many blocks are collapsed. The URL keeps the choice (`#roles=marketing,pm`), and a link into a collapsed block opens it.

![The reader's bar under the decision: the contents row, the role chips with marketing and product selected, and the status line saying how many blocks are hidden](docs/images/en/role-chips.png)

### Readable for anyone on the team

- Industry-standard terms, each underlined once per section with a tooltip, and a collapsible glossary at the end (about 50 terms).
- Every claim cites a principle by number. The skill ships 420 principles. Sources are papers, official docs and standards, and free public posts, each with a URL or DOI. Books are not used.
- One light page in a calm blue and violet palette (from Design Seeds "Color Heaven"), a 390px phone layout, and print.

<img src="docs/images/en/mobile-390.png" alt="The first screen at 390px width" width="300">

## Requirements

- Claude Code
- Python 3.9 or later. The scripts use the standard library only.
- Optional: a browser tool (for example Playwright) to open the report and check it visually. The method is in `references/visual.md` section 9.

## Usage

The skill runs these for you. To run them yourself:

```bash
python3 -I scripts/stats.py ratio 0 141                  # ratio, interval, upper bound for zero
python3 -I scripts/stats.py diff 244 3050 408 2400        # difference of two ratios and its interval
python3 -I scripts/stats.py srm 5000 5200 --ratio 1:1     # A/B group size check
python3 -I scripts/stats.py peek 10 28 --p 0.02           # how much weaker p is when a test is read early
python3 -I scripts/stats.py cost 500000 40 --goal 9000    # cost per result with its interval, against a goal
python3 -I scripts/fill.py --skeleton --lang en > report.en.src.html   # body skeleton with English labels
python3 -I scripts/fill.py --skeleton --brief --lang en > brief.en.src.html   # the short form
python3 -I scripts/fill.py report.en.src.html --out report.en.html     # the .en. in the name sets the language
python3 -I scripts/check report.en.html --strict
```

`SKILL.md` is the source of the procedure and rules. `references/charts.md` lists every chart with its fields, `locales/<code>/style.md` holds the writing rules of one language, and `references/design.md` explains the template for people who change it. The `examples/` folder has the reports above, each with its body per language (`.<code>.src.html`), the built report (`.<code>.html`) and one data table (`.data.md`) shared by all languages.

## Scripts

| File | What it does |
|---|---|
| `scripts/review.py` | Independent review: a packet of conclusions and data for a second analyst with a senior analyst checklist (baseline, attribution, cost, power, provenance and more), a trace of the numbers back to the data table, and a check that every finding is resolved |
| `scripts/ledger.py` | Decision ledger for all your projects in the OS data folder (`%APPDATA%` on Windows, `~/Library/Application Support` on macOS, `~/.local/share` on Linux): past verdicts, thresholds and outcomes per project, decisions due for review, each project's A/B success rate, and an event log of deploys, features and campaigns with the metrics each should move and whether it did |
| `scripts/stats.py` | Ratios, intervals, differences, back-calculation, threshold counts, sample size, MDE, false positive risk, reading a test early (`peek`), a lift that fades (`fade`), a test in the middle (`project`), cost per result (`cost`), SRM, means, mix shift, period grouping and comparison, process limits and signals on a baseline and a judged window, the pace needed to reach a target |
| `scripts/periods.py` | Period grouping shared by `stats.py`, `charts.py`, and `check`: finds the smallest unit, regroups, and marks unfinished periods |
| `scripts/l10n.py` | Loads `locales/<code>/` and formats numbers, dates and money per language; reads them back for the checks |
| `scripts/fill.py` | Puts the body into the template and expands macros and chart specs |
| `scripts/charts.py` | Renders one chart: bars, lines with interval bands, funnels in three forms, step changes, leavers, small funnels, step tables, opportunity tables, intervals, scorecards, variation signals, pacing to target, cohort and campaign tables, an experiment portfolio |
| `scripts/cite.py` | Finds knowledge items and builds the evidence table |
| `scripts/check` | Checks a finished report |
| `scripts/selftest.py` | Regression tests for the scripts and the template |
| `evals/` | Six test questions with synthetic data and graders, to compare versions of the skill |
| `scripts/verify_sources.py` | Checks the source format of the knowledge files |

Run any script without arguments for its help; the exit code is 2.

## Privacy

The skill runs on your machine. It has no server, collects nothing, and sends nothing anywhere.

- It reads the files and captures you give it, and writes one HTML report and its working files to your disk.
- The Python scripts do not import `urllib`, `requests`, `socket`, or `http.client`, and make no network calls. They call no external programs.
- `scripts/ledger.py` keeps the decision ledger (verdicts, thresholds, outcomes, events) in your OS user data folder: `%APPDATA%` on Windows, `~/Library/Application Support` on macOS, `~/.local/share` on Linux. Nothing leaves that folder; delete it to forget every project.
- The report is a single file with no external fonts, scripts, or CDN. `scripts/check` fails a report whose script calls `fetch`, `XMLHttpRequest`, `WebSocket`, or similar.
- The skill's rules tell Claude not to put company names, service names, or figures into web searches, and not to copy rows that identify a person into the report.

## License

[MIT](LICENSE)
