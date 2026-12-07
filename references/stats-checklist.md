# Checklist for recomputing the numbers

Read in step 2 (recomputing the numbers) and step 4 (interpretation traps).
Do not do the math in your head. Use `scripts/stats.py`. Copying a received rate misses a wrong denominator.
IDs in parentheses are entries in `references/knowledge/`.

## Contents

| Section | Commands |
|---|---|
| 1. Put the received numbers in a table | `back` |
| 2. Give every rate its n and interval | `ratio` |
| 3. Compare two values | `diff`, `change`, `mean` |
| 4. Compare with a baseline | `threshold` |
| 5. Suspect surprising numbers first | `srm`, `srm --tolerance`, `fpr` |
| 6. Split out the mix shift | `mix` |
| 7. Before naming a cause | |
| 8. When recommending an experiment | `size`, `mde` |
| 9. Confidence grades | |
| 10. State what kind of number it is | |
| 11. Formulas and sources | |
| 12. Compare time grains | `period` |

Every command has the form `python3 -I scripts/stats.py <command> ...`. Run without arguments, it prints help.

## 1. Put the received numbers in a table

For each metric, write numerator, denominator, period and unit of count (users, devices, sessions) on one line (D43, D25).
If you received an image, write the values you read into the table again, and leave unreadable cells as "could not read".

- If you have both numerator and denominator, recompute the rate and check it matches the received value.
- Check that parts add up to the whole. If sign-ups by source do not add up to total sign-ups, a group such as "no source" is missing.
- Check whether units are mixed. If a rate divides a user count by a device count, say so in the measurement conditions (X34).
- If a metric with the same name has different values in different data, the definitions differ (D43). Raise it as an interpretation trap.
- Do not compute or write observations you did not receive. If you received only daily visit counts, you can say "daily n swings from 48 to 444 devices". "The daily rate fluctuates" is a value you did not receive.

If the cohort size differs from the number of sign-ups in that period, write both, and state in the measurement conditions that you did not receive the cohort entry condition.

Back-calculate like this.

- With a rate and a numerator only, back-calculate the denominator. `back 10.5 --k 248` gives the range of denominators that round to 10.5%.
- A numerator obtained by multiplying a back-calculated denominator by another rate is also back-calculated. Get it with `back 3.3 --n 480`.
- Mark every back-calculated number, numerator or denominator. In text macros it is a leading `~` (`rn ~16/~480 devices`), in chart specs `approx`, and it shows as `≈` on screen.
- If several fractions fit, say so. 17.5% can be 7/40 or 10/57. Write the chosen value and the other solutions in the measurement conditions, and compute whether the conclusion holds with the other solutions.
- Write premises separately in the data table (several rates share the same denominator, a value in an earlier column belongs to a certain period).

Do not use a back-calculated number as if it were received. Not "the earlier cohort is only 40 users" but "the earlier cohort is about 40 users by back-calculation".

## 2. Give every rate its n and interval

```
python3 -I scripts/stats.py ratio 210 1546
python3 -I scripts/stats.py ratio 0 141
```

- The format is "13.6% (210/1,546)". Do not write a rate without n (X16). `scripts/check` fails it.
- Use the Wilson interval. The Wald interval (X15) does not fit when n is small or the rate is near 0% or 100%.
- For zero events, do not write only 0%. When something never happened in n trials, the 95% upper bound is about 3/n (the rule of three). Write it like "0 of 141 users, 95% upper bound 2.1%".
- The rule of three is a one-sided 95% upper bound, while the upper end of the Wilson interval is the end of a two-sided 95% confidence interval, so the values differ (2.1% and 2.7% for 141 users). In the text, state the upper bound for zero events only one way, with the rule of three. If an interval chart also shows the Wilson interval, explain in one line in the measurement conditions why the two values differ.
- When n is small, talk in counts rather than rates (U35). "1 in 5 people" is more honest than "20%".

If the interval is wide, do not write "it narrows with more data". Write how much more is needed. Halving the error takes 4 times the sample (X12).

## 3. Compare two values

```
python3 -I scripts/stats.py diff 248 2362 318 1546
python3 -I scripts/stats.py change 145 214
python3 -I scripts/stats.py mean --sum 14520000 --n 10100
python3 -I scripts/stats.py mean --csv orders.csv --col revenue --by variant
```

- `diff` gives the difference (percentage points), the 95% confidence interval of the difference, and the test result. When cells are small, use Fisher's exact test value.
- Carry them into the report with the `d` macro (difference) and the `dci` macro (interval of the difference). Do not copy the output numbers by hand. Write both with the same decimals (`{{d a/n>b/m %p 2}}`, `{{dci a/n>b/m 2}}`). The checker recomputes dci and flags differing decimals.
- Multiples use two decimals in both `change` and `d ... x`.
- If the interval contains 0, write "we could not confirm a difference" (X10, X17). Not "there is no difference".
- Even if the interval excludes 0, the cause is unknown. Say only that it is not chance.
- Two intervals can overlap while the difference is still significant (X11). Do not judge overlap by eye. Run `diff`.
- Get count increases and decreases with `change` and write the actual counts with them (D35). "20 to 40 users" and "2,000 to 4,000 users" are not the same doubling.

Write a streak such as "up three weeks in a row" only when you ran `diff` on every adjacent pair and no interval contains 0.
If even one contains 0, write something like "it is lower each week, but we could not confirm a decrease", and give the counts.
Three values make two changes, so it is "two weeks in a row". Plain counts (WAU 41, 145, 214 users) are stated as is, without intervals.
When a rate moved, look at numerator and denominator separately (X33). A rate that rose because the denominator shrank may not be an improvement.

Get values that are not rates (revenue per visitor, average time) with `mean`. A CSV with per-user values and `--csv --col --by` gives per-group means, intervals, and the interval of the difference (Welch approximation).
With only a total and a count it is `--sum --n`, and the output is "no interval". Write "no interval" in the report too, and do not judge the difference. Ask for per-user values in the next actions.
Comparing many metrics mixes in some that are significant by chance (X25). Write the number of metrics compared in the measurement conditions.
If more than five were compared, widen the interval with `diff ... --comparisons <count>` and look again. If the conclusion changes, write both intervals and judge by the wider one. When writing a p-value, use the adjusted p that comes out with it. Writing only the unadjusted p makes a chance difference read as significant.

## 4. Compare with a baseline

```
python3 -I scripts/stats.py threshold 210 0.10
python3 -I scripts/stats.py threshold 9000 --vs 480 4000
```

The first line gives the counts at which a sample of 210 lets you say it "passed" or "fell short of" a 10% baseline.
The second line is for when the baseline is another group, not a number. If the previous period was 480/4,000 and the next period's sample is 9,000, it gives the counts at which you can say "higher than baseline" or "lower".

| Where the interval sits | How to say it | Status |
|---|---|---|
| Entirely above the baseline | It passed | `good` |
| Straddles the baseline | No call yet | `hold` |
| Entirely below the baseline | It fell short | `bad` |

The source is X50. Use these counts as is in "What would change the decision" in the decision box.

## 5. Suspect surprising numbers first

If something doubled in one period, is exactly 0 or 100%, or moved opposite to expectations, check it before judging (Twyman's law, X03).
Suspect surprising numbers on the good side just as much.

1. Did the definition change? Check the numerator, denominator, period, and what counts as active (D43, V16).
2. Is tracking missing? Compare the direction with server records of the same action (orders, payments, sign-up counts) (X06).
3. Did the denominator change? Look at the numerator and denominator changes separately (X33).
4. Did the mix change? Go to section 6.
5. Did the observation window close? The last few days may not have all their values yet (M24).

If an item could not be checked, lower the confidence and make it the first next action.
For experiment results, look at group sizes first. If the p of `srm 5000 5200 --ratio 1:1` is below 0.001, there is SRM. With SRM the verdict is `hold`, and other metrics are treated only as clues to the cause, not as effects (X04).
For a rerun experiment, use the range that `srm <group sizes> --tolerance` gives. If one week's traffic is inside the range, continue; if outside, stop.
The order for reading experiment results is section 8 of `references/frameworks.md`.

A significant win can still be false. How often depends on how often ideas in this product really work (X61).

```
python3 -I scripts/stats.py fpr --success-rate 0.12
python3 -I scripts/stats.py fpr
```

- If the goal metric's difference is significant in the shipping direction, run `fpr` and write the false positive risk next to the p-value.
- Use the team's own success rate: the share of past experiments on this product that were real wins. It comes from the user or from `ledger.py rate`, which needs 10 or more A/B decisions with a recorded outcome in the same project. Rates differ by product, so never borrow another project's. Do not guess it.
- Without it, run `fpr` with no rate. Write the 10% row (22.0%) as `{{ref param 22.0%}}`, mark it "assumed", and add "the team's past success rate" under "Missing".
- If the test had less power than planned (a smaller sample, a larger MDE), pass the real power with `--power`. Low power raises the risk.
- A false positive risk of 20% or more makes the verdict `warn` at most.
- A lift that the checks above call surprising also makes it `warn` at most, unless its p-value is below 0.001 and the risk is under 20%. Kohavi, Deng and Vermeer accept a surprising result only when its p-value is very low.
- When the verdict drops to `warn` for either reason, the next action is a rerun or a holdout before the wide rollout. The threshold line says what result of that rerun would make it `good`.
- This is a rule of this skill, built on X61 and X03. The 20% line is its own choice: it is the risk at a 10% success rate, rounded.

## 6. Split out the mix shift

```
python3 -I scripts/stats.py mix "ads:231/2178,other:17/184" "ads:300/1386,other:18/160"
```

Splits the change in the overall rate into the part from the mix changing and the part from rates changing within groups (X43, M08, U44).
The "mix effect share" line in the output is the mix effect's portion of the sum of the two effects' sizes. Above half, call it a mix shift; below 20%, a change within groups. In between, write both parts separately.

- Cut by channel, campaign, device, new and existing.
- If the mix effect is large, write the verdict as a "change in traffic mix", not a "change in performance".
- If the combined value and the per-group values move in different directions, judge per group (Simpson's paradox, X44). The script tells you. Get the interval of each per-group difference with `diff` too, and if it contains 0, do not state a direction.
- Do not keep cutting until a significant difference appears (X29, X25). Decide the cuts before seeing results.
- If per-group numbers are missing, write "we could not separate them" and put the needed data in the next actions.

## 7. Before naming a cause

A before/after comparison is not an experiment (X53). Do not link two values that changed together as cause and effect (D32).

- Write other things that changed in the same period in the measurement conditions: ad launch, deploys, prices, season, day of week (D33, D35).
- The effect of ads is the difference from having no ads (D28, M30). Each ad claims the same conversion as its own, so do not add up attributed conversions (M34).
- Direct traffic can be visits whose source was not recorded. Check whether links are missing UTM tags (M18).
- Do not recommend raising or cutting spend based on numbers from the learning period of auto-optimized ads (M22).
- Without a control group, compare with the pre-intervention trend and lower the certainty (X52, X54).

Do not write causes that need data you did not receive as more than "suspected".
To say ad volume is the cause you need ad spend or impressions; to say campaign mix is the cause you need per-campaign numbers.
Without them, write only that the timing overlaps, as in "ads started in the same period", and put the data to get in "How to check".

## 8. When recommending an experiment

```
python3 -I scripts/stats.py size 0.136 0.16 --weekly-total 1546
python3 -I scripts/stats.py mde 0.136 1546
```

- `size` gives the sample per variant, the total sample, and the number of weeks. The default is a two-sided significance level of 0.05 and power of 0.8. For weekly traffic, give whichever of the two you know. `--weekly-total` is the sum of all arms, and `--weekly-per-arm` is one arm. The "given as" part of the duration line shows which one it read.
- `mde` gives the MDE (the smallest change it can detect) for the sample you have (X23). If you expect a smaller effect than that, do not recommend the experiment.
- Set the duration to at least one week, in whole weeks (X45). Set the end date and the success criterion before starting (P23, X30, P22).
- If the sample is too small, aim for a larger change or judge by a metric with lower variance (X20).
- Do not write a non-significant result as "no effect" (X17). An effect that comes out significant in a small sample is inflated (X18).

Looking midway and stopping increases false positives (X26). Run to the planned date.
For metrics measured later (7-day reuse rate, refund rate), add the observation period to the enrollment period. Enrollment of 1.3 weeks measured 7 days later is 3 weeks in whole weeks.

## 9. Confidence grades

Assign the grade by matching the table below from the top and taking the first row that applies. Do not raise it because the number looks good or lower it to seem careful.

Write the confidence of a key-number card as one of the three grades and add a one-line reason.

| Order | Condition | Grade | `data-level` |
|---|---|---|---|
| 1 | A value that the section 5 checks catch (doubled, exactly 0, opposite of expected) and that has not been checked | Low | `low` |
| 2 | The interval straddles the baseline. Or n is unknown | Low | `low` |
| 3 | The numerator or denominator was back-calculated. Or the definition or tracking was not checked | Medium | `mid` |
| 4 | Numerator and denominator were received, the definition was checked, and the interval does not change the verdict | High | `high` |

Assign the certainty of interpretation trap cards the same way.

| Order | Condition | Certainty |
|---|---|---|
| 1 | Only a possibility, with no supporting signs | Possible |
| 2 | Rests only on back-calculation or assumptions. Or a cause that needs data not received to separate | Suspected |
| 3 | Stands on the received counts and their calculation alone. Also includes checking against definitions or terms written in the data | Confirmed |

If one card mixes confirmed and possible, split the card or use the lower one.
`scripts/check` warns on four things: a card graded high whose big number is back-calculated, a confirmed card that contains "Guess:", a confirmed card whose calculations all rest on back-calculated numbers, and a report that used back-calculation or the rule of three without stating it in the measurement conditions.

## 10. State what kind of number it is

| Kind | Meaning | Mark |
|---|---|---|
| Measured | The received value as is | No mark |
| Derived | Computed from received values | Interval, difference, rate of change |
| Back-calculated | A denominator or numerator obtained backward from a rate | A leading `≈` and "back-calculated" |
| Assumed | A value put into the experiment design or explanation | "assumed" |
| Guess | Only a possibility, with no evidence | Starts with "Guess:" |

Do not mix things that are not in the data into the conclusion. Write missing data under "Missing" in the measurement conditions.
Observations you did not receive are none of these five, so they do not go in the report.

## 11. Formulas and sources

The original papers for the methods below are the T entries in `references/knowledge/methods.md`. Put them in the report's sources table like `{{cite T01 T02 T03}}`.

| Calculation | Method | Source |
|---|---|---|
| Interval of a rate | Wilson interval | T02. Wilson (1927), JASA 22(158):209-212 |
| Upper bound for zero events | Rule of three 3/n, exact value 1 − 0.05^(1/n) | T01. Hanley, Lippman-Hand (1983), JAMA 249(13):1743-1745 |
| Interval of the difference of two rates | Newcombe interval (method 10) | T03. Newcombe (1998), Statistics in Medicine 17:873-890 |
| Sample size for two rates | Standard formula with pooled variance under the null hypothesis and separate variances under the alternative | T04, T05. Rule of thumb 16σ²/δ² is X19, X20 |
| Test for small cells | Fisher's exact test | Standard method |
| False positive risk of a significant win | α′(1 − s) / (α′(1 − s) + power × s), s = success rate, α′ = α/2 for a two-sided test | X61. Kohavi, Deng, Vermeer (2022), KDD, Table 2 |

Entries that hold textbook statistics are the Wald interval (X15), rates from small samples (X16), sample size rules of thumb (X19, X20), power calculation (X21), and SRM (X04).

## 12. Compare time grains

```bash
python3 -I scripts/stats.py period --csv daily.csv --date date --value revenue --unit USD
python3 -I scripts/stats.py period --csv daily.csv --date date --k orders --n visitors --where device=mobile
```

Find the smallest grain in the data, and regroup into every larger grain. Weeks start on Monday.

| Grain | What to look at | Source |
|---|---|---|
| Day | Day-of-week index, outliers (robust z against the median of the same day of week over the previous 4 weeks), campaign start dates, 7-day moving average | X59, D35 |
| Week | Week over week (WoW), weekly cohorts, 7-day moving average | X45 |
| Month | Month over month (MoM), year over year (YoY), monthly cohort retention, revenue growth accounting | X58, X60, V09 |
| Quarter | Quarter over quarter (QoQ), distance to the OKR target | D16 |
| Year | Year over year, seasonal adjustment | X57, X58 |

- Compare periods with the same length and day-of-week mix. Months differ in day-of-week mix, and `period` tells you when they differ (D35, X45).
- Do not compare a period in progress with completed periods. Compare the same number of days, against the previous period and the same dates a year earlier.
- Judge periods with peak seasons and holidays year over year rather than against the period just before. Without data from a year earlier, write "we cannot filter out seasonality" (X58).
- A larger grain makes n larger and the interval narrower; a smaller grain makes noise larger (X12). Judge at the same grain as the decision cycle, not by ups and downs at a shorter grain.
- If an outlier is a tracking failure, do not use that day's rate, and write it in the measurement conditions. For rates, attach the interval of the difference to every comparison.
