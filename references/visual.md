# Screen rules

Read in step 5 (writing and building). The template already sets layout, color, spacing and print, so this file covers only what the author decides: what goes in each block, which chart, and what to look at when the report is open.
Write only the body fragment. IDs in parentheses are entries in `references/knowledge/`.

| Section | When |
|---|---|
| 1. First screen | Deciding what goes on top |
| 2. Template structure | Filling the skeleton |
| 3. Status, confidence, certainty | Writing badges and tags |
| 4. Number formats | Writing any number |
| 5. Choosing charts | Deciding whether a chart is needed, and which |
| 6. Specs, shared data, metric dictionary | Filling a chart |
| 9. Opening to check | After `scripts/check` passes |
| 15. Groups and the reading strip | Ordering the evidence |
| 16. Diagnosis ladder | A metric card that is not good |

One entry per chart is in `references/charts.md` (`charts.py help <kind>` prints one). Sections 7, 8, 10, 11, 13 and 14 are in `references/design.md`, which only someone changing the template needs.

## 1. First screen

Readers scan before they read (U02). The verdict, three key numbers and the recommendation sentence fit in the first 810px of a 1440x900 window (U01, U04), because that is what a browser shows without scrolling.

| Block | What |
|---|---|
| Verdict `#verdict` | The question, one badge, one conclusion line, one or two reason sentences. The largest text on the page (U09) |
| Key numbers `#kpis` | Three cards: value, change, n, confidence |
| Decision `#decision` | One recommendation sentence, up to three reasons, the threshold, up to five next actions. Under them, when there is a real choice, the options compared (`.panel.options`): two to four rows, "no change" among them, the recommended one marked |

- The three numbers are the ones the decision uses, not the first three in the data: one that supports the verdict, one that looks good and should not be taken at face value, one whose cause is unknown.
- Each line of a key-number card (change, n, confidence) stays on one line: about 42 characters of mixed Korean text, 32 for confidence. One wrapped line makes all three cards taller.
- If it overflows, move content down. Do not shrink text. Shorten in this order: wrapped key-number lines, the reason sentences, the reasons of the recommendation.
- `scripts/check` estimates where the recommendation ends and warns above 810px; `__reportCheck()` in a browser has the final word.

## 2. Template structure

`fill.py --skeleton --lang <code>` prints the skeleton with a comment on every slot; add `--brief` for a one-decision report. `fill.py <body> --dry` shows what each macro becomes and the placeholders left.

| Section | id | Rule |
|---|---|---|
| Header, verdict, key numbers, decision | `header.top`, `#verdict`, `#kpis`, `#decision` | Required, in this order. The section and its badge carry the same `data-status` |
| Background | `#context` | Required in a full report. The service in three or more rows, and where to look because of that |
| Metrics | `#metrics` | Required. Up to five `article.metric` per group |
| Metric definitions | `#conditions` | Required. Decision supported, goal and its basis, base period, scope, unit, data, missing, dictionary |
| Caveats | `#traps` | Required. What it shows, what we can say, how to check, certainty |
| References | `#sources` | Required in a full report. The `cite` macro builds the rows; the build folds them. In a brief the build adds it when the text cites a rule with `{{src X17}}` |
| Scorecard, signals, pacing, funnel, cohorts, segments, change log, experiments, gaps | `#summary` and others | Only when the data has something for them. Delete the section and its link in `nav.jump` otherwise |

- The first line under each `h2` (`.takeaway`) is that section's conclusion (U23, U36). Then the reading strip, then the charts (section 15). In a brief report the strip is optional: leave it out when it would repeat the card below it.
- A brief ends where its evidence ends. The build closes definitions, caveats, references, terms and the diagnosis ladder to one line each, and a link into one opens it. So write each `.takeaway` as the thing a reader needs without opening it, and put a caveat that changes the verdict on the first screen, not only there.
- Metric card ids start with `m-`, caveat ids with `t-`. A card's `.tag` links to the caveat it hits.
- Definitions go in `<details>`: numerator, denominator, period, unit of count, and the query behind a pulled number (`<pre class="query" data-source="...">`).
- Tables longer than five rows fold into `<details>` with the conclusion in the summary line. Wide tables go in `<div class="table-wrap">`, numeric cells take `class="num"`.
- Do not name a color in text ("the bar for last week", not "the red bar"): print and grayscale lose it. No `style` for width or font size, no CSS, no colors of your own.

## 3. Status, confidence, certainty

Three different statements. Do not mix them.

| Mark | Says | Values |
|---|---|---|
| Status `data-status` | The result against its baseline | `good` circle, `warn` triangle, `bad` square, `hold` hollow diamond. The badge always has a word that fits the data ("below floor", "sample too small") |
| Confidence `data-level` | How far the number can be trusted | `high`, `mid`, `low`, with a one-line reason (`references/stats-checklist.md` section 9) |
| Certainty `.certainty` | How far the interpretation is confirmed | confirmed, suspected, possible (same section) |

A number that passes the floor but is hard to trust is `warn` or `hold`, not `good`.

## 4. Number formats

Write every number that is a rate, a change or a % with a macro. The macro adds the denominator and the attributes the checker recomputes.

| What | Macro | Output |
|---|---|---|
| Rate with n | `{{rn 210/1546 devices}}` | 13.6% (210/1,546 devices) |
| Rate with interval | `{{rci 210/1546 devices}}` | the same with 95% CI |
| Rate alone, n elsewhere in the card | `{{r 210/1546}}` | 13.6% |
| Back-calculated side | `{{rn ~16/~480 devices}}` | 3.3% (≈16/≈480 devices) |
| Change | `{{d 248/~2362>318/1546 %p}}` | +10.1 pp |
| Interval of a change, of a rate | `{{dci 248/~2362>318/1546}}`, `{{ci 318/1546}}` | +7.7–+12.5 pp |
| Upper bound for zero events | `{{rule3 141}}` | 2.1% |
| Your own arithmetic | `{{calc 210/1546-10% +%p}}`, `{{calc 1240*3 users}}` | +3.6 pp, 3,720 users |
| Target, floor, assumption, reported value, a value `stats.py` printed | `{{ref floor 10%}}`, `{{ref target 20%}}`, `{{ref param 0.5%p}}`, `{{ref reported 12%}}`, `{{ref calc -4.3%p}}` | as written |
| Principle | `{{src X16}}` | a link to its source row |

- `calc` takes + - * / and parentheses, every percentage with its sign, and after a space the unit of the result: `%`, `%p`, `x`, a currency code, `number`, or the unit of a count. It refuses a formula it can tell would come out a hundred times off, like `45.2-43 %p`, but not every one, so read each result once. A plain `k/n` goes in `rn`, which shows the n. The checker works a formula out again, and `review.py trace` looks up its numbers in the data table.
- Type numbers the same way in every language: `1546` or `1,546`, and a point before decimals. The build writes the marks, separators and units of the report language. Only `ref` prints its number as typed, so write that one as the report language does (`1.546 Nutzer`).
- In plain text the lookup covers whole numbers from 10 up and shortened amounts such as ₩9.65M. It skips dates, week numbers and clock times, and a number of days that reads like a date (`12일까지`) with them. Other decimals are only listed when the table lacks them, so one that matters, such as a mean or a p-value, goes in `ref calc`.
- The lookup reads a fall from its minus and a percentage from its sign. Write `-4.3 pp` and `10%` in the table, not `▼ 4.3`, `(4.3)` or `10 percent`.
- `ref ci` holds the two ends and their unit. Words such as "95% CI" stand in front of the macro.
- Statistical constants stay as text: "95% confidence interval", "significance level of 5%", "power of 80%".
- Under 10 in the denominator, write counts without a percentage (U35).
- `fill.py` without arguments prints every macro.

## 5. Choosing charts

Add a chart only when a comparison is visible at a glance. One number is large text, and two periods are often a sentence. Pick by the question, then print the entry with `charts.py help <kind>`.

| Question | Chart |
|---|---|
| Did a rate change over time | `line_ci`; by several grains `periods`; against last year `yoy_overlay` |
| Did an amount change over time | `bars` |
| Every key result of a review at once | `scorecard` |
| Which metrics moved beyond their own variation (7 periods or more) | `signals` |
| Will we reach a dated target | `pace` |
| Where do people leave | `funnel`; against the previous period `step_change`; in what state `leavers` |
| Do they come back | `cohort`, or `interval` by usage band |
| Which segment differs | `interval` with `compare`; at which step `step_table`, `funnel_small`; what it is worth `opportunity`; how the mix moves `stage_mix` |
| Which campaign to scale or cut | `campaigns` |
| Did the variant win | `delta`, with the rule in `decision_rule` |
| How sure is this one rate | `interval` |
| What moved the north star | `tree` |
| What are we testing, and what does each test lack | `portfolio` |
| Two groups or moments, one metric; change in mix; shares of a whole | `dumbbell`; `slope`; `stack` |
| The same chart for all, one campaign, one device | `switch` |

A metric card holds `bars`, `line_ci`, `stack`, `periods` or a short `interval`. Everything else sits in a full-width `<div class="card">`.

- Two or three charts per section. A chart the verdict does not rest on goes into `<details class="more">` with its conclusion in the summary line.
- The title is the finding, because readers remember the title (U36): the first sentence of `.metric-read` in a metric card, the `h3` of a full-width card. Not a label. An empty `<h3 data-claim></h3>` above `funnel`, `step_change`, `leavers`, a segment table or `opportunity` takes the claim the chart computed.
- Start at the first period in the data, or say in the caption why some are left out (U54).
- One axis per chart. Two units are two charts of the same frame (U31, U32).
- Judge a difference by the interval of the difference, not by whether two intervals overlap (T03, U57).
- When a mean is drawn, look at the maximum and the median; if a few values pull it, say so (U60).

## 6. Specs, shared data, metric dictionary

```html
<script type="application/json" data-chart="interval">
{"label":"7-day reuse rate","rows":[{"name":"Signed up 11/20-26","k":0,"n":141,"unit":"users"}],
 "lines":[{"label":"Floor","value":10,"kind":"floor"}]}
</script>
```

`fill.py` replaces the block with the chart. Never compute coordinates or edit the drawn chart.

Define each metric once in the metric definitions, and point charts and cards at it, so one metric keeps one name, one floor and one value per period:

```html
<script type="application/json" data-metrics>
[{"id":"d7","code":"KR3","name":"D7 retention","num":"users back on day 7","den":"sign-ups of the week","period":"sign-up week","role":"north_star","floor":10,"target":20}]
</script>
<article class="metric" id="m-d7" data-metric="d7">...</article>
<script type="application/json" data-chart="line_ci">{"metric":"d7","unit":"%","points":[{"x":"Nov 20-26","k":29,"n":244}]}</script>
```

The build fills name, floor, target and role from the dictionary, turns the block into a table, and stops when two places disagree. `period` is the date a value belongs to; two charts that key a metric differently name their periods differently.

Charts that read one table share a `data-set` block (`references/charts.md`, segment tables).

## 9. Opening to check

`scripts/check` reads text and structure. Overlap and overflow show only on screen.

1. Start `python3 -I -m http.server 8731 --bind 127.0.0.1` in the report folder, in the background. Browser tools often block `file:`.
2. Open the report at 1440x900, call `window.__reportCheck()` (it measures the width with every folded block open), and take a screenshot of the first screen and of the metrics.
3. Repeat at 390x844.
4. Stop the server and delete the screenshots you took, by name. The browser tool may be shared: work in a new tab, and check the page title before trusting a screenshot.

| Value | Passes when |
|---|---|
| `fitsFirstScreen` | `true` at 1440x900 (at 390px it is always `false`, which is fine) |
| `overflowX`, `textOverlap`, `smallText`, `tightGaps`, `tipOut`, `termEmptyDef` | 0 |
| `wide`, `overlapAt`, `tightAt`, `tipOutAt` | Empty; they name the place when the count is not 0 |
| `kpiWrapped` | 0. The first place to shorten when the first screen overflows |

In the screenshot, squint: the verdict, the three numbers and the decision panel should remain (U16). Then look for labels that collide, badge words that wrap, and tables that break inside a number. Console errors must be 0; the template loads nothing from outside, so an error comes from the body.

## 15. Groups and the reading strip

A chart without its reading leaves the analysis to the reader; a reading without a chart asks to be believed. The evidence is ordered in four groups, and each section holds the claim, the strip, then the charts.

| Group | `data-q` | Sections |
|---|---|---|
| Performance | `now` | `#context`, `#summary`, `#signals`, `#pace`, `#metrics` |
| Diagnosis | `why` | `#tree`, `#funnel`, `#usage` (leaving after sign-up), `#cohort`, `#breakdown` (the funnel by segment), `#segments` (campaigns) |
| Recommendations | `do` | the decision panel, `#events`, `#experiments` |
| Methodology and caveats | `trust` | `#conditions`, `#traps`, `#gaps`, `#sources`, `#glossary` |

Keep this order. A section with an id of its own needs `data-q`. `data-chip="2 below floor"` sets the short state beside its menu item.

```html
<dl class="sowhat">
  <div class="sw-see"><dt>Observation</dt><dd>The ad cohort is at 0 of 40 on day 7, the non-ad cohort at 29 of 204.</dd></div>
  <div class="sw-judge"><dt>Implication</dt><dd><p class="sw-call"><span class="badge" data-status="bad">Ad cohort below floor</span><span class="certainty">suspected</span></p>
    <p>Zero may be missing tracking. Until sessions are matched it is not blamed on the ads.</p></dd></div>
  <div class="sw-act"><dt>Action</dt><dd data-next="1">Review on Dec 8</dd></div>
</dl>
```

The action is one of three: `data-next="N"` (the build copies next action N of the decision panel, so an action is written once), an action of this section only (`.what` and a `.meta` line with owner and due date), or `data-none` with a sentence and the date to look again. What to write in each part is in `references/writing.md` section 3-3.

Changes of the period go in one block inside `<section id="events">`: `<script type="application/json" data-events>` with the output of `ledger.py events --json`. The build numbers them on every dated chart and says how many others fall within 7 days. `"before"` and `"after"` (`[k, n]`) show the move; a change that overlaps another gets no credit.

## 16. Diagnosis ladder

What goes in each tier is in `references/writing.md` section 3-4. The build numbers the hypotheses, adds the labels and links the test to its action. Macros work in every field.

```html
<div class="diag">
  <div class="dg-read" data-call="bad">
    <p class="dg-norm">WAU and same-day users should drift apart: the gap is returning users.</p>
    <p class="dg-now">290 of 520 WAU used the app on their sign-up day; the gap stayed at 230 for three weeks.</p>
  </div>
  <div class="dg-hyp" id="h-wau-1" data-conf="low">
    <p class="dg-claim">The active definition counts sign-up-day use separately (a definition error).</p>
    <p class="dg-for">The definition of active was not received.</p>
    <p class="dg-against">None found.</p>
    <p class="dg-split">WAU split into new, retained and resurrected.</p>
  </div>
  <div class="dg-hyp" id="h-wau-2" data-conf="mid">[the same four fields]</div>
  <div class="dg-test" data-hyp="h-wau-2" data-by="2026-12-12" data-next="4">
    <p class="dg-do">Split WAU into new, retained and resurrected.</p>
    <p class="dg-predict">Retained users stay at 259 or fewer in the week of Dec 4.</p>
    <p class="dg-kill">260 or more rejects H2.</p>
    <p class="dg-learn">If rejected, the ad decision moves to cost per retained user.</p>
  </div>
</div>
```

`data-call` is `good`, `warn`, `bad` or `hold`; `data-conf` is `high`, `mid` or `low`. When the prediction and the rejection do not meet at one value, add `<p class="dg-unclear">` with the results in between and what is done then. An earlier test, graded with `ledger.py hyp`, goes in `<div class="dg-prev" data-result="supported|refuted|unclear">`.
