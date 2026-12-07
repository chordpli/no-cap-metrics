# Screen rules

Read in step 6 (writing the body and rendering) and step 7 (checking).
The template (`assets/template.html`) already sets layout and color. This document covers what goes into the template's fields, how to choose charts, and what to check when you open the report.
Do not touch the CSS. Write only the body fragment. IDs in parentheses are entries in `references/knowledge/`.

## Contents

| Section | When |
|---|---|
| 1. First screen | When deciding what goes on top |
| 2. Template structure | When filling the skeleton |
| 3. Status, confidence, certainty | When writing badges and tags |
| 4. Number formats | When writing rates and changes |
| 5. Choosing charts | When deciding whether a chart is needed |
| 6. Chart specs | When filling the fields of a spec |
| 7. Color | When you want to change colors |
| 8. Narrow screens, dark mode, print, languages and fonts | When changing the template |
| 9. Opening to check | After `scripts/check` passes |
| 10. Spacing | When laying out boxes or adding baselines |
| 11. Term tooltips | When adding terms or changing tooltips |
| 12. Switching time grains | When you receive daily, weekly or monthly data |
| 13. Role chips | When changing the role chips or adding role-specific blocks |

## 1. First screen

Readers scan before they read (U02). The verdict, three key numbers and the decision must fit on the first screen without scrolling (U01, U04).

| Block | What | Why here |
|---|---|---|
| Verdict `#verdict` | One badge, one conclusion line, one or two reason sentences | The eye starts at the top left (U03). The largest text is here and nowhere else (U09) |
| Key numbers `#kpis` | Three cards. Value, change, n, confidence | Raise only numbers that change the decision. More options slow the judgment (U07) |
| Decision `#decision` | One recommendation sentence, up to three reasons, threshold, up to five next actions | After the numbers, the reader's next question is "so what" |

- In a 1440x900 window, the verdict, the three key numbers and the recommendation sentence of the decision box (`.reco-line`) must fit within 810px. A real browser window is shorter by the address bar and tabs, so the visible height is about 810px.
- Reasons, threshold and next actions continue right under the recommendation sentence. The bottom of the whole decision box (`decisionBottom`) is a reference value and does not warn.
- `fitsFirstScreen` from `window.__reportCheck()` answers by this rule. It is `true` if `recoBottom` is at or below the limit height (`firstScreenLimit`, the smaller of the window height and 810).
- At 1024x768, it is enough to see the verdict, the three cards and the one recommendation sentence. `recoBottom` must be less than the window height.
- If it overflows, do not shrink text. Move content down to later sections. Shorten in this order: key-number lines that wrapped to two lines, the reason sentences, the reasons line.
- The only emphasis is the verdict line. Bold and color in many places emphasize nothing (U10, U12).

Put definitions, tables and calculation steps in later sections or collapsible blocks (`details`) (U05, U06).

`scripts/check` estimates line widths in the first three sections and reports, as an info line, where in px the recommendation sentence and the bottom of the decision box will land. It warns when the recommendation sentence passes 810px, and points to key-number lines that wrapped to two lines, with line numbers.
The change, n and confidence lines of a key-number card should be one line each. At 1440 wide one line is 311px. For Korean reports (lang=ko) that is about 40 characters of mixed text with numbers and spaces, about 33 for mostly Hangul, and about 30 for the confidence line, which is narrower because of the bar graphic. Other languages are measured on their own (see "Languages and fonts" in section 8).
When one line of one card wraps to two, all three cards grow by about 20px together. In two reports where all three lines stayed on one line (commerce, ab), the recommendation sentence ended at 592px and 531px.
The estimate uses glyph widths measured with the macOS system font. A different font shifts it by a line or two, so the browser's `__reportCheck()` is final.

The three key numbers are not the first three in the metric list.
Pick what the decision uses: one number that supports the verdict, one that looks good but should not be trusted at face value, one whose cause is unknown.

## 2. Template structure

`python3 -I scripts/fill.py --skeleton --lang <code>` prints the skeleton below. Fill every double-bracket slot.
Bracketed instructions are placeholders to replace with text. Anything in double braces that starts with an English name (`r num/den`, `d before>after unit`) is a macro; put only numbers in it.
`python3 -I scripts/fill.py <body> --dry` shows what each macro becomes and any placeholders left, with line numbers.

| Section | id | Required | Rule |
|---|---|---|---|
| Header | `header.top` | Yes | One `h1`. Period, data, date written |
| Verdict | `#verdict` | Yes | Same `data-status` value on the section and the badge |
| Key numbers | `#kpis` | Yes | Exactly three `article.kpi` |
| Decision | `#decision` | Yes | One `.reco-line`, up to three `.reco-why li`, one to five `.next li` |
| Measurement conditions | `#conditions` | Yes | Decision served, scope, period, unit of count, data, missing |
| Funnel | `#funnel` | Optional | Only for data with stages. Otherwise delete the section and its link in `nav.jump` |
| Metrics | `#metrics` | Yes | Up to five `article.metric` per group (`.group`) |
| Interpretation traps | `#traps` | Yes | Each card has what it shows, what we can say, how to check |
| Gaps and next experiments | `#gaps` | Optional | Empty views and experiment sample sizes. Otherwise delete the section and its link in `nav.jump` |
| Sources | `#sources` | Yes | The `cite` macro builds the rows |

- The first three sections of `main` must be verdict, key numbers and decision, in that order. `scripts/check` checks the order.
- In each section, one `.takeaway` line under the `h2` is that section's conclusion (U23, U36).
- Metric card `id`s start with `m-`, trap card `id`s with `t-`. A metric card's tag (`.tag`) links to the trap it is tied to.
- On a metric card whose value is a rate counted in units (how many of the people or devices), write the 95% confidence interval of the latest value with `{{ci k/n}}` or `{{rule3 n}}`. Do not use this interval for rates that are not counts, such as shares of money or time.
- Even with only one or two metrics, keep `#metrics` and `#traps`. If there are no traps, write the checks you made as "confirmed" cards.
- Fold the "definition" in a card into `details`. Write numerator, denominator, period and unit of count.

## 3. Status, confidence, certainty

The three say different things. Do not mix them.

| Mark | What it says | Values | Where |
|---|---|---|---|
| Status `data-status` | Result compared with the baseline | `good`, `warn`, `bad`, `hold` | Badges on verdict, key numbers, metric cards |
| Confidence `data-level` | How far the number can be trusted | `high`, `mid`, `low` | `.kpi-conf` on key-number cards |
| Certainty `.certainty` | How far the interpretation is confirmed | confirmed, suspected, possible | Interpretation trap cards |

Do not convey status by color alone (U26, U28). Every badge shows a shape and a word together.

| Value | Shape | Example words |
|---|---|---|
| `good` | Circle | Go, above floor |
| `warn` | Triangle | Conditional, above floor but mostly new users |
| `bad` | Square | Stop, below floor |
| `hold` | Hollow diamond | No call yet, sample too small, cause unknown |

- Write badge words that fit the data. `scripts/check` fails a badge with no word.
- Write confidence as a three-segment bar with the words "Confidence high", "Confidence medium", "Confidence low", and add a one-line reason. The grading rules are in section 9 of `references/stats-checklist.md`.
- Write the meaning of the certainty words in one line at the end of the interpretation traps section. Each reader reads the words differently (W51).
- Do not stop at painting good numbers green. If the floor is passed but the number is hard to trust, it is `warn` or `hold`.

## 4. Number formats

`scripts/check` checks that every rate in the report is one of the kinds below. Do not set attributes by hand. Use macros.

| Kind | Macro | Output text | What the checker checks |
|---|---|---|---|
| Measured rate | `rn 210/1546 devices` | 13.6% (210/1,546 devices) | The value recomputed from numerator and denominator, and that the denominator is visible in the same card |
| With interval | `rci 210/1546 devices` | 13.6% (210/1,546 devices, 95% CI 12.0–15.4%) | Same as above |
| Value only | `r 210/1546` | 13.6% | The denominator must appear separately in the same card or paragraph |
| Back-calculated | `rn ~16/~480 devices` | 3.3% (≈16/≈480 devices) | Same as above. The back-calculation mark (`data-approx`) is used by the certainty check |
| Change | `d 248/~2362>318/1546 %p` | +10.1 pp | The difference recomputed from the before and after values |
| Interval of a difference | `dci 248/~2362>318/1546` | +7.7–+12.5 pp | That its kind is an interval |
| Reference number | `ref floor 10%` | 10% | That its kind is in the list |

Write macros inside double braces. The full list and the `ref` kinds are in the `python3 -I scripts/fill.py` help.
Put `~` before numbers obtained backward from a rate. Numerator only is `~5/57`, denominator only `248/~2362`, and a number that is not a fraction is `d ~2362>1546 %`.
The output text above is the English format. Other languages use their own decimal mark, separators and units from `locales/<code>/strings.json`.

Write every % in the text with a macro. Which % gets which macro follows the table below.

| Kind of % | How to write it | Example |
|---|---|---|
| Measured rate | `r`, `rn`, `rci` | `{{rn 29/244 users}}` |
| Change between two values | `d`, interval of the difference `dci` | `{{d 244/3050>408/2400 %p}}` |
| Intervals and upper bounds | `ci`, `rule3` | `{{ci 408/2400}}` |
| Target, baseline, assumption, computed value, quote | `ref <kind>` | `{{ref floor 10%}}`, `{{ref param 0.5%p}}` |
| Statistical constants | As is | 95% confidence interval, 95% upper bound, one-sided 95%, 95% confidence level, significance level of 5%, power of 80% |

Write statistical constants as is only in the forms the checker exempts: "95%" followed by confidence interval, interval, upper bound, lower bound or confidence level, or a % that follows confidence level, power, significance level, one-sided or two-sided ("power of 80%", "one-sided 95%"). The exempt patterns per language are `check.stat_const` in `locales/<code>/strings.json`.
The % in the glossary and sources sections is not checked.

- Right-align numbers and keep decimals consistent (U22). Put `class="num"` on numeric table cells and their header cells. The template handles tabular figures (`tabular-nums`).
- Give changes a sign (+, −). The `d` macro adds it. Do not signal better or worse by color alone; add a badge label or words such as "the bad side".
- Fold tables longer than five rows into `<details>` and write the conclusion in the summary line.
- Wrap wide tables in `<div class="table-wrap">`. On narrow screens the first column stays fixed while scrolling sideways, and a shadow at the right edge shows there is more.
- Korean reports (lang=ko): `fill.py` glues a Korean particle right after a closing parenthesis or % with U+2060 (word joiner) so the particle does not wrap to the next line alone (`check.particle_glue` in `locales/ko/strings.json`). Editing the finished file by hand loses this. Particles are written attached (standard spacing, `references/writing.md` section 13); the joiner only keeps them from wrapping.
- Write values right next to the chart (U34). Do not leave readers estimating values from bars.
- If the denominator is under 10, drop the percentage and write only counts (U35).
- If a received rate matched when recomputed from numerator and denominator, write it with `rn`. Only when the denominator stays unknown, write `ref reported` and add "n unknown". Confidence is then low.
- Link principle IDs with the `src S20` macro. It becomes a link to that row of the sources table.

## 5. Choosing charts

Add a chart only when the comparison is visible at a glance. Show a single number as large text, not a chart.

| What to show | Shape | Command | Where |
|---|---|---|---|
| Trend of a rate over periods (conversion rate, reuse rate, checkout completion rate) | Dots and a line with a 95% confidence interval band | `line_ci` | Metric card |
| Period comparison of countable amounts (revenue, orders, visits, cost) with floor and target | Vertical bars | `bars` | Metric card (`article.metric`) |
| Year over year (YoY) | The same period last year as hollow gray dots and a dashed line over this year | `yoy_overlay` (line for rates, bars for amounts) | Metric card or full-width card |
| One metric across two groups or two points in time | Dumbbell joining two dots | `dumbbell` | Full-width card |
| Change in mix shares (channel, device) | Slope joining two ends, or a 100% single-row bar | `slope`, `stack` | Full-width card |
| Counts and conversion rates by stage | Horizontal bar table | `funnel` | Full-width card (`div.card`) |
| A rate with its uncertainty and distance to the baseline | Dot and whiskers | `interval` | Full-width card |
| Two-group differences across several metrics with their uncertainty | Dots and whiskers against 0 | `delta` | Full-width card |
| Shares of a whole | Single-row bar | `stack` | Any card |
| Trend in a key-number card | Small bars | `spark` | Key-number card |
| One metric by day, week, month, quarter, year | Grain tabs with a line or bars | `periods` | Full-width card (section 12) |

Metric cards are narrow, so only `bars` and `stack` fit. Table-shaped charts (`funnel`, `interval`, `delta`) squeeze the text.

- Draw a rate with a wide interval from a small sample as an `interval`, not a bar. Bars make the value look certain.
- Draw the two groups of an experiment as a difference with `delta`. Whether the interval contains 0 is visible at a glance. For per-group values, draw `bars` with the group names in `x`.
- One axis only. Put two metrics with different units in separate cards, side by side as small charts of the same frame (U31, U32).
- More than five slices: group the small ones into "other". `stack` rejects six or more slices.
- With only two periods, you may write before and after values in text without a chart. `spark` is decoration, so write the values as text in the card (U33).
- `spark` draws only the trend of the same metric as the big number. If the big number is a share and the spark draws counts, it reads as if the share moved that way.

Bars and funnels start at 0 (U53). To show a difference more clearly, draw dots or intervals (`interval`, `delta`) instead of bars.
Only the last period has the series color and earlier periods are gray, so the latest value is seen first (U11).

Honest charts (U53–U60)

- Draw trend charts from the first period in the data. If you left out periods, give the reason in the caption (U54).
- Write the unit, period and unit of the denominator for every chart, in the caption or the line under the title (U55).
- Draw values from small samples as dots and intervals rather than bars. Judge the difference between two values by the interval of the difference, not by overlap of each one's interval (U57, U58, T03). Do not use charts that draw separate intervals per group and leave the reader to judge by overlap.
- When drawing a mean (revenue per visitor), check the maximum and the median, and if extreme values pulled the mean, say so in the card (U60).
- Do not add decoration that carries no data (shadows, 3D, background images).

If you need a figure the template lacks, such as a funnel, a cohort heatmap or a metric tree, use the same-named form in the diagram-design skill as a reference, but follow 12px minimum text and this template's typeface and color rules first. Check color and legend rules against the dataviz skill.
Bar charts have no grid or ticks, only value labels and baselines (U29, U14). Only interval charts put ticks underneath.
Put names next to the marks instead of a legend (U30).

### Chart titles

Readers look at a chart's title most and remember it best (U36). So directly above a chart, write a sentence saying what the chart shows, not a label.

| Where the chart sits | What acts as the title | Label |
|---|---|---|
| Metric card (`article.metric`) | `.metric-read` directly above the chart. Its first sentence is the finding | The `h4` is the metric name. It helps find the metric in the list |
| A single full-width card (`div.card`) | The card's `h3`. Write it like "The 7-day reuse rate interval of the latest cohort sits entirely below the floor" | Put the metric name inside the sentence |
| Cards placing charts of the same frame side by side | The section's `.takeaway` states the finding | Each card's `h3` is the name of the group or period |

`scripts/check` warns when the `h3` of a single card with a chart does not end as a sentence.

Bars must start at 0 for length to state the value (U53). So small changes in a rate get flattened in bars, and sharp bar ends read as if there were no interval (U57, U58).
Draw rate trends with `line_ci`. Its vertical axis does not start at 0, so state the bottom of the axis in text ("The vertical axis starts at 4.5%").
Draw as bars only amounts that make sense when added. `scripts/check` warns about bar charts that hold rates as "rate trend drawn as bars". `periods` looks at the metric kind and picks lines for rates and bars for amounts.
To compare several groups side by side, lay out small charts on the same axis (U32).

## 6. Chart specs

Write a spec like the one below in the body fragment, and `scripts/fill.py` replaces it with a chart. Do not compute coordinates by hand.

```html
<script type="application/json" data-chart="bars">
{"label":"Sign-up CVR","unit":"%",
 "points":[{"x":"11/20–26","value":10.5,"k":248,"n":2362,"approx":"n"},
           {"x":"11/27–12/3","value":20.6,"k":318,"n":1546}],
 "lines":[{"label":"Floor","value":10,"kind":"floor"},{"label":"Target","value":40,"kind":"target"}]}
</script>
```

| Shape | Required fields | Optional fields |
|---|---|---|
| `bars` | `x` and `value` in `points` | `label`, `unit`, `decimals`, `lines`. For rates, set `unit` to `%` and give `k` and `n` per point (then `value` may be left out). `approx` if there are back-calculated numbers. If a value is missing, set `value` to `null` and add `note` |
| `funnel` | `name` and `value` in `steps` | `unit`, `note`. Stages from a different cohort use `detached` and the denominator `of` |
| `interval` | `name`, `k`, `n` in `rows` | `unit`, `note`, `approx`, `lines`, `min`, `max`, `decimals` |
| `delta` | `name`, `a`, `b` in `rows`. `a` is the baseline (control group, previous period), and both are `[numerator, denominator]` | `label`, `note`, `decimals`, `max` |
| `stack` | `name` and `value` in `parts` | `label`, `unit`, `total` |
| `spark` | `values` | Baseline `line` |

- The `kind` of `lines` is `floor` (dashed), `target` (solid), or `benchmark` (industry value).
- If you give `k` and `n` to rate bars, `n=1,546` prints under the bar. If not, "n unknown" prints.
- `approx` marks the back-calculated side. `"n"` is the denominator, `"k"` the numerator, `"kn"` both. Under bars it prints `n≈480`; tables and tooltips print `≈16/≈480` with "numerator and denominator back-calculated"; interval charts print it under the row name.
- `bars` also builds a "Show as table". `funnel`, `interval` and `delta` are tables themselves.
- The `label` of `funnel`, `interval` and `delta` is not shown on screen; it goes in only as the name screen readers read. Write the visible title as the card's `h3`.
- To render a fragment on its own, run `python3 -I scripts/charts.py bars '<json>'`.

`bars` thins out its labels so text does not overlap. Every value left out is in "Show as table".

| What | Rule |
|---|---|
| Value labels | Four points or fewer: on every bar. Five or more: only first, last and maximum |
| Wide values | If a value is wider than one bar slot, only first and last |
| Horizontal axis names and n | If they do not fit in one slot, only the first and last slots |
| When overlapping a baseline | If a baseline crosses the text box of a value label, move the label above the line |

The width of one slot is estimated as the narrowest metric card (276px inside) minus the space for baseline names, divided by the number of bars.
Chart text sits as HTML outside the SVG, so it renders at 12px however wide the card is. Do not put `<text>` inside an SVG that stretches with width; on narrow screens the text shrinks with it.

Hovering over a bar shows a native browser tooltip (`title`) with the value, numerator and denominator.
Do not add more complex interaction. Reports are often printed or shared as screenshots, so the visible text must say everything.

## 7. Color

- Use series colors only on marks (bars, dots). Text uses only text colors (`--ink`, `--ink-2`).
- Draw a single series in one blue (`--s1`). Earlier periods for comparison and axes are gray (`--mute`, `--axis`).
- Only `stack` slices add colors, and the order (`s1` to `s5`) does not change. The order guarantees separation for color vision deficiency.
- Status colors (`--good`, `--warn`, `--bad`, `--hold`) are only for badges, the left stripe of the verdict, and the guardrail warning line. Do not swap them with series colors.
- Do not put colors outside the template's set into the body fragment (U70).

The color system is one tone. Series and status colors sit on one OKLCH lightness step with matched chroma, so no color stands out alone (U62, U63).
The largest painted status color is the left stripe of the verdict, and only that (U66).

| Token | Light | Dark | OKLCH (light) |
|---|---|---|---|
| `--s1` blue | `#4384d5` | `#5294e6` | L 0.61, C 0.14 |
| `--s2` orange | `#c5652d` | `#d6743d` | L 0.61, C 0.14 |
| `--s3` teal | `#0a978b` | `#02a99b` | L 0.61, C 0.14 |
| `--s4` yellow | `#b88a06` | `#c39308` | L 0.66, C 0.14 |
| `--s5` magenta | `#c05c8c` | `#d16b9b` | L 0.61, C 0.14 |
| `--good` | `#269e5f` | `#54c57a` | L 0.62, C 0.14 |
| `--warn` | `#bb7e05` | `#de9c31` | L 0.64, C 0.13 |
| `--bad` | `#b6322d` | `#d9544b` | L 0.52, C 0.17 |
| `--hold`, `--mute` | `#8a8a8a` | `#8f8f8f`, `#757575` | Neutral |

Contrast and separation are measured with the dataviz palette validator. Surfaces are `#ffffff` and `#191919`.

| What | Standard | Light | Dark |
|---|---|---|---|
| Text on background | 4.5:1 or more (U27) | `--ink-2` 5.74:1 | `--ink-2` 6.4:1 |
| Series colors on surface | 3:1 or more | 3.15:1 to 4.08:1, all five pass | 5.26:1 or more |
| Adjacent series pairs, red-green color vision deficiency | ΔE 8 or more | 12.7 | 13.1 |
| Adjacent series pairs, normal color vision | ΔE 15 or more | 19.2 | 19.9 |
| Status colors on surface | 3:1 or more | 3.42:1 or more | 4.45:1 or more |
| `--good` and `--bad`, red-green color vision deficiency | ΔE 8 or more (U72) | 9.6 | 11.1 |

- The second to fifth `stack` slices on light screens, which fell short of 3:1 (2.05:1 to 2.88:1), now all pass 3:1.
- Every pair among the first three series passes (red-green ΔE 12.8, 12.7). For figures where any two colors may touch, such as scatter plots, use only three series.
- `--good` and `--warn` (red-green ΔE 7.2), and `--good` and `--hold` (5.3), are close in color alone, and the badge shape and word separate them (U26, U28).
- Series colors in the same hue family as a status color (`--warn` and `--s4`, `--good` and `--s3`) are close. Status colors are not used in charts and series colors are not used in badges, so they never appear in the same place.

<details><summary>Why it changed, with before and after values</summary>

- Before: the OKLCH lightness of the light-screen series colors ranged from 0.59 (blue) to 0.78 (yellow), so only blue was dark and yellow faded into the white surface (U62, U67). Status colors had chroma 0.17–0.21, stronger than the series colors.
- After: one lightness step (L 0.61) and one chroma (C 0.14). Only the yellow family (`--s4` L 0.66, `--warn` L 0.64) stays lighter because of the dark yellow problem (U64). `--warn` is slightly darker than `--s4` so it reaches 3:1 on the gray surface of the guardrail line (`#f3f3f3`) too.
- Dark screens are chosen separately, not inverted. Series colors are L 0.66 and status colors lighter still, for more contrast (U65).
- Bad was lowered from pure red to a dark red (L 0.52), and good was turned toward blue (h 155), raising red-green separation from 4.0 to 9.6 (U71, U72).
- Badge marks are mixed 12% darker on light screens (`--shade`) so they pass 3:1 against the pale badge background.
- Old values (light): `--s1 #257de0`, `--s2 #f47230`, `--s3 #00b894`, `--s4 #f2a600`, `--s5 #ee7fac`, `--good #0aac23`, `--warn #fbb315`, `--bad #dc3c3d`. Dark-screen status colors used to equal the light-screen values.

</details>

To change colors, change only the variables in `:root`, and change only the hue within the same tone. Run the validator again on both surfaces after the change.
The 2px gap between `stack` slices keeps neighboring colors from bleeding, so do not remove it (U68).

## 8. Narrow screens, dark mode, print

The template handles these. When writing the body fragment, only follow the points below.

- Do not add `style` that sets width or font size. Below 860px, cards and the decision box stack in one column. `scripts/check` fails text set smaller than 12px.
- Wrap wide tables in `<div class="table-wrap">`. Instead of cells getting narrower, the table stays wide and scrolls sideways only inside it.
- Put `class="num"` on numeric table cells. They do not wrap. Rate notation inside tables (made by macros) does not break in the middle either.
- Do not name colors in text. Not "the red bar" but "the bar for the last week". Colors differ in dark mode and print.
- The "Display" button in the header cycles through auto, light and dark. You can also open with `#theme=dark` at the end of the URL.

Text in table cells does not break inside words. Only words longer than the cell break, so they do not overflow.

When printed, it switches to light colors and drops the buttons and the jump bar. Cards are not split across pages.

### Languages and fonts

- The template sets `<html lang>` from the report language.
- Font stack per language:
  - ko: Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR
  - ja: Hiragino Sans, Yu Gothic UI, Meiryo, Noto Sans JP
  - zh: PingFang SC, Microsoft YaHei, Noto Sans SC
  - Latin scripts (en, fr, de and others): the system-ui stack
- Line breaking: ko uses `word-break: keep-all`. ja and zh use `line-break: strict` and break between characters. de and fr use `hyphens: auto`.
- The 810px first-screen rule (section 1) is measured per language.
- Text length limits per language are in `check.limits` of `locales/<code>/strings.json`.

## 9. Opening to check

`scripts/check` looks only at text and structure. Overlap and overflow show only when you open the report.

1. Start `python3 -I -m http.server 8731 --bind 127.0.0.1` in the background from the report folder. Browser tools often block `file:` URLs.
2. Open `http://127.0.0.1:8731/<file name>` at 1440x900 and call `window.__reportCheck()`.
3. Take screenshots of the first screen and the metrics section and read them.
4. Repeat in dark mode (`#theme=dark`) and at 390x844.
5. Stop the server and delete the screenshots.

Values `__reportCheck()` returns

| Value | Pass condition |
|---|---|
| `overflowX`, `wide` | 0 and an empty list. Names of elements that went off screen appear in `wide`. Sideways scrolling inside a table wrapper is not counted |
| `fitsFirstScreen` | `true` at 1440x900. `recoBottom` is at or below `firstScreenLimit` (the smaller of the window height and 810). `decisionBottom` is a reference value |
| `recoBottom` | Less than the window height at 1024x768. The one recommendation sentence is visible |
| `kpiWrapped` | The number of key-number lines that wrapped to two lines. The first place to shorten when it overflows |
| `minTextPx`, `smallText` | 12 or more, and 0. The smallest rendered text size and the number of text items under 12px |
| `textOverlap`, `overlapAt` | 0 and an empty list. The number of overlaps between text of different elements and the first 5 pairs (including labels outside SVG) |
| `tightGaps`, `tightAt` | 0 and an empty list. The number of boxes closer than the section 10 rule and the first 5. `card y 0<16` means the gap under a card is 0px |
| `terms`, `termsPerSectionMax` | The number of wrapped terms and the most underlines in one section. If a section has more than 10, shorten sentences or replace terms with plain words (section 11) |
| `termEmptyDef`, `tipOut`, `tipOutAt` | 0, 0 and an empty list. Tooltips with empty definitions, and the number of tooltips that went outside the window when shown for each term, with the first 5 |

What to look for in screenshots

- When you squint, whether the verdict line, the three numbers and the recommendation sentence remain (U16).
- Whether bar value labels, baselines and horizontal axis names overlap. If they do, shorten the x names or group periods.
- Whether badge words show without wrapping. If long, shorten the word.
- Whether gray bars and baselines stand out from the background in dark mode.
- At 390 wide, whether funnel rows stack and stay readable, and whether tables break in the middle of a number or word.

Without a browser tool, go as far as passing `scripts/check`, and tell the user what to open and check (whether the decision is visible on the first screen, dark mode, narrow screens).
Console errors must be 0 too. The template loads no outside resources, so an error comes from something put into the body fragment.

## 10. Spacing

When boxes touch, borders overlap and two cards read as one. Use only the six spacing tokens.

| Token | Value | Where |
|---|---|---|
| `--space-1` | 4px | To set a chart, tag or collapsible block one step further apart inside a metric card |
| `--space-2` | 8px | Between badge and verdict line, between lines inside a metric card |
| `--space-3` | 12px | Between blocks inside a card (title, chart, table, collapsible block), between verdict and key numbers |
| `--space-4` | 16px | Between cards (key numbers, decision, metric card grid, traps, cards stacked inside a section) |
| `--space-5` | 24px | Between groups (`.group`) inside a section |
| `--space-6` | 40px | Between sections (`.block`) |

- Inside a card, `.card>:not(:first-child)` sets the top margin to 12px. A collapsible block (`details`) under a chart (`figure`) falls under this too.
- When cards, tables and measurement conditions follow each other inside a section, leave 16px. Do not override with `margin:0` in the body fragment.
- Do not add values that are not multiples of 4 (10px, 22px). Replace them with tokens.

Interval charts and difference charts

- Align the row name, figure and value on one center line. If the row name sits on top and the figure in the middle, the eye loses track of which row a value belongs to.
- Give the value column only the width its content needs, and give the remaining width to the figure (figure 60%). A wide value column leaves space between figure and value and pushes the figure left.
- Interval descriptions in difference charts wrap to two lines at most (value column minimum 17em).
- If baseline labels overlap in the narrowest figure column (230px, on a 320-wide screen), `charts.py` moves one down a line. `scripts/check` checks hand-written labels for overlap by the same rule.
- If more than three baselines crowd together, lines get long, so move one into a legend or a table.

## 11. Term tooltips

Industry terms are explained in dotted-underline tooltips, not in the body. Term explanations that used to take a whole paragraph move out of the sentence, so sentences get shorter.

- `fill.py` wraps the "find" words from the glossary of the report language (`locales/<code>/glossary.md`) in `<span class="term" tabindex="0" data-term data-en data-def>`. Do not write these by hand in the body fragment.
- The same term is wrapped only once per section (`section`), at its first occurrence. The header (`header`) counts as a section too. From the second occurrence in the same section there is no underline.
- Longer words are matched first ("interval of the difference" before "interval"). Words with letters attached in front are not wrapped; suffixes attached after are allowed (in Korean reports, particles).
- Not wrapped: number macro output (`.ratio`, `.delta`, `data-ref`), charts and SVG, links, code, `summary`, quotes, the sources section, the glossary section.
- The tooltip shows on hover, keyboard focus, or click. Clicking elsewhere or Esc closes it. Near the window edge it is pushed inward, and if there is no room below it shows above.
- One tooltip (`#term-tip`, `role="tooltip"`) is shared, and the shown term gets `aria-describedby`. Width is up to 280px, text 12.5px, background `--ink` and text `--surface`, so it inverts in dark mode.
- The glossary section at the end is a collapsible block "N terms". When printing, tooltips are hidden and this box is expanded.
- `scripts/check` reports tooltips with empty definitions and terms not wrapped at their first occurrence in a section. Whether tooltips go outside the window is checked by `tipOut` in `__reportCheck()`.

## 12. Switching time grains

When you receive daily data, regroup it into weeks, months, quarters and years and show it as tabs. `scripts/periods.py` does the calculation and `stats.py period --spec` builds the spec.

```bash
python3 -I scripts/stats.py period --csv daily.csv --date date --k orders --n visitors --spec --label "Purchase conversion rate" > cvr.json
```

```html
<script type="application/json" data-chart="periods">
{"label":"Purchase conversion rate","unit":"%","grain":"day","default":"month","id":"cvr",
 "points":[{"d":"2026-11-01","k":420,"n":9800}],
 "events":[{"d":"2026-10-15","label":"Checkout screen change"}]}
</script>
```

- There are five tabs: day, week, month, quarter, year. Grains the data cannot support are not removed but disabled (`disabled`, with the reason in `title`).
- `fill.py` renders a panel for each grain in advance. The template's JS only switches the visible panel. So `scripts/check` recomputes rates and changes per panel, and the default grain panel shows even with JS off.
- The day panel shows daily values (faint line), the 7-day moving average (bold line), and dashed lines with numbers for event dates. The meaning of the numbers is in the list under the chart. The other panels draw only completed periods as bars.
- Write the comparison on the line under each panel (`.period-read`). For days: day-of-week index, outliers, the last 7 days against the 7 before, and the same day of week a year earlier. For weeks, months and quarters: against the previous period, year over year (YoY), and the period in progress compared over the same number of days.
- Set the default grain (`default`) to the grain used for the verdict. Print shows only the default grain panel and its table.
- Keyboard: on the tabs, the left and right arrows move between grains. `scripts/check` checks the number of tabs, disabled tabs that disagree with the data, and whether the first visible panel is the default grain.

## 13. Role chips

| Rule | Source |
|---|---|
| The bar right under the header (`#bar`) has two rows and follows with `position:sticky`. The top row holds the role chips and the display button at the right end; the bottom row holds the section jump links. The status line appears small between the two rows only when chips are on, and at 1100px and wider it sits at the right of the jump row so the bar does not grow to three rows | U73 |
| Spacing inside the bar uses tokens. Top and bottom padding and the gap between rows are `--space-2`, between chips `--space-2`, between the "Roles" label and the first chip `--space-3`, between the bar and the body `--space-3`. Chips are 34px at 1440, and 44px below 640px and on touch screens. The jump-link underline sits `--space-2` from the bottom of the bar | U26 |
| The bar background spans the full window width, and the content inside follows the same maximum width and side margins as the body. Only when the body passes underneath (after it sticks) does it get a thin line and a shadow at the bottom | U12 |
| After it sticks, scrolling down collapses the chip row and leaves the jump row and the status line. Scrolling up even a little, or keyboard focus reaching the bar, expands it again. Bottom padding grows by the collapsed height so the body does not jump. It changes instantly, without motion | U73 |
| Jump links are drawn one step weaker than chips: small text, tabs with no border, and an underline and `aria-current="location"` on the section in view | U07, U12 |
| When a row overflows, it scrolls sideways without wrapping. Mouse drag (a click after a drag does not count as a press), trackpad, wheel and Shift+wheel, touch swipe, and keyboard (an item reached with Tab is scrolled into view) all work. The scroll bar is hidden, only the side with more content fades at the edge, and a small arrow button appears (moves 80% of a screen, hidden at the end). The pressed chip and the current section are scrolled into view from the start | U26 |
| A pressed chip is marked by a pale series-color background, a dark border, a check mark and weight. Black fill would draw the eye before the verdict stripe, so it is not used. Border contrast is 3:1 or more against both the chip background and the bar background (light 4.4, dark 6.6) | U10, U12, U28 |
| Sections, cards and blocks get `scroll-margin-top` equal to the bar height (`--bar-h`). After a jump, the target heading must not be hidden under the bar | U73 |
| When at least one chip is on, the status line in the bar reads "Marketing, Product (PM) in view (blocks that any chosen role reads), 7 blocks for other roles hidden Show all". Links opened with `#roles=` show the same, and the same sentence goes into the print header | U73 |
| The leading chips are All and the main four (leadership, marketing, product, strategy). The other five expand on the same row under "Other roles 5". If a hidden role is selected, it opens expanded | U07 |
| Each chip shows the count of that role's blocks in small text. At 0 the chip is dimmed, and its tooltip says "This data has nothing for this role to see. The gaps section lists what is needed" | U07 |
| Several roles combine as a union. "All" is exclusive: choosing a role turns it off, turning all roles off turns it on, and pressing it clears all chosen roles | U74 |
| Hidden blocks are collapsed, not removed. Each section keeps one line, "N for other roles hidden, expand", and clicking a link that points to a hidden block, or arriving at its URL, expands that section | U06 |
| The chip group is `role="group" aria-label="Roles reading this"`, and chips are `button[aria-pressed]`. Pressed chips are marked by a check mark and weight as well as color, and the status line is `aria-live="polite"` | U26, U28 |
| Below 640px and on touch screens, chips, jump links and expand buttons are 44px tall | U26 |

The status line, tooltip and labels above are the English strings. Each language takes them from `locales/<code>/strings.json`.

- The verdict, key numbers, decision, measurement conditions, the trust group, gap cards, and blocks with SRM or a guardrail flag are always shown.
- With JavaScript off, the chips are hidden and the jump links and all blocks are shown.
- Even if the bar gets taller, the first-screen rule (up to the recommendation sentence within 810px) stays the same. Do not cut text or content units.
- To check, pass a role list in the browser, like `__reportCheck(["marketing","pm"])`. With that selection it measures overflow, text overlap, empty sections (`roles.emptySections`) and the first screen, then restores the original selection.
- It also returns, after jumping to each link: headings hidden by the bar (`anchorsCovered`, `__anchorCheck()`), spacing inside the bar and between the bar and the body (`bar ...` in `tightAt`), sideways scrolling, edge marks and keyboard reach when bar rows overflow (`bar.problems`, `__barCheck()`), the hidden count (`roles.hiddenBlocks`), whether the status line shows (`roles.statusShown`), and dead links (`roles.deadLinks`, `__deadLinks()`).

## When changing the template

If you changed the template CSS, run `python3 -I scripts/selftest.py` and section 9 again.
Do not change the template for one report. If a shape is needed only for that report, express it with a table or sentences in the body fragment.
