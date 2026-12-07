# Frameworks for reading metrics

Read in step 3 (placing metrics in frameworks) and step 5 (judging).
This covers the order for classifying received metrics, the frameworks for finding gaps, and how to pick a verdict.
IDs in parentheses are entries in `references/knowledge/`. Open the source summary with `python3 -I scripts/cite.py show <ID>`.

## Contents

| Section | When |
|---|---|
| 1. Three things to decide first | Before reading the numbers |
| 2. Give each metric a role | When writing the tags of metric cards |
| 3. Place metrics in the funnel | When the data has stages |
| 4. Read retention | When there is retention, return visits or active users |
| 5. Decide the order | When acquisition and retention are both present |
| 6. Pick the verdict | When writing the verdict on the first screen |
| 7. Write next actions | When writing the decision box |
| 8. Read experiment results | When you receive A/B test results |
| 9. Frameworks added from primary web sources | When using North Star Metric, metric trees, or retention curves |

## 1. Three things to decide first

Decide these before reading the numbers. Without them, the same numbers can swing the verdict.

- Which decision it serves: write in one line the choice the team will make with this report (D40, P34). Without a choice, the report becomes a status board.
- Business stage: first write whether it is confirmed that customers stay. If not confirmed, treat it as a stage for making users stay, not for growing acquisition (S19, S20).
- OMTM (One Metric That Matters, the one metric used for the verdict now): the metric that answers the riskiest question at the current stage (D14, S42). Write the verdict line with this metric.

If the stage is unknown, state the assumed stage in the measurement conditions.
For A/B tests and single-feature metrics, a business stage verdict is optional. If you leave it out, write "Business stage not judged" in the measurement conditions, and take the goal metric set before the experiment as the OMTM (section 8).

## 2. Give each metric a role

| Role | Meaning | In the report |
|---|---|---|
| Goal metric | What the organization ultimately wants | The basis of the verdict |
| Driver metric | A metric believed to move the goal (a hypothesis). It moves faster than the goal | Where next actions aim |
| Guardrail metric | Another metric that must not be harmed while raising the goal | If it gets worse, write one sentence in the verdict reason (`.verdict-why`) and raise it as a key-number card |

Sources are D07, D08 and X02. Write the role and the funnel stage together in the card tag (`.metric-tag`).

What to weed out

- Vanity metrics (D04): numbers that only go up, such as cumulative sign-ups or total visits. Replace them with a rate or new counts per period, and write why.
- Overlapping metrics: if two metrics measure the same thing, read them as one. An active-user count that is mostly new users measures the same thing as the number of people who signed up and tried the product (the numerator of activation). Put the counts per period side by side to see which value it moves with.
- Guardrail in name only: a minimum standard on the same metric is a threshold. A guardrail metric is a different metric from the goal (X02).
- KRs that cannot be judged (D18): with no number or measurement method, write "achievement cannot be judged" and propose a rewritten KR.
- Counter metrics (S40, D06): list any metric that gets worse when you push the goal metric as a guardrail candidate.

## 3. Place metrics in the funnel

AARRR (D11) has five stages: acquisition, activation, retention, revenue, referral.

- Place the received metrics in the five stages, and leave stages without numbers as "not measured". Visit to sign-up goes in acquisition; sign-up to first key action goes in activation.
- The denominator of a stage conversion rate is the count that entered the stage just before (D25, X40). Using all visits as the denominator dilutes the change.
- Write the count and the conversion rate together for each stage (M05, U41). Point to the one stage that loses the most as the bottleneck (S22, P25).
- If stages from different cohorts sit in one funnel, mark them "different cohort". `detached` in `charts.py funnel` draws them as dashed bars.
- If users can skip stages, write that in one line.

HEART (D10, U37) has five parts: happiness, engagement, adoption, retention, task success.
Use it to judge user experience, and write empty parts in the "Gaps and next experiments" section.
If the "why" cannot be known from numbers, write that qualitative data is needed (U45, P15).

## 4. Read retention

- Read by cohort (V09, D20). The overall average hides a worse recent cohort (V10, D21).
- Write the definition first. Whether it is day N or within N days, and what the denominator is, changes the value a lot (V12, V16).
- Split active users into new, current and resurrected (V13, D12). If most are new, the active-user count is an acquisition metric.
- Count inflow and churn separately (V18). An effective campaign hides churn.
- Check whether the observation window closed. 7-day retention that mixes in people who signed up less than 7 days ago comes out low (same principle as M24).

For a product people do not use daily, set the basis by week or month (V06).

## 5. Decide the order

If acquisition and retention metrics are both present and the decision is "should we grow acquisition", judge retention first.
If the data asks about the effect of one change (before/after a redesign, an experiment), judge by the metric that change targeted and treat retention as a guardrail (section 8).

| Principle | Judgment | Source |
|---|---|---|
| Stickiness first | Do not recommend growing acquisition before confirming that users stay | S20 |
| Premature scaling | Before recommending more ad spend, check retention and unit economics | S19, S31 |
| Conversion first | Do not recommend more traffic when the conversion rate is unknown | S21, M09 |
| One bottleneck | Aim the first next action at the bottleneck stage | S22, P25 |
| Reversible decisions | If it can be undone, decide quickly and review against the threshold | S25 |

## 6. Pick the verdict

| Verdict | `data-status` | When |
|---|---|---|
| Go | `good` | The whole interval of the OMTM is above the baseline and guardrails are fine |
| Conditional go | `warn` | The baseline is passed but interpretation traps remain, or one guardrail is bad |
| Stop | `bad` | The whole interval is below the baseline. Or an earlier stage is blocked while you try to grow a later one |
| No call yet | `hold` | The interval straddles the baseline. Or tracking cannot be trusted or the sample is too small to settle a recommendation |

You may change the badge word to fit the data ("stop scaling", "below floor"). The `data-status` value must be one of the four.
Stop and no call are separated by the decision. If the value is not yet confirmed but the recommendation is settled as "do not grow", use `bad` and state "if this value is right" and "before confirmation" in the reason. `hold` is for when you cannot settle the recommendation either way.

Baselines

- If the team set a baseline in advance, judge by that baseline (D16, P22).
- If not, say so, and write why you set a provisional baseline from the previous period's value (D27) or a benchmark (D26).
- Judge by the interval, not a single point (X50). `stats.py threshold` gives the counts for pass, fail and hold.
- Significant does not mean important (X50). Check whether the difference is large enough to matter in practice.
- If the decision is "keep the change or roll it back", the baseline is a difference of 0. Judge with the table and the before/after item in section 8.

If the team goal exists only for the overall value, do not judge segment cards (channel, device) against that goal.
Segments have different natural levels. Set their status by the difference from the previous period (`hold` if the interval contains 0), and draw the overall goal only as a reference line.

Write metric card status with the same four values.
For a metric that passed the floor but is hard to trust, use `warn` or `hold` and add the reason in words ("above floor, mostly new users").

## 7. Write next actions

- One recommendation, stated firmly (W02). Mention alternatives once, in the reasons line.
- Use the value you would get by doing nothing as the baseline, and compare alternatives against it (D27).
- Tie actions to causes (D39, P44). If the cause is unknown, the first action is "check".
- Give each action an owner, a due date and a done-when criterion (P45, P46, W53). If the owner is unknown, write the role and "to be assigned".
- Write the threshold that would change the decision as numbers: by when, at what value, do what (D16, P17).

Up to five actions. If there are more, keep the ones that test the riskiest assumption first (P26).

## 8. Read experiment results

A/B test results are read in a different order from period comparisons.
Go through the order below. If an earlier step fails, do not judge by the later numbers.

| Order | What to check | If it fails |
|---|---|---|
| 1 | Is there SRM (`stats.py srm`, X04) | The verdict is `hold`. Treat other metrics only as clues to the cause, not as effects. The first next action is checking assignment and tracking |
| 2 | Were the goal metric, end date and decision rule set before the experiment (X30) | Do not use a metric picked after seeing results for the verdict. Pass it on as a hypothesis for the next experiment |
| 3 | Is the duration a multiple of 7 days and did it run to the planned date (X45, X26) | Mark the verdict "provisional" and recommend completing the planned duration |
| 4 | Where does the interval of the goal metric's difference sit relative to 0 and the practical significance boundary (`stats.py diff`, X50) | Judge with the table below |
| 5 | Does a guardrail metric's interval sit entirely on the bad side (X02, S40) | Even if the goal metric is good, it is `warn` or `bad`. Write it in the verdict reason |
| 6 | Is a significant win likely to be real (`stats.py fpr`, X61) | A false positive risk of 20% or more, or a surprising lift, makes it `warn` at most. Rerun or hold out before the wide rollout (`references/stats-checklist.md` section 5) |

The practical significance boundary is the smallest difference worth acting on (X50, T05). Use the value the team set in advance.

| Interval of the goal metric's difference | Verdict | Next action |
|---|---|---|
| Entirely above the practical significance boundary | `good`, ship | Check guardrails and ship |
| Entirely above 0 but straddling or short of the boundary | `warn`, real but small difference | Decide by weighing it against the cost of the change |
| Contains 0 and extends wide beyond the boundary | `hold`, sample too small | Compute the needed sample and duration with `stats.py size` and rerun (X17) |
| Contains 0 and stays narrow inside the boundary | `bad`, no difference worth acting on | Do not ship. Move on to another hypothesis |
| Entirely below 0 | `bad`, do not ship | Roll back |

If the team has not set a practical significance boundary, assume one.

1. Set a value you can justify, such as a 10% relative change in the goal metric, and write it as `{{ref param ...}}`.
2. Mark it "assumed" on screen. Draw the `delta` chart with `"assumed":true` and its label gets "(assumed)".
3. Write the practical significance boundary under "Missing" in the measurement conditions, and put the reason for the assumption in `<details>`.
4. Add "set the practical significance boundary" to the next actions.

An assumed boundary never yields `good`. A result past the boundary is `warn` at most.

- Looking at many metrics mixes in some that are significant by chance (X25). Judge by the one goal metric, and label differences in the others "from exploration".
- An effect that shows only in one segment and not overall is a hypothesis, not a finding (X29).
- Do not write a non-significant result as "no effect". Also write the MDE (the smallest change this sample can detect) from `stats.py mde` (X17).
- If there are values by day of the experiment, check whether the early effect shrinks or grows (X46). Do not write that the effect during the experiment stays the same after launch (X47).
- If the same metric exists for the pre-experiment period, check whether the two groups differed then too (X05).

How to fill it in with SRM

- The verdict reason is one line: "There is SRM, so we do not interpret other differences as effects."
- The three key numbers are (1) one group's share and its difference from the design (`{{r}}`, `{{d ... %p}}`), (2) the goal metric's difference and its interval (badge "not interpreted as an effect"), (3) a guardrail metric that got worse if there is one, otherwise the MDE of the rerun.
- The first line of the metrics section is "There is SRM, so we interpret no difference as an effect", and the first chart is an `interval` of the group shares. Gather other metrics as clues to the cause in one `delta`.
- In the threshold that would change the decision, write the range from `srm --tolerance` and the rerun duration.

How to put it into the template

- The change field of key-number cards compares against the control group, not the previous period. `kpi-delta` takes the form `vs. A {{d ... %p 2}}`, and `kpi-n` the form `numerator/denominator, interval of the difference {{dci ... 2}}`.
- If a guardrail metric got worse apart from the verdict, write it on the `.verdict-guard` line directly under the verdict. Write it even if it does not change the verdict.
- In the bars of metric cards, put the group name in `x`. Put the variant you want to switch to last.
- Draw the difference and interval in a full-width card with a `delta` chart. Compare the goal metric and guardrails on one axis against 0 and the practical significance boundary line. Do not use charts that draw separate intervals per group and leave the reader to judge by overlap (T03).
- In the threshold field, write the conditions for rerunning. `stats.py size` gives the needed sample and duration. Use `threshold` only to compare one group's rate to a baseline.
- Delete the funnel section if the experiment changed only one stage of the funnel.

For a before/after comparison

A before/after comparison of one change (the month before and after a redesign) is also read by comparing the interval of the goal metric's difference with 0.
But since it is not an experiment, it cannot be separated from other things that changed in the same period (ad budget, traffic mix, season) (X53).

- First split out the mix shift with `stats.py mix`. If the combined value and the per-segment values move in different directions, read per segment (X44).
- Write verdict words that fit the decision, such as "keep", "roll back" or "no call yet", and write "before/after comparison, so the cause is not confirmed" in the reason.
- Even if the interval is entirely above 0, do not call it the effect of the change. If it is entirely below 0, recommend rolling back, and write that an experiment should confirm it.
- If the interval contains 0, say only "there is no evidence it dropped". Settle the recommendation by whether the decision can be undone. If it can, recommend keeping it and measuring again (S25).
- The counts in the threshold field come from `stats.py threshold <next-period sample> --vs <baseline numerator> <baseline denominator>`.

## 9. Frameworks added from primary web sources

The frameworks below are T entries in `references/knowledge/methods.md`, sourced from the original papers or official documentation.

| Framework | Entries | Read with |
|---|---|---|
| North Star Metric, driver metrics | T06, T07 | D14 (OMTM), D13 (metric hierarchy) |
| Metric tree | T08 | D12 (growth model) |
| Retention curve and PMF | T10, T11 | V11, S17 |
| Retention definitions, quick ratio, DAU/MAU, L28 | T12, T13, T14 | V13, V02 |
| HEART, RICE | T15, T18 | D10, P24 |

Concepts with no original source found are listed by `python3 -I scripts/cite.py missing`. If you use such a framework, write "no original source" in the sources section.
