---
name: no-cap-metrics
description: Takes metric data (dashboard screenshots, CSV, SQL results, number tables, OKR status), recomputes the numbers, and builds a one-file HTML report that turns "so what should we do" into a verdict and next actions. The first screen shows the verdict, three key numbers and the decision sentence; every rate carries its numerator and denominator, every metric a 95% confidence interval, every claim a source. Use this skill even when it is not named when the user says things like "analyze these metrics", "review this A/B test", "weekly metrics report", "is this conversion lift real", "what should we do based on this dashboard", "review our OKR metrics", "can I trust this number", "should we spend more on ads", "interpret this retention, funnel or cohort data", "make a metrics report"; in Korean "이 지표 분석해 줘", "대시보드 봤는데 뭘 해야 해", "OKR 지표 리뷰해 줘", "이 숫자 믿어도 돼", "전환율이 올랐는데 좋아진 거 맞아", "광고 늘려도 될까", "리텐션이나 퍼널이나 코호트 해석해 줘", "A/B 테스트 결과 봐 줘", "지표 보고서 만들어 줘", "주간 지표 정리해 줘"; in French "analyse ces indicateurs", "fais un rapport hebdomadaire des indicateurs", "ce test A/B est-il significatif"; in German "analysiere diese Kennzahlen", "wöchentlicher Kennzahlenbericht", "ist dieser A/B-Test signifikant"; in Japanese "この指標を分析して", "週次の指標レポートを作って", "このA/Bテストは有意？"; in Brazilian Portuguese "analise estas métricas", "faça um relatório semanal de métricas", "esse teste A/B é significativo?"; or when the user hands over a screenshot or table with metric numbers and asks for a judgment or next step. Also use it for metric statistics such as sample size, the upper bound for zero events, and mix shift decomposition. Do not use it to draw a single chart, for reports unrelated to metrics, or to build dashboards or data pipelines.
---

# Metric decision report

Takes metric data and builds a one-page report the team can act on right away.
The readers are engineers, product managers, marketers and executives, and most of them close it after the first screen.
So the first screen (within 810px of a 1440x900 window) holds the verdict, three key numbers, and the recommendation sentence of the decision box. Next actions follow inside the decision box, and calculations and sources go further down.

The output is a single HTML file that loads no outside resources. It opens as is when sent through a messaging app or printed.

## Rules

| Rule | Why |
|---|---|
| Do not send the data anywhere. Do not put company names, service names or numbers into a web search | Metrics are internal company information. Search only for things unrelated to the data, such as methods or formulas |
| Use outside services read-only | The report is a local file, and the user does the sharing |
| Compute numbers with `scripts/stats.py`. No mental math | Copying a received rate misses a wrong denominator. `scripts/check` recomputes from numerator and denominator and blocks mismatches |
| Cite principles only by ID, and only those in `references/knowledge/` | Each entry has a source that was actually opened. An invented principle makes the sources table false |
| Say what you do not know. Start guesses with "Guess:" | Readers spend money and time on this report. "Needs checking" is worth more than a plausible cause |
| Keep only conclusions, numbers and judgments in the body. Send calculations, assumptions and definitions to `<details>` blocks and term tooltips | Readers read only the first line (`references/writing.md` section 3-1) |
| Shorten sentences, never content units (analysis, data, sources, interpretation, metrics, measurement conditions, actions) | "Shorten the body" means shorter sentences, not less content. Move long explanations into collapsible blocks or the appendix |
| Use industry-standard terms (the glossary of the report language, `locales/<code>/glossary.md`) | Terms must be searchable and shared with others. The checker warns on words to avoid |

Do not copy rows that identify a person (name, email, device ID) into the report. Use aggregates only.

## Output

- Location: where the user says. If unspecified, the current working folder.
- Name: `YYYY-MM-DD-<subject>-<topic>.<code>.html`, where `<code>` is the report language. Write subject and topic in lowercase ASCII with hyphens (for example `2026-12-04-checkout-copy-ab.en.html`). The body fragment ends in `.<code>.src.html`, the step 1 data table in `.data.md`, and the review in `.<code>.review.md`, all next to the report.
- Metric names: if the data names a metric, use that name. If a CSV only has column names, call `purchases / visitors` by its industry term ("purchase conversion rate") and write the original column names in the measurement conditions.
- Tone: follows the report language. Korean reports (lang=ko) default to 해요체 polite style. If the user wants the formal 합니다체 style, add `--allow-formal` to the check.
- When done, give the absolute path of the report. Do not publish it on the web.

When numbers change, edit the body fragment and rebuild. Editing the finished file by hand makes rates and attributes drift apart.

## How to call the commands

The commands below are written to be run from the skill folder.
When working in another folder, put the absolute path of this skill folder before `scripts/`.

```bash
SKILL=~/.claude/skills/no-cap-metrics
python3 -I "$SKILL/scripts/stats.py" ratio 210 1546
```

`-I` keeps files in the data folder from being loaded as Python modules. All scripts use only the standard library.

| Script | What it does |
|---|---|
| `scripts/stats.py` | Rates and intervals, difference of two values, back-calculation, threshold counts, sample size, MDE, false positive risk of a win (`fpr`), mix shift decomposition, SRM, means (`mean`), grouping and comparing time grains (`period`) |
| `scripts/review.py` | Independent review: `brief` makes the review packet (conclusions and data, not the argument), `done` checks that every finding has a resolution |
| `scripts/ledger.py` | Decision ledger for every project in one place (the per-user data folder of the OS, one file per project; `ledger.py projects` prints it): records each report's verdict and threshold (`add`), what really happened (`outcome`), decisions past review (`due`, `due --all`), past decisions on a topic (`ls`), the project's A/B success rate for `fpr` (`rate`), and all projects at a glance (`projects`) |
| `scripts/cite.py` | Finds knowledge entries by keyword and opens them. Also builds the rows of the sources table |
| `scripts/fill.py` | Prints the body skeleton, and puts the body into the template while turning macros and chart specs into final markup. `--dry` shows what each macro becomes without writing |
| `scripts/charts.py` | Renders one chart fragment on its own. Usually `fill.py` calls it |
| `scripts/check` | Checks a finished report. Exit code 1 on any failure; with `--strict`, warnings fail too |
| `scripts/selftest.py` | Run after changing the template or scripts. Breaks the examples to see the checker catch each break, and runs the calculation and chart scripts on inputs with known values |
| `scripts/verify_sources.py` | Run after changing knowledge files. Checks that each source has a URL or DOI, an access date, and a verification phrase |

Run without arguments, each prints help and exits with code 2.

## Procedure

Step 0 gathers the data, then eight steps follow. Each step names the document to read, so read only that section at that time.
Do not write the report during steps 0 to 5. Writing before the judgment is formed produces a status board that lists findings.

### Report language

- Write the report in the language the user asks for. If none is named, use the language of the user's request.
- Pass it as `fill.py --lang <code>`, or name the files `<name>.<code>.src.html` and `<name>.<code>.html`.
- Fixed labels and the number, date and currency formats come from `locales/<code>/`.

Fallback and checks:

- Supported locales are `ko`, `en`, `fr`, `de`, `ja` and `pt-BR` (use the region code for Brazilian Portuguese: `fill.py --lang pt-BR`, files `*.pt-BR.html`). Japanese reports use です・ます style, 〜 for ranges and ポイント for percentage points, and break lines with `line-break: strict` and phrase-aware wrapping. Any other language falls back to English labels with its own `<html lang>`. Write the text in that language anyway.
- The checker applies the writing rules of the report language. Translate industry terms the way practitioners in that language say them.
- Sources from the knowledge files stay as they are (principle IDs). Only the text around them is in the report language.

### Step 0. Gather the data

Read `references/sources.md`. Run it at the start of every report, even when the user attached data.

1. Find what is connected without asking: the request's attachments, data files in the working folder, connectors (MCP servers, including deferred tools), signed-in command-line tools, context sources, and the ledger.
2. Ask one round of questions: the decision, the period and comparison, and which sources to pull (multi-select, grouped by kind, every relevant connected kind recommended). Skip what the request already answers; with no one to ask, use every relevant connected source.
3. Pull each chosen source read-only, aggregated at the source, with the comparison period and one period before.
4. Record each pull (source, query, period, time of pull, rows) in the "Sources" section of `<report name>.data.md`.

This is the only round of questions. A source that needs sign-in is reported and skipped, not waited on.

### Step 1. Put the data into a table

Open the data and write one row per metric. This table is the source for later steps.
Write the table in a `<report name>.data.md` file next to the report. The source survives a long conversation, and the user can check values read from screenshots.

| Column | What to write |
|---|---|
| Metric | The name exactly as in the data |
| Period | Start and end dates. Split rows if several periods were compared |
| Numerator, denominator, unit | Which of users, devices, sessions |
| Received value | The value exactly as in the data |
| Baseline | The floor and target the team set, and whether they were set before the data (before, after, unknown). "None" if none |

- Open screenshots with Read and read the values. Leave unreadable cells empty and write "could not read".
- For large files, do not read the raw file whole. Pull aggregates with Python.
Then record the context:

- Write in one line the decision this report helps with. If the user did not say, write the decision the data suggests as an assumption. It becomes "Decision served" in the measurement conditions, and `scripts/check` fails without it.
- If the user mentioned things that happened in the same period (ad launch, deploy, price change), write them down too.
- Record when the decision rule was set: the goal metric, the baseline and, for experiments, the practical significance boundary. A rule set after seeing the data, or one you cannot date, is treated as assumed, so it cannot yield `good` (X30, `references/frameworks.md` section 8).
- Read the decision ledger (`ledger.py due --from <output folder>`, then `ledger.py ls --from <output folder> --match <topic>`). It keeps every project in one place, the per-user data folder of the OS (Windows `%APPDATA%`, macOS `~/Library/Application Support`, Linux `~/.local/share`), and finds this project from the folder. Settle overdue decisions first: compare each threshold with the new data and record what happened with `ledger.py outcome`. Write the latest past decision on the same topic into "Decision served", like "Follows the 2026-11-20 decision (hold); its threshold was not met". For an A/B test, take the team's success rate from `ledger.py rate --from <output folder>` or from the user; it feeds the false positive risk in step 5. Never use another project's rate.
- List the missing data (denominators, definitions, per-segment numbers). It becomes "Missing" in the measurement conditions.
- Write the smallest time grain in the data (day, week, month, quarter, year). It becomes "Time grain" in the measurement conditions. Regroup into every larger grain (`stats.py period`, `references/stats-checklist.md` section 12).

Do not stop because something is missing. State the assumption and continue.
Step 0 was the round of questions. Ask again only when you still cannot even guess what the decision is.

### Step 2. Recompute the numbers

Read and follow sections 1 to 4 of `references/stats-checklist.md`.

```bash
python3 -I scripts/stats.py ratio 0 141             # rate and 95% confidence interval. Rule-of-three upper bound for zero events
python3 -I scripts/stats.py diff 248 2362 318 1546  # difference of two rates and its interval
python3 -I scripts/stats.py back 10.5 --k 248       # back-calculate the denominator from a rate and numerator
python3 -I scripts/stats.py threshold 210 0.10      # counts needed to say the baseline was passed
python3 -I scripts/stats.py mean --sum 14520000 --n 10100   # money and time. Without per-user values: "no interval"
```

- Attach numerator and denominator to every rate, and compute the interval of the latest value for each metric. If the denominator is unknown, back-calculate it, and mark every back-calculated number, numerator or denominator.
- Compute the interval of the difference for each pair of adjacent periods. If the interval contains 0, do not say it went up or down. Say "in a row" only when the interval of every pair excludes 0.
- Do not stop at 0% for zero events. Write the upper bound. 0 of 141 is "at most 2.1% (95% upper bound)".
- Check that parts add up to the whole and that counts across metrics fit together. Where they do not fit, the definitions differ.
- Add the computed values to the step 1 table. Every number in the report comes from this table.

Mark back-calculated and assumed values as such in the table. Without the mark they read as measured in the report.
Do not compute or write observations you did not receive (daily rates when you only received daily counts).

### Step 3. Place the metrics in frameworks

Read sections 1 to 4 of `references/frameworks.md`.

- Decide the business stage and the OMTM (the one metric used for the verdict now). Write the verdict with this metric.
- Tag each metric with its role (goal metric, driver metric, guardrail metric) and funnel stage (acquisition, activation, retention, revenue, referral).
- Read retention by cohort, and split active users into new and returning.
- Record stages with no numbers as gaps. Revenue and satisfaction are often empty.
Then map views and roles:

- Sort metrics into the five views (acquisition and cost, experience and behavior, business and strategy, experiments and trust, segment cuts). Do not split reports by team. For a view with no data, write what would be needed to see it in the view table of the gaps section (`references/writing.md` section 3-2).
- Check what the nine roles (leadership, marketing, product, strategy, finance, data analysis, UX design, engineering, CS and operations) ask, using the table in section 2 of `references/roles.md`. Add the analyses the data supports as blocks. If the data does not support one, add it to the "More data by role" table in the gaps section as a `<tr data-roles="<role id>">` row. The role chips at the top of the report filter blocks by the `data-roles` that `fill.py` sets on each block using the rules in section 1 of the same file.
- Spot metrics whose name and use differ: numbers that only go up, two metrics that measure the same thing, and minimum standards that are guardrails in name only.

### Step 4. Find interpretation traps

Read sections 5 to 7 of `references/stats-checklist.md`.
This step finds where reading the numbers at face value goes wrong. Most of the report's value comes from here.

- Suspect an error first for surprising numbers (doubled, exactly 0, opposite of expected), even good ones.
- When a rate moved, look at numerator and denominator separately. With per-group numbers, split out the mix shift with `stats.py mix`.
- Read an active-user metric that is mostly new users as an acquisition metric.
- Do not claim causes from a before/after comparison. List what changed in the same period, and write causes that need data you did not receive as "suspected" at most. Link a rise right after ads started to ad volume only when ad spend or impression data exists.
- For each trap, write what it shows, what we can say, how to check, and the certainty (confirmed, suspected, possible). Assign certainty by matching the table in section 9 of `references/stats-checklist.md` from the top.

Find principle IDs by keyword. The knowledge files total about 2,900 lines, so do not read them whole.

```bash
python3 -I scripts/cite.py find mix shift    # IDs and titles
python3 -I scripts/cite.py brief X43 M08     # one-line principle and how the report uses it
python3 -I scripts/cite.py missing           # concepts with no original source found
```

### Step 5. Judge

Read sections 5 to 7 of `references/frameworks.md`.

- Pick one of four verdicts: go (`good`), conditional go (`warn`), stop (`bad`), no call yet (`hold`).
- One recommendation, stated as a firm sentence. Up to three reasons, each with one number and one principle ID.
- Write the threshold that would change the decision as numbers: when, at what value, do what. `stats.py threshold` gives the counts. For a baseline compared against a previous period or a control group, add `--vs`.
- Up to five next actions. Give each an owner, a due date and a done-when criterion. If the owner is unknown, write the role and "to be assigned".
- Pick the three key numbers. Include the number that supports the verdict and a number that looks good but should not be trusted at face value.

If acquisition and retention are both present and the decision is "should we grow acquisition", judge retention first. Do not recommend more acquisition without knowing whether users stay.
If the data asks about the effect of one change (before/after a redesign, an experiment), judge by the metric that change targeted and treat retention as a guardrail. Then also read section 8 of `references/frameworks.md`.
When recommending an experiment, read section 8 of `references/stats-checklist.md` and first compute the time it takes with `stats.py size` and `stats.py mde`.
Confidence grades for key numbers follow section 9 of the same document, and the marks that separate measured, back-calculated and assumed values follow section 10.

### Step 6. Write and build

Read `references/writing.md` and `references/visual.md`.

```bash
python3 -I scripts/fill.py --skeleton --lang en > report.en.src.html  # body skeleton
python3 -I scripts/fill.py report.en.src.html --dry                    # see what each macro becomes, without writing
python3 -I scripts/fill.py report.en.src.html --out report.en.html     # put into the template, expand macros and charts
```

`[[instructions]]` in the skeleton are placeholders. Replace them with text. If any remain, `fill.py` and the checker fail.
Anything in double braces that starts with an English name (`r num/den`, `d before>after unit`) is a macro. Put only numbers in it.
Do not type rates and charts by hand. Write them as below. Every % in the text is a macro, except statistical constants such as "95% confidence interval". Which macro wraps which % is in the table in section 4 of `references/visual.md`.

```html
<p class="kpi-n">{{rn 318/1546 devices}}, 95% confidence interval {{ci 318/1546}}</p>
<p>Up {{d 248/~2362>318/1546 %p}} from the previous week (interval of the difference {{dci 248/~2362>318/1546}}). The floor is {{ref floor 10%}} ({{src D16}}).</p>
<script type="application/json" data-chart="interval">
{"label":"7-day reuse rate","rows":[{"name":"Signed up 11/20–26","k":0,"n":141,"unit":"users"}],
 "lines":[{"label":"Floor","value":10,"kind":"floor"}]}
</script>
```

- Write an action in the verdict line rather than a metric name. The first line of each section is that section's conclusion.
- Put `~` before back-calculated numbers in macros (`rn ~16/~480 devices`). It shows as `≈` on screen and the checker reads it. In chart specs it is `approx`.
- Write the change, n and confidence lines of a key-number card as one line each. Directly above a chart, write a sentence saying what the chart shows, not a label (`references/visual.md` sections 1 and 5).
Sources, sections and glossary:

- Build the sources table with one line, `{{cite S20 X03 D16}}`. Do not copy chunk IDs by hand.
- Delete the funnel section and the "Gaps and next experiments" section only when there is nothing to write. If metrics span two or more funnel stages, keep the funnel section. Find three or more traps. When you delete a section, also delete its link in the jump bar.
- If you used the Wilson interval, the rule of three or the interval of a difference, put `T02 T01 T03` into the sources table too (`references/stats-checklist.md` section 11).
- The "Glossary" section at the end of the body is one line, `{{glossary}}`. It picks only the terms used in the body and builds a collapsible "N terms" list. `fill.py` wraps the first occurrence of a term in each section in a dotted-underline tooltip, so do not explain terms in parentheses (`references/visual.md` section 11).
Details and revisions:

- Send calculation steps, intervals of differences and definitions into `<details>` inside the card, and keep only the conclusion on the visible line (`references/writing.md` section 3-1).
- Move explanations cut from the first screen into the appendix section (`#appendix`). Do not add new fields to the decision box.
- If you shortened a previous version, compare content units with `scripts/check report.en.html --against=previous.en.html`. It warns when a unit from the previous version is missing. The minimum set per data type is in `references/writing.md` section 3-1.
- Do not touch the CSS and scripts. Color, layout and dark mode belong to the template.

### Step 6b. Terminology pass

After the draft body is written and before the final build:

1. Open the glossary of the report language (`locales/<code>/glossary.md`; first column is the preferred term, "Avoid" lists competing names) and the language rules in `references/writing.md` section 13.
2. Collect every name the draft uses for the same concept (body, KPI labels, chart specs, table headers) and keep one: the preferred term of the glossary.
3. Replace non-standard wording with the term practitioners of that language use: experiments follow the online controlled experiments vocabulary (OEC, guardrail metric, sample ratio mismatch, minimum detectable effect), marketing follows the Google Ads, GA4 and Meta Ads help in that language.
4. Spell out each abbreviation once at first use, then use the short form.
5. Decide which terms readers need explained: if a term is in the glossary, write it with a "Find" form so `fill.py` adds the tooltip; do not explain it again in parentheses.
6. Build and run `scripts/check`. It warns on avoid words and on two names for one concept in the same report; fix every such warning.

### Step 7. Check and open

```bash
python3 -I scripts/check report.en.html
```

1. Fix the body fragment and rebuild until there are 0 failures. Fix warnings too, and keep one only with a reason. A failure from a macro points at the spot to fix, like "body fragment line N, r macro".
2. Match each number in the report against the step 1 table. The checker only checks rate arithmetic and cannot catch a wrongly copied numerator.
3. If a browser tool is available, open the report and look: the first screen at 1440x900, dark mode, and 390px wide. The method is in `references/visual.md` section 9.
4. If screenshots show overlap, overflow or bad line breaks, fix them and take new ones.
5. Stop the server you started and delete the screenshots.

Without a browser tool, skip 3 and 4, and tell the user what to open and look at.
Then the checker's estimated first-screen height (info line and warning) is the only value for judging overflow.

### Step 8. Independent review, then record

The author cannot see its own assumptions. A second analyst gets the conclusions and the data, not the argument, and tries to prove the verdict wrong (`references/review.md`).

```bash
python3 -I scripts/review.py brief report.en.html > report.en.review.md
python3 -I scripts/review.py done report.en.review.md
```

1. Write the review packet next to the report. It holds the verdict, reasons, threshold, key numbers, conditions and the step 1 data table, and leaves out the traps and the metric readings.
2. Hand the packet to a fresh reviewer. With a subagent tool, start one whose prompt is only: "Follow references/review.md of the skill at <skill folder>. The packet is <path>." Give it no summary of your reasoning. Without one, do the review yourself from the packet alone, and say in the completion report that it was a self-review.
3. Resolve every finding in the packet's table: `fixed:` with what changed, or `rebutted:` with evidence. Fix the body fragment, rebuild, and run `scripts/check` again. A missing alternative explanation becomes a trap card or a next action.
4. Run `review.py done` until it passes.
5. Record the final report in the decision ledger: `python3 -I scripts/ledger.py add report.en.html --review <date of the threshold>`. The project comes from the git remote of the report folder, or a name remembered for that folder. If it prints "from the folder name" and that is not the project, pass `--project <name>` (or run `ledger.py rename`); the name then sticks to the folder. Skip the ledger only if the user asked for none.

Skip the review only when the user asks for a quick draft; then say the report was not reviewed.

## When the data looks like this

| Situation | What to do |
|---|---|
| Only rates without denominators | If there is a numerator, back-calculate. If not, write `{{ref reported 12%}}` and set confidence to low. The first next action is "get the denominator" |
| No baseline | State that next to the verdict, and write why you drew a provisional line from the previous period or a knowledge entry's benchmark |
| Only one period | Do not talk about change. Judge only the level, the interval, and the distance to the baseline |
| A/B test result | Read in the order of section 8 of `references/frameworks.md`. With SRM the verdict is hold, and other metrics are treated only as clues to the cause, not as effects. Judge by where the interval of the difference sits relative to 0 and the practical significance boundary. For a significant win, write the false positive risk from `stats.py fpr`. If there is no practical significance boundary or MDE, assume one and mark it "assumed". A business stage verdict is optional |
| Before/after comparison of a change (redesign, price, deploy) | Follow the before/after item at the end of section 8 of `references/frameworks.md`. First split out the mix shift with `stats.py mix`, and write that the cause cannot be confirmed because it is not an experiment |
| Values that are not rates (revenue per visitor, average time) | Use `stats.py mean`. A CSV with per-user values gives the interval and the interval of the difference. With only a total and a count, it gives "no interval", so do not judge the difference, and ask for per-user values in the next actions |
| Only one or two metrics | Fill the three key numbers with that metric's value, its denominator or n, and its distance to the baseline. Delete the funnel section |
| Small sample | Talk in counts rather than percentages, and draw an interval chart. The default verdict is hold |

## What to report when done

1. The verdict line.
2. The absolute path of the report.
3. Assumptions or back-calculated values the user should confirm. Up to three.
4. The sources pulled in step 0 and any skipped (with what the user must do to connect them), the check result, the screens you opened, and the review: how many findings by severity, what changed, and whether it was a self-review. If something could not be confirmed, say so.
5. The ledger id and project, and any past decisions that are due and still lack an outcome (in this project, and the count in others).

## Knowledge files

`references/knowledge/` holds 409 principles. Sources are papers, official documentation and public articles, and each entry has the principle, how the report uses it, and the source.
Each source line carries author, title, year, a URL or DOI, an access date, and a verification phrase you can find on that page. Books are not used. Some IDs are skipped to stay aligned with the private edition.

| File | IDs | Covers |
|---|---|---|
| `data-driven.md` | D01–D46, X01–X64 (102) | Metric design, statistics and experiments |
| `methods.md` | T01–T21 (18) | Original papers for intervals and sample size, North Star Metric, retention definitions, growth accounting |
| `service.md` | V02–V54 (43) | Activation, retention, churn, conversion |
| `marketing.md` | M04–M45 (35) | Funnel, customer acquisition cost, ads, attribution |
| `strategy.md` | S01–S50 (37) | Focus, sequencing, decision methods, unit economics |
| `planning.md` | P01–P50 (42) | Problem definition, hypotheses, prioritization, experiments |
| `ui-ux.md` | U01–U77 (74) | First screen, hierarchy, color, charts, honest charts, color systems, filtering and state |
| `writing.md` | W01–W65 (52) | Conclusion first, sentences, numbers and certainty, habitual phrasing |
| `expression.md` | E01–E07 (6) | Verdict line, titles, chart titles |

Concepts with no original source found are listed by `cite.py missing`. If you use such a framework, write "no original source" in the sources section.

Optional `references/knowledge-local/`: principles whose sources cannot be published (books, internal documents), in the same format. `cite.py` and `check` read it; an ID in both folders adds the local sources to the public item. It is ignored by git and never part of the public skill.

## Examples

The three reports in `examples/` use synthetic data. Each has a Korean version (`.ko.html`) and an English version (`.en.html`). The `.src.html` file with the same name is the body fragment, and `.data.md` is the step 1 data table.
Open them to see how much to write per field and how to write macros and chart specs.

- `examples/2026-12-04-sample-weekly-okr.ko.html`: comparison over three weeks. The upper bound for an ad cohort of 0/40, a Sign-up CVR that jumped, and a WAU pushed up by new users. `examples/2026-12-04-sample-weekly-okr.en.review.md` is its step 8 review: six findings, one blocker (a threshold count with no source), and how each was fixed or rebutted.
- `examples/2026-12-04-sample-checkout-ab.ko.html`: A/B test. No call because of SRM, a guardrail metric that got worse, an assumed practical significance boundary. The input CSV is included.
- `examples/2026-12-05-sample-commerce-year.ko.html`: one year of daily data for an online store. All five views and all nine roles (including payment errors and deploys, support handling time, budget vs. actual, cost-ratio sensitivity, back-calculation of missing values), period tabs (day, week, month, quarter, year), year-over-year comparison for peak season, device mix shift, and incremental ROAS measured with a holdout. The data and the build scripts are in `.data/`.
