---
name: no-cap-metrics
description: Turns metric data (dashboard screenshots, CSV, SQL results, number tables, OKR status) into a decision. Recomputes the numbers, gives a verdict and what would change it, and builds a one-file HTML report when one is needed; a quick question gets a short answer instead. Use it whenever the user shares metric numbers and wants a judgment or a next step, even without naming it, for example "analyze these metrics", "is this lift real", "review this A/B test", "should we spend more on ads", "weekly metrics report", "review our OKRs", "이 지표 분석해 줘", "이 숫자 믿어도 돼", "전환율 오른 거 맞아", "광고 늘려도 될까", "A/B 테스트 결과 봐 줘", "퍼널, 리텐션, 코호트 해석해 줘", "지표 보고서 만들어 줘", or the same in any language. Also for sample size, an upper bound for zero events, and mix shift. Not for drawing a single chart, reports without metrics, dashboards or data pipelines.
---

# Metric decision report

You can already analyze a metric. This skill adds what gets skipped under time pressure and what a one-off answer cannot have: every number recomputed by a script, one form the team learns to read once, and a ledger that remembers what was decided and whether it came true. Spend your effort on the judgment and let the scripts carry the form.

A report is good when these five hold. Everything below serves them.

1. A reader who closes it after the first screen knows what to do.
2. The number the verdict rests on is comparable: same definition, a normal base period, a closed observation window, its n and its interval.
3. It says what result, on what date, decided by whom, would change the decision.
4. It says what it does not know, where that matters to the decision.
5. What the decision does not rest on is folded, not open. Nothing is deleted to look short.

## Step 1. Size the answer

Do this before anything else. An answer larger than its decision goes unread.

| Request | Give |
|---|---|
| One comparison or one calculation: "is this real", a sample size, an upper bound, something to reply to a colleague | **Quick answer** in chat. No file |
| One decision on a few metrics: one test, one campaign question, a meeting tomorrow | **Brief report**: `fill.py --skeleton --brief` |
| A recurring or many-goal review (OKR, weekly, quarterly), a strategy with several attempts, or a decision that is costly to undo | **Full report**: `fill.py --skeleton` |

When two fit, take the smaller and offer the larger in one line.

**Quick answer.** Two or three commands are enough: `stats.py diff` for the difference, `threshold --vs` for the count that would have been enough, `size <base> <new> --have <past visits> --weekly-per-arm <visits>` for what would settle it. Then write about ten lines, in this order:

1. The answer in one sentence.
2. The text to paste, if they will paste it: for the person who receives it, five sentences at most, counts rather than statistics. Make no promise in the user's name without saying so.
3. The two values with their counts and the interval of the difference.
4. What would settle it, in visits or weeks, and one line on what else could explain it (a changed definition, a campaign, a holiday).

Stop here. The steps below are for reports.

## Step 2. Gather the data and fix the question

Read `references/sources.md` for a full report, or when the user attached nothing.

1. Look for what is connected without asking: attachments, files in the folder, connectors, signed-in command-line tools, documents that state the goal, and the ledger. Then ask one round of questions at most: the decision, the period, which sources to pull. Skip what the request answers. With no one to ask, assume, say so, and go on.
2. Write the data table (`<name>.data.md`): one row per metric and period with numerator, denominator, unit, received value and baseline. Every number in the report comes from this table. A computed value and its interval go in one row, so the trace of step 6 reads them as a pair. Mark each period normal or abnormal, with the reason (paused ads, outage, tracking or definition change, holiday).

   ```markdown
   Decision: <choice>. Goal: <metric, number, set when, by whom>. Base period: <dates, why normal>.
   | Metric | Period, group | Numerator | Denominator | Unit | Value | Normal? | Source |
   ```
3. Write the decision, the goal with the metric that judges it, and the base period at the top of the table before computing changes. A goal picked after seeing the numbers fits whatever went well.
4. Read the ledger: `ledger.py due --from <folder>`, `ledger.py ls --from <folder> --match <topic>`, `ledger.py events --from <folder> --since <start> --until <end>`. Settle what is overdue first (`outcome`, `hyp`, `check`), and open the report with what became of the last decision on this topic.

Pull aggregates only, read-only, and never a row that identifies a person.

## Step 3. Recompute, and look for what would mislead

Use `scripts/stats.py` for every number. Commands and rules are in `references/stats-checklist.md`; read a section when its case comes up.

```bash
python3 -I scripts/stats.py ratio 0 141             # rate, interval, upper bound for zero events
python3 -I scripts/stats.py diff 248 2362 318 1546  # difference of two rates and its interval
python3 -I scripts/stats.py mix "ads:231/2178,other:17/184" "ads:300/1386,other:18/160"   # mix or rate
python3 -I scripts/stats.py threshold 210 0.10 --expected 0.12   # can a sample of 210 decide against a 10% floor
python3 -I scripts/stats.py peek 10 28 --p 0.02      # a test read at day 10 of 28: is p small enough to stop
python3 -I scripts/stats.py fade --early 90 3000 129 3000 --late 250 8000 252 8000   # did the effect hold by day
```

Before believing a number, ask in this order. Most of a report's value comes from here.

| Ask | If yes |
|---|---|
| Did the definition, the tracking or the denominator change? | The two periods are not comparable. Find a metric the change did not touch and judge with that one |
| Is the base period abnormal? | Compare with the last normal one (section 15) |
| Is the window still open (7-day return of people who came 3 days ago)? | Leave the cohort out, or compare at the same age. Check that the count fits the part of the window that has passed; if it does not, the definition is not what you were told |
| Did the mix move? | Split it (section 6), and judge per group when the total and the groups disagree |
| Is it a surprise, doubled or exactly zero, even a pleasant one? | A measurement error is the first hypothesis (section 5) |
| Is it a test? | Look before the planned end (`peek`), effect by day (`fade`), what the rest can still change (`project`), SRM, then guardrails (`references/frameworks.md` section 8) |
| Is this several segments or many metrics? | Widen the intervals, and call unassigned groups a comparison, not an experiment (`references/frameworks.md` section 10) |

An interval that contains 0 is "not confirmed", not "no difference". Without a randomized group, write what happened in the same period, not what caused it. Calls that need more data than there is (a trend under 8 points, a rate on fewer than 30, a scale-up without spend) wait, and the report says what would release them (section 14).

## Step 4. Judge

Read one part of `references/frameworks.md`, the one your question needs: section 8 for an experiment (it also picks the verdict), the end of 8 for a change shipped without a control group, 11 and the table of 6 for a spend decision, 1 to 6 for a full review of a product, 13 when the product is not used often. When a metric moved and someone wants to rebuild what they blame for it, `references/stats-checklist.md` sections 6 and 7 instead. Section 14 is a fallback for data that fits none of these.

- One verdict: go (`good`), conditional (`warn`), stop (`bad`), no call yet (`hold`, also for "not as it is, while the test runs on"). Only a goal set as a number before the data can give `good`.
- One recommendation that changes what the team does, in numbers and from a date: what stops, what starts, how much moves. "Hold" also names what stops now.
- **Would waiting change the answer?** Work out what the remaining data could show. If no plausible result flips the decision, decide now. Name the cost of waiting beside the cost of acting, both measured from how things stand today: it is the first objection. If the sample on the review date cannot land on either side, move the date or pool the groups.
- **A plan made before the data stands.** Read the goal metric on the window and at the look the plan names. If another window or an extra look is better, call it a change of plan and show the planned reading too.
- **The next unit is not the average unit.** Judge more budget by what the last increase bought (`stats.py cost ... --goal --from --next`), not by the average cost. Move in steps; the command prints the line the next step has to reach.
- **Show the choice.** When there is one, compare two to four options in the decision block: "no change", for a budget "same total, moved", and what was asked. For each: what changes, the expected range, what has to be true. A proposal to build or fix something gets its ceiling: the gain if every user it touches reached the best group's rate, and which groups that counts. All rows are measured against today. State on the first screen what the recommended one gives up.
- When both acquisition and retention are in play, settle retention first.
- For each metric that is not good, settle its ladder: the healthy shape, two or three rival causes with evidence both ways, one cheap test with a prediction and what would reject it (`references/writing.md` section 3-4). A full report needs one on every such card. A brief needs one only when an open cause decides what to do next, on that one card.
- Up to five actions with owner, date and a visible result. The first is the cheapest thing that could overturn the verdict; when nothing cheap could, say so and lead with what is due first. Data only the user can give is an action too.

Principles are cited by ID from `references/knowledge/` only: `cite.py find <words>`, `cite.py brief <ID>`. Cite a rule the reader could dispute, where it is used. A brief usually cites none: say the rule in a few words.

## Step 5. Write and build

For a brief read `references/visual.md` sections 1, 4 and 5 and `references/writing.md` sections 2 and 3-4; the skeleton says the rest, and the examples are full reports, so leave them closed. For a full report read all of `visual.md` and sections 1 to 6 of `writing.md`. Look a chart up with `charts.py help <kind>` instead of reading the catalogue.

```bash
python3 -I scripts/fill.py --skeleton --brief --lang ko > report.ko.src.html   # leave out --brief for the full report
python3 -I scripts/fill.py report.ko.src.html --out report.ko.html
python3 -I scripts/check report.ko.html
```

- Edit the body fragment, never the finished file. `[[...]]` are slots to replace; `{{rn 318/1546 devices}}` is a macro that writes the rate, its n and what the checker recomputes. Use `rn` for every rate, both sides of a comparison included; `r` leaves the n out and is only for the big value of a card. Every rate, change and % goes through a macro, also in headings. A % with no n of its own says what it is: `{{ref target +10%}}` for a goal or a planned effect, `{{ref param 95%}}` for a setting. Arithmetic of your own is a formula the build works out, `{{calc 210/1546-10% +%p}}`; only a value `stats.py` printed is copied, `{{ref calc -4.3%p}}`, with its row in the data table. This is what fails most first builds.
- The skeleton says what each slot takes. Delete a section, and its link in `nav.jump`, when the data has nothing for it. A brief report may take a section back from the full skeleton when the verdict rests on it.
- Each section opens with its conclusion, then its charts. A full report puts the reading strip (what we see, so what, now what) between them.
- The chart that proves the headline stays open: when the finding is "it faded by day" or "only one group moved", draw that one. When the question is about a fall or a rise, one open chart shows it over time. A period left out of the comparison is named there with its value.
- Definitions, calculations and evidence the verdict does not rest on go into `<details>`. Shorten sentences, not content. In a brief the build closes the back sections and the ladder to one line each, so those lines have to say it alone.
- Say each thing once. A number on the first screen comes back below only with something new: its interval drawn, its days, its limit. A brief usually needs one or two charts and no metric cards.
- Write in the language of the request. Korean reports use 해요체 unless the user asks for 합니다체 (`check --allow-formal`).
- Terms: read `locales/<code>/style.md` for the report language. Before the final build, collect the names the draft uses for one concept and keep the one in the glossary beside it.

Names: `2026-12-04-checkout-copy-ab.ko.html` with `2026-12-04-checkout-copy-ab.ko.src.html` and `2026-12-04-checkout-copy-ab.data.md` beside it, in the folder the user names or the current one. The data table has no language code.

## Step 6. Check, review, record

1. `scripts/check` until there are 0 failures. Fix warnings, or keep one with a reason. It also prints how much text is open: if a brief report is not brief, fold or cut.
2. `review.py trace report.ko.html`: every number that is not in the data table is a mistake or a missing row. It matches a copied value (`ref calc`, `ref ci`, a tag written by hand) by number and sign only, so read those once against their rows. A decimal typed as plain text, like 4.6 orders, is only listed when the table lacks it.
3. If a browser tool is available, open the page at 1440x900 and 390px (`references/visual.md` section 9).
4. Read it once as the person who disagrees with the verdict. For a full report, have a fresh reviewer do that: `review.py brief report.ko.html > report.ko.review.md`, then start a subagent with only "Follow references/review.md of the skill at <skill folder>. The packet is <path>." Resolve every finding and run `review.py done`. The author of a report does not see its assumptions; this step has caught wrong causes that every check passed.
5. `ledger.py add report.ko.html --review <date of the threshold>`, so the next report can settle it.

## Report back

The verdict line, the absolute path, up to three assumptions the user should confirm, and what was checked and what was not (including whether the review was your own). For a meeting, say which part to show. Do not publish the report.

## Safety

- Metrics are internal. Do not send them anywhere, and do not put company names, service names or numbers into a web search. Search only for methods. Opening a link the user gave is fine.
- Outside services are read-only.

## Files

Run commands from the skill folder, or put its absolute path before `scripts/`. `-I` keeps files in the data folder from loading as Python modules. Without arguments each script prints its help.

| File | Use |
|---|---|
| `scripts/stats.py` | All calculations: `ratio` `diff` `change` `back` `threshold` `size` `mde` `peek` `fade` `project` `cost` `fpr` `srm` `mean` `xmr` `pace` `mix` `period` |
| `scripts/fill.py`, `scripts/charts.py` | Skeleton, macros, build; one chart entry with `help <kind>` |
| `scripts/check`, `scripts/review.py` | Checker; review packet, number trace |
| `scripts/ledger.py` | Decisions, hypothesis tests and events of every project, kept in the user's data folder |
| `scripts/cite.py` | 420 principles with sources (`references/knowledge/`, and `references/knowledge-local/` if present) |
| `references/roles.md`, `references/review.md` | What each of nine roles asks of a full report; the reviewer's checklist |
| `references/design.md` | Only for changing the template. Then run `scripts/selftest.py` |
| `examples/` | `sample-checkout-ab` (A/B with SRM), `sample-weekly-okr` (full review), `sample-commerce-year` (a year of daily data). Open a `.src.html` to see how much to write per slot |
