# Frameworks for reading metrics

Read in step 4 (judging).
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
| 10. Observational or randomized | When comparing campaigns, channels, devices or any segments |
| 11. Cost and unit economics | When the decision is about spend, acquisition or ads |
| 12. A verdict that changes behaviour | When writing the recommendation and next actions |
| 13. Does the verdict metric fit the product | When choosing the OMTM and its window |
| 14. When the data looks like this | When the data is thin, one-sided or incomplete |

## 1. Three things to decide first

Decide these before reading the numbers. Without them, the same numbers can swing the verdict.

- Which decision it serves: write in one line the choice the team will make with this report (D40, P34). Without a choice, the report becomes a status board.
- Business stage: first write whether it is confirmed that customers stay. If not confirmed, treat it as a stage for making users stay, not for growing acquisition (S19, S20).
- OMTM (One Metric That Matters, the one metric used for the verdict now): the metric that answers the riskiest question at the current stage (D14, S42). Write the verdict line with this metric.

If the stage is unknown, state the assumed stage in the metric definitions.

When the report judges one attempt (a campaign, a feature, a price change), the key metric of its objective is the OMTM.
Read the objective from the intent sources (`references/sources.md` section 2), write it in the goal row of the metric definitions before recomputing, and judge by this table:

| Objective | Key metric | Supporting | Guardrail | Common trap |
|---|---|---|---|---|
| Awareness | Unique users reached, unaided awareness lift against a holdout | Frequency, branded search volume | Cost per 1,000 reached | Judging by impressions and CTR, measuring only aided recall (M42), search spillover (M35) |
| Acquisition | Cost per incremental new customer (paid CAC, M15, M30) | Sign-up CVR, counts by channel | Activation rate, D7 retention, CAC payback (M14) | Last click (M34), conversion lag (M24), learning phase (M22) |
| Activation | Share of a sign-up cohort reaching the core action within N days | Time to first value, drop-off by step | D7 and D30 retention, support contacts | Reading a correlated aha moment as the cause (V07), dark patterns (V45) |
| Retention | Cohort day-N retention and whether the curve flattens (V09, V12) | Usage frequency, mix of new, kept and returning | Notification opt-outs, cancellations | Overall average (V10), new users hiding churn (V18), notification fatigue (V34) |
| Reactivation (CRM) | Incremental return rate against a holdout | Retention N days after return | Unsubscribe rate, discount cost | People who would have come anyway (V22), comparing receivers with non-receivers (M32) |
| Revenue | Contribution margin per visitor (S47) | Purchase CVR, order value, repeat purchase | Refund rate, discount rate, sales after the promotion | ROAS met is not profit (M20), pulled-forward sales (M23), cannibalization (V47) |
| Referral | Viral coefficient (M25) and retention of referred users | Invite send rate, acceptance CVR | CAC including rewards, fraudulent sign-ups | Missing reward cost (M26), saturation (M27) |
| Feature or experiment | Interval of the difference in the one goal metric set beforehand (X30) | Adoption, repeat use | Service OMTM, errors and performance | Judging by first-day use (V32), novelty (X46), shifted clicks (V29) |

A strategy with several objectives gets a metric tree (T06, T07, T08); one attempt gets one line: objective, key metric, guardrail.
Two layers can disagree: whether the attempt met its objective, and whether that objective fits the current stage (an acquisition campaign that worked while retention is unknown).
The verdict follows the decision served. Put the other layer in one `.verdict-guard` line; when acquisition and retention are both in play, section 5 decides which comes first.
For A/B tests and single-feature metrics, a business stage verdict is optional. If you leave it out, write "Business stage not judged" in the metric definitions, and take the goal metric set before the experiment as the OMTM (section 8).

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
Use it to judge user experience, and write empty parts in the "Data gaps and follow-up tests" section.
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
| Conditional go | `warn` | The baseline is passed but caveats remain, or one guardrail is bad |
| Stop | `bad` | The whole interval is below the baseline. Or an earlier stage is blocked while you try to grow a later one |
| No call yet | `hold` | The interval straddles the baseline. Or tracking cannot be trusted or the sample is too small to settle a recommendation |

You may change the badge word to fit the data ("stop scaling", "below floor"). The `data-status` value must be one of the four.
Stop and no call are separated by the decision. If the value is not yet confirmed but the recommendation is settled as "do not grow", use `bad` (a test still running is the exception, section 8) and state "if this value is right" and "before confirmation" in the reason. `hold` is for when you cannot settle the recommendation either way, and for "not now, measure first": the measurement can still turn the answer around.

Baselines

- If the team set a baseline in advance, judge by that baseline (D16, P22).
- If not, say so, and write why you set a provisional baseline from the previous period's value (D27) or a benchmark (D26).
- Judge by the interval, not a single point (X50). `stats.py threshold` gives the counts for pass, fail and hold.
- Significant does not mean important (X50). Check whether the difference is large enough to matter in practice.
- If the decision is "keep the change or roll it back", the baseline is a difference of 0. Judge with the table and the before/after item in section 8.

If the team goal exists only for the overall value, do not judge segment cards (channel, device) against that goal.
Segments have different natural levels. Set their status by the difference from the previous period (`hold` if the interval contains 0), and draw the overall goal only as a reference line.

A recurring metric (metric cards and `scorecard` rows) answers two separate questions, so routine noise and a missed target are never mixed in one dot (X65, D48, U78):

| Question | Rule | Shown as |
|---|---|---|
| Signal: did it move beyond its routine variation? | The latest value is outside its natural process limits, computed from the periods before it (XmR for counts, Laney p' for rates, `stats.py xmr`), or 8 periods in a row sit on one side of the center. Under 6 earlier periods: too little history. Under 17: provisional limits. Where events are rare (fewer than 5 events or non-events expected in a period or seen in the whole baseline, or a count that averages under 1 a period), the limits are never narrower than Fisher's exact test gives, a run counts only when its periods added up are out of line, and a judged window of several periods is judged on its total too. `baseline` and `judge` name the two windows when the default (all earlier periods, the latest judged) does not fit, and one metric keeps the same windows in every chart | "Common cause variation", "▲ Special cause (improvement)", "▼ Special cause (concern)"; for a count that spend buys (`"neutral": true`) "Special cause (increase)" or "(decrease)", which is not an improvement. A stable process with a target also gets its assurance: target assured, out of reach as is, or hit and miss |
| Against target: where is it now? | Below the floor (point value; rates need n ≥ 30, else no call), between floor and target, or target met | A bullet graph (bands for below floor, floor to target, above target; tall tick for the target, short grey tick for the previous period) and one word |

Status of the row: `bad` below the floor, `hold` when the sample is under 30, when there is no value, or when a rate is below the floor but its 95% interval still reaches it ("at the floor"), `warn` when the signal points the bad way while above the floor, `good` otherwise. A row with a target and no floor is held to the target: once the value reaches it, the row is read like any other; short of it the row is `warn` ("target not met") when its whole interval, or its count, falls short, and `hold` ("at the target") when the interval still reaches it, or `warn` there too when the signal points the bad way. The summary above the table counts every row that misses its target that way, rows with a floor among them, and inside an objective they stand above the rows that need nothing. A rate is below the floor only when its whole interval is; the same rule sets metric cards and every count of rows below the floor, and the checker compares a chip or badge that says "N below the floor" with the scorecard.
A metric card whose status is not `good` does not stop at the state. Its diagnosis ladder reads the chart against its healthy shape, lists two or three rival causes with evidence both ways, and tests the leading one with a prediction set now (P08, P09, P16, P17, X30; `references/writing.md` section 3-4). The verdict rests on what the ladders can and cannot rule out: a verdict that needs the leading hypothesis to be true says so in its reasons, and the threshold names the result of that test.
Rows with a signal or below the floor need an explanation in `why`, and "cause unknown, investigating" is a valid one; rows inside their limits get none (D48).
Red marks only the bad side and always comes with a glyph and a word (U79).

Confidence intervals answer a different question: the uncertainty of one value or of one comparison. Keep them for single values, A/B tests and before/after comparisons; do not flag weekly movement with them, because a large denominator makes routine weekly variation look significant (X66).
Fixed rules such as "20% worse than last period", "within 10% of the floor" or "down two periods in a row" are not used: they ignore each metric's own variation.

Key results by type (D47): a committed key result is expected to reach the target (score 1.0); an aspirational one is healthy around 0.6 to 0.7. Give each scorecard row `okr` so progress reads as a 0 to 1 score with its type.
Give each row a `role` from the metric tree (T06, T07, T08): one north star, its inputs, a guardrail; everything else is context and is not judged. Keep 5 or 6 judged rows. Draw the reasons of the decision box from different branches of this tree so they do not overlap.
Every target needs `target_basis` (the plan, past performance, a similar effort or the owner); without one it is shown as a provisional target (M46).

The goal row caps the verdict: only a goal written as a number before the data (`data-basis="stated"`) can yield `good`. A goal with only a direction or an inferred goal caps it at `warn` (X30). `scripts/check` fails the other combinations.

## 7. Write next actions

- One recommendation, stated firmly (W02). Mention alternatives once, in the reasons line.
- Use the value you would get by doing nothing as the baseline, and compare alternatives against it (D27).
- Tie actions to causes (D39, P44). If the cause is unknown, the first action is "check".
- Give each action an owner, a due date and a done-when criterion (P45, P46, W53). If the owner is unknown, write the role and "to be assigned", but not for every action: name a role the team has for the first ones. The threshold names the decision owner (`data-owner`, a role is fine) who decides on its date.
- Write the threshold that would change the decision as numbers: by when, at what value, do what (D16, P17). The two sides must lead to different actions. If the recommendation is the same either way, it is a check: move it to the next actions and look for the number that would reverse the recommendation. When the recommendation is "do not build it", that is the result that would justify building it. If no such number exists in reach, say what data would be needed.

Up to five actions. If there are more, keep the ones that test the riskiest assumption first (P26).
Tie each ladder's test to one of these actions (`data-next`). An action that tests a hypothesis says what result changes the decision; a refuted hypothesis is a result to act on, not a failure (P49, D45).

## 8. Read experiment results

A/B test results are read in a different order from period comparisons.
Go through the order below. If an earlier step fails, do not judge by the later numbers.

| Order | What to check | If it fails |
|---|---|---|
| 1 | Is there SRM (`stats.py srm`, X04) | The verdict is `hold`. Treat other metrics only as clues to the cause, not as effects. The first next action is checking assignment and tracking |
| 2 | Were the goal metric, end date and decision rule set before the experiment (X30) | Do not use a metric picked after seeing results for the verdict. Pass it on as a hypothesis for the next experiment |
| 3 | Is the duration a multiple of 7 days and did it run to the planned date (X45, X26) | An early look needs a much smaller p: `stats.py peek <days done> <days planned> --p <p>`. Not past it, the verdict is `hold` until the planned date |
| 4 | Does the difference hold by day (`stats.py fade`, X46) | A lift that sits in the first days is not the lift after launch. Judge by the later part, and find out what the first days were (novelty, a promotion, double logging) |
| 5 | Where does the interval of the goal metric's difference sit relative to 0 and the practical significance boundary (`stats.py diff`, X50) | Judge with the table below |
| 6 | Does a guardrail metric's interval sit entirely on the bad side (X02, S40) | It does not ship, however good the goal metric is (when the plan sets a number, the measured difference decides, see below): `hold` while the cause may be fixable, `bad` when the harm is clear. Harm to customers (double charges, lost data) stops the test now, without waiting for the planned date |
| 7 | Is a significant win likely to be real (`stats.py fpr`, X61) | A false positive risk of 20% or more, or a surprising lift, makes it `warn` at most. Rerun or hold out before the wide rollout (`references/stats-checklist.md` section 5) |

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
3. Write the practical significance boundary under "Missing data" in the metric definitions, and put the reason for the assumption in `<details>`.
4. Add "set the practical significance boundary" to the next actions.

An assumed boundary never yields `good`. A result past the boundary is `warn` at most.

- Looking at many metrics mixes in some that are significant by chance (X25). Judge by the one goal metric, and label differences in the others "from exploration".
- An effect that shows only in one segment and not overall is a hypothesis, not a finding (X29).
- Do not write a non-significant result as "no effect". Also write the MDE (the smallest change this sample can detect) from `stats.py mde` (X17).
- Do not write that the effect during the experiment stays the same after launch (X47).
- Before recommending to wait, say what waiting can change. `stats.py project` keeps what is in hand fixed and projects the rest: where both groups end, the chance of reaching the goal, the line in counts and the cost of waiting. Run it for the goal metric and for a guardrail. If none can pass, say today that it will not ship and what to fix, and if the test keeps running, what it is still for. Give the cost of waiting next to the cost of shipping, since that is the first objection.
  The cost is measured from today: with a 50/50 split half of the traffic already has B. Give it twice, at the recent rate and if the full lift is real, and give what B costs until the planned date against turning it off today.
- **The plan stands as written.** The goal metric is read on every planned day, at the planned look. A later window, an extra look or a new threshold may be better, but it was chosen after seeing the data: call it a change of plan, give the reason, and show the planned reading beside it. Until that look, no action or threshold rests on the goal metric; showing its value so far is fine when it is labelled as not final. The same holds when assignment has ended and the last people's window is still open: no rollout now, one look on the day the window closes, and the chance that it changes the answer said first. Quote the plan's words where the decision leans on them, and mark your reading of them, and what it does not say (significance level, stopping rule), as yours: "smallest worthwhile difference" is not yet "launch condition". Say so beside the rule itself, not only in a fold or in the chat reply.
- **A guardrail needs a margin.** "Must not rise" fails half of harmless variants by chance; "not confirmed worse" lets a real rise through. Say which one you use and the largest rise it would still pass. A margin asked for after the result moves the goalposts: for this test keep the plan's words, and propose a margin for the next one. When the plan gives a number, follow it with the measured difference, and say so when the interval spans it.
- **No as built, but the test goes on.** When a guardrail has failed and the planned date is still ahead, two questions split. "Ship it as it is" is answered today: no, with that in the badge word and `hold` as the status. What the remaining days decide is whether the idea is worth fixing, so write the threshold for that, counted over the planned window: at this result fix the cause and retest, below it drop the variant. The plainest proof that it will not pass is a best case: "even if nobody else cancels before the end, B finishes at 3.1%, above A's 2.4%".
- The rule for the planned date has a branch for every outcome, in one place: ship (goal met, the interval above 0, guardrails held), fix and retest, keep A.
- **Clearing one suspect does not convict the other.** Write what each result of a check would mean under every rival cause before you give it a number. If refunds stay high after the payment bug is fixed, the bug is cleared and the refunds are still unexplained; that is no evidence for the new return policy. Only a comparison that isolates a change can earn its rollout.
- A check with a cut-off says what happens on both sides of it and in between.
- A follow-up test is sized for every line it has to clear: the goal metric and the guardrail (`stats.py size` for each, take the larger).
- A test of a cause compares both groups: a count of complaints in B says nothing until A's are counted the same way.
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

In a full report, write the decision rule down as a `decision_rule` chart before reading the results (X67): goal metric, expected direction, practical significance boundary, alpha, planned sample, and the date and person who set it. List the conditions (quality checks such as SRM, the goal metric, guardrails, deterioration) with pass or fail; the recommendation follows from them, and the checker fails a verdict that differs. A rule without a date gives at most a conditional go. Leave out `alpha` when the plan does not state one: the chart then marks 0.05 as assumed.
When SRM fails, put `data-srm="fail"` on the verdict section: `fill.py` adds a "results invalid" banner over the verdict and the checker requires `hold`.
A difference whose interval contains 0 is not "no effect": the chart prints the smallest difference the sample could detect. A borderline p between 0.01 and 0.05 asks for a re-run. When writing the false positive risk of a win, state the prior success rate and the power it assumes (`stats.py fpr --success-rate <rate> --test <base> <lift> <n per arm>`); at a 10% success rate and 80% power a significant win is false about one time in five, and more often in a weaker test.

## 9. Frameworks added from primary web sources

The frameworks below are T entries in `references/knowledge/methods.md`, sourced from the original papers or official documentation.

| Framework | Entries | Read with |
|---|---|---|
| North Star Metric, driver metrics | T06, T07 | D14 (OMTM), D13 (metric hierarchy) |
| Metric tree | T08 | D12 (growth model) |
| Retention curve and PMF | T10, T11 | V11, S17 |
| Retention definitions, quick ratio, DAU/MAU, L28 | T12, T13, T14 | V13, V02 |
| HEART, RICE | T15, T18 | D10, P24 |

Concepts with no original source found are listed by `python3 -I scripts/cite.py missing`. If you use such a framework, write "no original source" in the references section.

## 10. Observational or randomized

Only a comparison whose groups were assigned at random measures an effect. Campaigns differ in product, creative, audience, start date and the platform's own budget allocation; the people who used a feature chose to use it. Their differences are associations (X53, D32).

- Mark every section that compares segments: `data-design="observational"` or `"randomized"` on the `<section>`. `fill.py` adds a one-line note to an observational one, and the checker warns when a section with a segment chart has neither.
- Keep the word "experiment" (and "A/B test") for randomized tests, in every language. An observational campaign comparison is a "campaign comparison" or a "campaign test (observational)", even when the team calls it an experiment; quote the team's name once if needed.
- Write the comparison's limits once in the section: attribution rule (last touch or first touch), the unit of each count (devices, users), how the denominator was built (a sum of daily unique devices counts a person once per day), and what differs between the groups besides the thing compared.
- An observational difference can still rank segments and choose what to test next. It cannot credit a campaign with the change in the total; that needs a holdout or a randomized split (M30).

## 11. Cost and unit economics

A decision about spend, acquisition or ads is a money decision. Sign-ups without cost cannot tell a cheap channel from an expensive one.

1. Show the cost side per campaign: spend, CPM, CTR, CPC, cost per sign-up, cost per activated sign-up, and when revenue exists, payback or LTV:CAC (M11, M14, M15).
2. Missing spend is the first next action, with a date in days, not weeks: "export spend, impressions and clicks per campaign and day". List it under missing data with the conclusions it blocks. The checker warns when a spend, acquisition or ads decision shows no cost metric and does not request one.
3. When revenue is near zero, ads buy learning, not customers. Frame the budget as a learning budget: the amount the team accepts to spend to answer one question by a date, and the result that ends it.
4. Count the cost of what sign-up gives away (free points, credits, trials) per sign-up; it is part of the acquisition cost.
5. Judge the cost against the goal with its interval: `stats.py cost <spend> <results> --goal <cost>`. The count of results is the uncertain part, so 500,000 won for 40 orders is not "12,500 each" but 9,180 to 17,497.
6. More budget is judged by the extra results it brings, not by the average cost: `stats.py cost ... --from <earlier spend> <earlier results> --next <new budget>`. If the last increase bought almost nothing, doubling buys an unknown. When the extra results cannot be told from none, write the two counts, never a cost per extra result.
   Raise in steps. The line for the next step is today's results plus the added spend divided by the goal cost, which the command prints. A line at the average cost passes even when the added money buys nobody. Report the chance of passing in both cases beside the line, and say what the budget becomes when it is missed.
7. A segment with meaningful exposure and zero conversions gets a stop rule from its upper bound: 0 of 300 visits is at most 1.0% (95% upper bound); if that is below the floor, stop it, or say why it keeps running.

## 12. A verdict that changes behaviour

A verdict that leaves everything as it is has not decided anything. The recommendation says what the team does differently from the status quo.

- Name the change in numbers: budget per week, the number of campaigns kept, stopped and started, the date it takes effect.
- "Hold expansion" or "keep as is" names what is stopped or started now, and what "expansion" means (more budget, more campaigns, a new channel) in numbers.
- If the status quo is the recommendation, say why doing nothing beats each alternative, using the value you get by doing nothing as the base (D27).
- When there is a real choice, put it on the page: the options panel of the decision block compares two to four options, "no change" among them, each with its expected range and what has to be true for it. A reader who disagrees can then point at a row. For a budget, one of them is the same total moved to what works.
- Say what the recommendation gives up, in numbers, on the first screen: fewer sign-ups, a week of delay. The reader meets that number in the first objection anyway.
- The reviewer checks this (item D of `references/review.md`).

## 13. Does the verdict metric fit the product

Before the OMTM and its window are fixed, check how often a person needs the product (V06, V12).

| Product rhythm | Example | Verdict metric |
|---|---|---|
| Daily or weekly habit | Messaging, notes, fitness logs | Day-N or week-N retention of the sign-up cohort |
| Occasional repeat | Travel, tax, a monthly report | Month-N return, or the share who come back for a second use within the natural cycle |
| One-shot result | A single reading, a one-off document, a quiz | Completion and satisfaction of the first use, referral or share rate, cost per completed use; a 7-day reuse window will read near zero by design |

- When the window does not fit the rhythm, keep the team's metric if it was set in advance, and add a secondary metric that fits (time to second use, share rate, second product used).
- Say in the goal row which rhythm was assumed and why. A reuse metric on a one-shot product is a finding about the metric, not only about the users.

## 14. When the data looks like this

| Situation | What to do |
|---|---|
| Only rates without denominators | If there is a numerator, back-calculate. If not, write `{{ref reported 12%}}` and set confidence to low. The first next action is "get the denominator" |
| No baseline | State that next to the verdict, and write why you drew a provisional line from the previous period or a knowledge entry's benchmark |
| One campaign | Judge by the key metric of its objective and its guardrail (`references/frameworks.md` section 1 table), in cost per incremental result where spend is known. Compare with other campaigns in the same period, not with the account total that includes it |
| A strategy or several attempts | Draw the metric tree from the goal (T06, T07, T08). Each attempt is a row in the event log with its goal metric, expectation and checked result |
| Only one period | Do not talk about change. Judge only the level, the interval, and the distance to the baseline |
| A/B test result | Read in the order of section 8 of `references/frameworks.md`. With SRM the verdict is hold, and other metrics are treated only as clues to the cause, not as effects. Judge by where the interval of the difference sits relative to 0 and the practical significance boundary. For a significant win, write the false positive risk from `stats.py fpr`. If there is no practical significance boundary or MDE, assume one and mark it "assumed". A business stage verdict is optional |
| Before/after comparison of a change (redesign, price, deploy) | Follow the before/after item at the end of section 8 of `references/frameworks.md`. First split out the mix shift with `stats.py mix`, and write that the cause cannot be confirmed because it is not an experiment |
| Values that are not rates (revenue per visitor, average time) | Use `stats.py mean`. A CSV with per-user values gives the interval and the interval of the difference. With only a total and a count, it gives "no interval", so do not judge the difference, and ask for per-user values in the next actions |
| Only one or two metrics | Fill the three key numbers with that metric's value, its denominator or n, and its distance to the baseline. Delete the funnel section |
| Small sample | Talk in counts rather than percentages, and draw an interval chart. The default verdict is hold |
| No ad spend | Show sign-ups and conversion per campaign in a `campaigns` chart; it holds every scale-up and cut call. The verdict is not a spend call, and the first next action asks for spend, impressions and clicks per campaign and day, due within days. A campaign with real exposure and zero sign-ups still gets a stop rule from its upper bound |
| The previous period is abnormal (paused ads, outage, tracking change) | Declare the last normal period as the base and compute every change and mix split against it. Show the abnormal comparison only as a labelled sensitivity check (`references/stats-checklist.md` section 15) |
| No sign-ups by source per user | Read reuse on the whole cohort only. The per-campaign reuse cells stay empty with the reason; ask for sign-up date and first source per user, aggregated per campaign and week |
| Fewer than 8 periods | No trend and no target-reach call. Show the pace needed per period (`stats.py pace`, the `pace` chart) and the date the eighth point arrives |
