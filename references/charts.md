# Charts

One entry per chart. Do not read this file through: pick the chart in `references/visual.md` section 5, then print the entries you need.

```bash
python3 -I scripts/charts.py help funnel campaigns   # these two entries and nothing else
```

Every entry says when to use the chart, its spec, and what the chart does by itself. What a chart does by itself needs no sentence from you, and a hand edit that undoes it fails `scripts/check`.

## Fields every chart takes

| Field | What it does |
|---|---|
| `label` | The name a screen reader reads. The visible title is the card's `h3`, written as a claim |
| `sub` | One line under the title: who, what, when, unit and n. The title states the finding, this line the measurement |
| `source` | One line under the chart naming where its data comes from. Give it when charts in one report draw on different systems |
| `metric` | On a chart or a row: ties the values to the metric dictionary (`references/visual.md` section 6) |
| `from` | Starts from a `data-set` block, so charts on the same table cannot drift apart |
| `synthetic` | `true` makes the chart say its numbers are made up. Use it to show what a table will look like once missing data arrives, and never mix measured and made-up rows |
| `lines` | `[{"label":"Floor","value":10,"kind":"floor"}]`. `floor` is dashed, `target` solid, `benchmark` an industry value |
| `approx` | On a row or point: `"n"`, `"k"` or `"kn"` for the side that was back-calculated. It prints with `≈` |

- For a rate, give `k` and `n`; `value` is computed. A missing period is `"value": null` with a `note`.
- Charts over time carry a value axis, one hover column per period and a key; every value a label leaves out is in "Show as table". An axis that does not start at zero says so under the chart.
- A rate on fewer than 30 is a hollow dot with no call. It is left out of lines, limits and scales, and a note names the period.
- Charts are drawn at build time. The page script only swaps panels, so the default panel is what prints.

## bars

Amounts per period that make sense when added (revenue, orders, visits). A rate over time is `line_ci`, not bars.

```json
{"label":"WAU","unit":"users","points":[{"x":"11/20-26","value":145},{"x":"11/27-12/3","value":214}],
 "lines":[{"label":"Floor","value":150,"kind":"floor"},{"label":"Target","value":700,"kind":"target"}]}
```

Optional: `decimals`; `prev` per point overlays the same period last year. To compare groups put the group name in `x`, the side you want to change last.
By itself: starts at 0; only the last bar takes the series color; labels thin out from five bars (first, last, largest).

## line_ci

A rate over periods: dots, a line and a 95% interval band.

```json
{"label":"Sign-up CVR","unit":"%","points":[{"x":"11/20-26","k":244,"n":3050},{"x":"11/27-12/3","k":408,"n":2400}],
 "lines":[{"label":"Floor","value":10,"kind":"floor"}]}
```

Optional: `prev_k`, `prev_n` per point for last year, `min_n` (30).
By itself: a line that crosses a period with a small sample is dashed there, and the hover text says where the interval sits against each line.

## yoy_overlay

The same period last year under this year, as hollow grey dots and a dashed line.

```json
{"label":"Purchase CVR","unit":"%","points":[{"x":"Oct","k":4800,"n":110000,"prev_k":4300,"prev_n":108000},{"x":"Nov","k":6100,"n":131000,"prev_k":5900,"prev_n":126000}]}
```

For amounts give `value` and `prev` per point.

## periods

One metric by day, week, month, quarter and year behind tabs. Build the spec from the daily file:

```bash
python3 -I scripts/stats.py period --csv daily.csv --date date --k orders --n visitors --spec --label "Purchase conversion rate" > cvr.json
```

```json
{"label":"Purchase conversion rate","unit":"%","grain":"day","default":"day","id":"cvr",
 "points":[{"d":"2026-11-01","k":420,"n":9800}],"events":[{"d":"2026-10-15","label":"Checkout screen change"}]}
```

Set `default` to the grain the verdict uses. Amounts can be divided with `"scale":1000,"scale_unit":"k USD"`.
By itself: grains the data cannot support stay visible but disabled; a period in progress is left out of the bars and compared over the same number of days; the day panel shows daily values, the 7-day average and event dates; a day under `min_n` (20) is a grey dot on the axis. The comparison line under each panel is written for you.

## scorecard

Every key result of a review at once. Two questions per row, never mixed: did it move beyond its own variation, and where is it against the target.

```json
{"periods":["W46","W47","W48"],"groups":[{"name":"O1 People stay","rows":[
 {"name":"D7 retention","code":"KR1-1","role":"north_star","okr":"committed","values":[{"k":36,"n":240},{"k":41,"n":256},{"k":29,"n":244}],
  "history":[{"k":38,"n":250},{"k":44,"n":262},{"k":40,"n":248},{"k":36,"n":240},{"k":41,"n":256},{"k":29,"n":244}],"floor":10,"target":20,"target_basis":"Q4 plan","why":"cause unknown, investigating"}]}]}
```

Per row: `role` (`north_star`, `input`, `guardrail`, `context`; context rows sit apart and are not judged), `okr` (`committed`, `aspirational`), `history` (earlier periods, ending with the latest value), `floor`, `target`, `target_basis`, `higher`, `neutral` (a count that spend buys), `count` (false for whole numbers that are measured, not counted; days, hours and % are known by their unit), `unit`, `decimals`, `why`. For the chart: `baseline` and `judge` (as in `signals`; a row may set its own), `min_n`, `base` (index of the declared base period when the previous one is abnormal; a row may set its own).
By itself: sets the status (a hand-set `status` is refused), puts rows below the floor first and rows with a signal or a missed target next, prints the rule under the table, and shows a percent change only on a base of 100 or more. Without `target_basis` the target reads "provisional target".

## signals

Which metrics left their own limits. Needs 7 periods or more per metric.

```json
{"x":["W1","W2","W3","W4","W5","W6","W7"],"baseline":6,"judge":1,"rows":[
 {"name":"Sign-up CVR","pairs":[[240,3100],[251,3180],[236,3050],[249,3120],[244,3010],[255,3150],[408,2400]],"target":15},
 {"name":"Visits","values":[3100,3180,3050,3120,3010,3150,2400],"unit":"devices","neutral":true}]}
```

`pairs` are `[k, n]` for a rate, `values` are counts or measured values (`"count":false`, as in a scorecard). A metric whose definition or tracking changed inside the window takes `"changed":"purchase event moved on May 3"`: the chart then calls it not comparable instead of an improvement. Use the same `baseline` and `judge` for a metric everywhere in the report. With a `baseline` every row takes the same periods: `null` before the first value of a metric measured later. The two windows hold for the whole chart, so a metric with its own windows in the scorecard gets a `signals` chart of its own.
By itself: a judged special cause gets a row of its own, the rest sit two to a row; a neutral count is an increase, never an improvement; no assurance against the target while a special cause is in the window.

## pace

How far a dated target is.

```json
{"unit":"users","points":[{"x":"W1","value":153},{"x":"W2","value":46},{"x":"W3","value":369}],"target":700,"left":4,"target_x":"Dec 31"}
```

Optional: `target_basis`, `higher`; `k` and `n` per point with `"unit":"%"`.
By itself: under 8 points it draws only the pace needed and holds the call. From 8 points a straight-line forecast with its interval says reach, miss or cannot tell.

## funnel

Counts and conversion by step.

```json
{"label":"Funnel, last 7 days","forms":true,"steps":[{"name":"Visit","value":1546,"unit":"devices"},{"name":"Sign-up","value":318,"unit":"users"},
 {"name":"7-day reuse","value":0,"of":141,"unit":"users","detached":true,"note":"another week's cohort"}]}
```

`detached` with `of` marks a step from another cohort, `"open": true` one whose window has not closed. `forms` (`true`, or a list of `bars` and `flow`) adds a view switch with the trapezoid first; `form` draws one form alone.
By itself: every width is the count over the largest count, with no minimum size; the step that loses the most people is the only one in color, and hovering it says how many; a change of unit is marked and its loss is a count, not a share.

## step_change

Which funnel step converts differently from the previous period.

```json
{"a_label":"Nov 20-26","b_label":"Nov 27-Dec 3","steps":[{"name":"Visit","value":2400,"prev":3050,"unit":"devices"},
 {"name":"Sign-up","value":408,"prev":244,"unit":"users"},{"name":"Used on day 0","value":290,"prev":171,"unit":"users"}]}
```

By itself: a step is colored only when the interval of the difference, widened for the steps compared, excludes 0; under 30 on either side there is no call; a step in another unit than the one before it is left out and named.

## leavers

The last state of the people who left.

```json
{"unit":"users","parts":[{"name":"Used normally on sign-up day","value":180,"kind":"ok"},{"name":"Never used","value":60,"kind":"unused"},
 {"name":"Ran out of credits","value":40,"kind":"exhausted"},{"name":"Last run failed","value":12,"kind":"failed"}]}
```

`kind`: `ok`, `unused`, `exhausted`, `failed`, `other`. Five parts at most.
By itself: writes the line under the bar from the largest kind and adds that a state at leaving is not a cause; under 30 leavers it shows counts only.

## cohort

Do the people who came stay, by sign-up cohort.

```json
{"ages":["D1","D7"],"key":"D7","floor":10,"rows":[{"name":"Nov 20-26","n":244,"k":[85,29]},{"name":"Nov 27-Dec 3","n":408,"k":[131,null]}]}
```

`null` while the window is open. `key` and `floor` name the age that is judged. Optional: `min_n`, `unit`, `cohort_label`.

## campaigns

Which campaign to scale, keep or cut, by rule.

```json
{"reuse":{"label":"D7 retention","floor":10},"max_cost":25000,"currency":"KRW",
 "rows":[{"name":"Search","k":96,"n":420,"spend":480000,"cohort":{"k":22,"n":96}}]}
```

`k` of `n` is the first stage (sign-ups of visits), `cohort` the reuse of that campaign's own people. `reuse` takes `floor` (a minimum) or `goal` (a target). Optional: `currency_unit`, `unit`, `den_unit`, `stage`, `min_n`.
The newest week of spend never has a closed cohort, so the two usually come from different weeks. Give the cohort its own spend (`"cohort":{"k":22,"n":96,"spend":455000}`) and the cost per retained user uses it. Without it the chart divides today's cost per result by the cohort's rate, which is an estimate; say so.
When the team's goal is a cost per something later than the first stage, add `"result":{"label":"Cost per first order","goal":12000}` and `"results":40` per row: the cost gets its interval, and a row whose whole interval is over the goal is cut without waiting for its cohort. This also settles a campaign with zero results.
By itself: holds the call without spend or without the campaign's own cohort and says what is missing. Do not write a call the chart did not make.

## interval

A rate with its uncertainty and its distance to a line; segments against the rest.

```json
{"label":"7-day reuse rate","rows":[{"name":"Signed up 11/13-19","k":7,"n":40,"unit":"users","approx":"kn"}],
 "lines":[{"label":"Floor","value":10,"kind":"floor"}],"compare":"rest","second":"Activation CVR"}
```

`compare`: `"rest"`, or `{"k":..,"n":..,"label":".."}` for a fixed reference. `second` with `k2` per row draws a hollow dot on the same denominator, so a segment that wins the first stage and loses the next stands out; `first` names the key. Optional: `min`, `max`, `decimals`, `min_n` (100), `"sort": false`.
By itself: each row is compared with the sum of the other rows, never with a total that includes it, with intervals widened for the rows compared; rows are ranked by value; a row that holds half of the numerator is named as a concentration risk.

## delta

The difference of two groups or two periods across several metrics, against 0. With `"sides":["A","B"]` each row also shows both rates with their counts, so no table has to repeat them.

```json
{"label":"B minus A","sides":["A","B"],"rows":[{"name":"Purchase CVR","a":[484,10100],"b":[551,10850],"note":"primary metric"}],"decimals":2,
 "lines":[{"label":"Practical margin","value":0.5,"assumed":true}]}
```

`a` is the base. `assumed` marks a margin the team did not set. Comparing two periods of one group, add `"design":"periods"`: the checker and the ledger then do not treat the report as an A/B test.
When the metrics have different lines, give each row its own instead of `lines`: `"goal":2` for the smallest difference worth it, `"limit":0.5` for a guardrail (negative when a fall is the harm). The line is drawn on that row only.
By itself: a difference whose interval includes 0 stays grey. From six rows on (days, segments) a row says only where its interval lies. The smallest difference the sample could detect is worked out for one comparison (5%, 80% power), so it is smaller than what `stats.py mde --comparisons` prints.

## decision_rule

The rule of an experiment, written before its result. For a full report: in a brief the decision threshold says the same.

```json
{"metric":"Purchase CVR","direction":"up","boundary":"+10% relative","alpha":0.05,"planned_n":28000,"set_on":"2026-12-04","set_by":"PM",
 "checks":[{"kind":"quality","name":"SRM","pass":true},{"kind":"success","name":"Purchase CVR","pass":null},{"kind":"guardrail","name":"Refund requests","pass":false}]}
```

`kind`: `quality` (SRM, logging), `success` (the goal metric), `guardrail` (must hold before shipping; a failure gives `hold`), `deterioration` (harm that ends the test whatever the goal metric does; a failure gives `bad`); `detail` per check. While the test runs, add `"running_until":"Dec 20"` (the day the result is read, the same day the threshold names) instead of failing a quality check. Give `alpha` only when the plan states it; without it the chart shows 0.05 as assumed. Fields you leave out are not shown.
Macros do not work inside a chart spec. Write numbers in `name`, `note` and `detail` as plain text.
By itself: derives the verdict from the checks, and the checker fails a verdict that differs. Without `set_on` it gives a conditional go at most.

## dumbbell

One metric across two groups or two points in time.

```json
{"label":"Checkout completion","a_label":"Before","b_label":"After","rows":[{"name":"Mobile","a":[5130,9089],"b":[4543,9248]}]}
```

## slope

Change in mix shares between two points in time.

```json
{"label":"Device share","unit":"users","a_label":"Oct","b_label":"Nov","parts":[{"name":"Mobile","a":157784,"b":156002}]}
```

## stack

Shares of a whole, one bar. Five parts at most; four or fewer read best. Group the small ones into "other".

```json
{"label":"WAU mix","unit":"users","parts":[{"name":"New","value":210},{"name":"Returning","value":4}]}
```

## spark

The trend of the same metric as the big number of a key-number card: `{"values":[41,145,214],"line":150}`. It is decoration, so write the values as text too. Eight values or more, or `"band":"auto"`, draw a line with its natural limits.

## segment tables

`funnel_small`, `step_table`, `stage_mix` and `opportunity` read one shape. Write it once and point the four at it.

```html
<script type="application/json" data-set="channels">
{"segment_label":"channels","steps":[{"name":"Visit","unit":"devices"},{"name":"Sign-up","unit":"users"}],
 "parts":[{"name":"Search ads","values":[420,96]},{"name":"Non-ad","values":[1400,198]}]}
</script>
<h3 data-claim></h3>
<script type="application/json" data-chart="step_table">{"from":"channels","sub":"Nov 27 to Dec 3"}</script>
```

| Kind | Question | By itself |
|---|---|---|
| `funnel_small` | Does every segment leak at the same step | Draws segments with 100 or more at the first step and names the ones left out |
| `step_table` | Which segment converts above or below the average, at which step | Marks a cell only when its interval, widened for the column, is clear of the average; under 30 it shows counts only |
| `stage_mix` | Which segment survives deeper | Five parts at most. `attribution` says how a person is assigned to a segment |
| `opportunity` | How much a step is worth if it converted like its best segment | Says it is simple arithmetic and an upper bound; names no best segment unless it has 100 at the step, 25 events and a clear interval. `outcome` picks the last step counted |

## tree

A north star as a chain of inputs on one cohort.

```json
{"cohort":"Nov 20-26","nodes":[{"name":"Visits","value":3050,"prev":3200},{"name":"Sign-up","k":244,"n":3050,"prev":[256,3200]}]}
```

Optional: `floor`, `unit`, `detached` per node; `north`, `prev_cohort`.
By itself: shows each input's share of the change. A node whose denominator is not the count of the step before it stops the build.

## portfolio

Experiments planned or running, with what each still lacks.

```json
{"weekly":400,"rows":[{"name":"Onboarding","hypothesis":"...","goal":"D7 retention","rule":"...","base":14.2,"mde":3.8,"state":"planned","due":"2027-01-10"}]}
```

`state`: `planned`, `running`, `done`, `overdue`; `result` when done. `base` in percent, `mde` in percentage points.
By itself: names the empty cells and computes the sample and weeks each test needs.

## switch

One chart at several levels (all, one campaign, one device) behind tabs. Give every option the same kind and frame.

```json
{"label":"D7 retention","id":"d7","default":0,"options":[
  {"name":"All","kind":"line_ci","spec":{"label":"All","unit":"%","points":[{"x":"W1","k":29,"n":244},{"x":"W2","k":31,"n":250}]}},
  {"name":"Ads","kind":"line_ci","spec":{"label":"Ads","unit":"%","points":[{"x":"W1","k":2,"n":40},{"x":"W2","k":3,"n":55}]}}]}
```

The reading strip and the card title describe the default panel, because only that one prints. A grain of time is `periods`, not a switch.
