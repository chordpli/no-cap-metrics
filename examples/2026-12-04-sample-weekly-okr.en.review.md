# Review packet: Sample notes app weekly metrics and the ad spend decision

Report: `examples/2026-12-04-sample-weekly-okr.en.html` (lang en). Data: `examples/2026-12-04-sample-weekly-okr.data.md`.
Reviewer: follow `references/review.md`. Do not open the report HTML or its `.src.html`; work from this packet and the data files.

> The six findings below were raised on the version before the fixes (threshold on 330 ad sign-ups). The resolutions describe what changed in `2026-12-04-sample-weekly-okr.en.html` and `.ko.html`; both carry the same numbers. The packet above the findings, the recount and the checklist were regenerated with `review.py brief` on the fixed report.

## Conclusions to test

- Verdict: `warn`. Keep the three ad campaigns at today's budget as a learning budget. Add no spend before the Dec 10 count.
- Verdict reason: Of the first ad cohort of 40 users, none came back after 7 days. The data has no revenue, so the spend buys learning, not return.
- Recommendation: Do not raise ad spend or add campaigns. Start the D7 count of the 210 ad sign-ups now and decide on Dec 10.
- Reason 1: Only 0.0% (0/40 users) of ad sign-ups came back.
- Reason 2: The sign-up spike came while visiting devices fell. Suspect the counting first.
- Reason 3: WAU rose by 90 against Nov 20–26: new users +119, retained users −29.
- Threshold that would change the decision: On Dec 10, compare the D7 of 210 ad sign-ups with non-ad sign-ups (14.2% (29/204 users)). With 46 or more, raise ad spend only once the cost per retained user is known. With 17 or fewer, stop the three campaigns: the first ad cohort is below the floor even at its upper bound of 7.5%. In between, keep the budget and add the Dec 4 to 10 cohort. Decision owner: Growth lead
- Next action 1: Match ad sign-ups to their later sessions to confirm return visits are tracked
- Next action 2: Count D7 retention for the 210 ad sign-ups and compare with non-ad
- Next action 3: Find in the counting rules why visiting devices fell
- Next action 4: Start the onboarding checklist test on non-ad sign-ups (goal: D7 retention)
- Next action 5: Get ad spend from Nov 24 to Dec 3 and compute the cost per retained user
- Next action 6: Count D7 retention for the 210 ad sign-ups and compare with non-ad
- Next action 7: Find in the counting rules why visiting devices fell
- Next action 8: Count D7 retention for the 210 ad sign-ups and compare with non-ad
- Next action 9: Split WAU into new, retained and resurrected on the dashboard
- Next action 10: Find in the counting rules why visiting devices fell
- Next action 11: Count D7 by notes saved on sign-up day again on the Dec 10 cohort
- Next action 12: Match ad sign-ups to their later sessions to confirm return visits are tracked
- Next action 13: Count D7 retention for the 210 ad sign-ups and compare with non-ad
- Next action 14: Get ad spend from Nov 24 to Dec 3 and compute the cost per retained user
- Next action 15: Count D7 retention for the 210 ad sign-ups and compare with non-ad
- Next action 16: Write the hypothesis, pass rule and sample needed for the ad creative test in the experiment record

## Key numbers as shown

| # | Name | Value | Change | n and interval | Confidence |
|---|---|---|---|---|---|
| 1 | D7 retention of ad sign-ups | 0.0% | Non-ad sign-ups: 14.2% (29/204 users) | 0/40 users, at most 7.5% (rule of three, 95% upper bound) | Confidence low The sample is 40 users. |
| 2 | Sign-up conversion rate | 17.0% | vs last week +9.0 pp | 408 sign-ups/2,400 visiting devices, 95% CI 15.6–18.6% | Confidence low We do not know why it doubled in one week. |
| 3 | New users in weekly active users (WAU) | 55.8% | WAU vs last week +20.9% | 290 new users/520 WAU, 95% CI 51.5–60.0% | Confidence medium The definition of active is not checked yet. |

## Metric definitions as stated

- Decision supported: Whether to raise ad spend (assumed).
- Goal: Retain the users that ads acquire. The metric that judges it is the D7 retention of the ad sign-up cohort. (assumed)
- Scope: Web sign-ups of a notes app built on synthetic data.
- Period: Three weeks (Nov 13 to 19, Nov 20 to 26, Nov 27 to Dec 3). Ads started on Nov 24. Of the 408 sign-ups in the last week, 210 came from ads and 198 did not.
- Baseline: Every change is measured against the week before: Nov 20–26 for sign-ups, sign-up conversion rate and WAU, and the Nov 13–19 cohort for D7, whose latest cohort is Nov 20–26. Both sit inside the natural process limits of the weeks before them (sign-up conversion rate 7.7% to 8.3%, D7 12.8% to 19.1%), so they are normal weeks. Nov 20–26 holds Thanksgiving and the first three days of ads, yet its counts stayed inside those limits, so no period is marked abnormal.
- Time grain: The data has three weekly cells. That is too short to group by month, so we only compared week over week (WoW).
- Unit of count: Visits are devices. Sign-ups and active users are people.
- Data: About 3,200 visiting devices in the first week were back-calculated from Sign-up conversion rate 8.0% (256 users/≈3,200 devices). The upper bound for zero uses the rule of three (one-sided 95% upper bound 3/n).
- Missing data: No ad spend, no impressions, no definition of active, no check that ad sign-ups are matched to later sessions, and no D7 result for the Nov 27 to Dec 3 cohort.

Principles cited: T01, X06, T13, D16, X03, V09, X43, T02, T03, M11, D35, X46

## Comparisons and bases

- Declared base: the week before; no abnormal period declared. Every change is measured against the week before: Nov 20–26 for sign-ups, sign-up conversion rate and WAU , and the Nov 13–19 cohort for D7, whose latest cohort is Nov 20–26. Both sit inside the natural process limits of the weeks before them (sign-up conversion rate 7.7% to 8.3% , D7 12.8% to 19.1% ), so they are normal weeks. Nov 20–26 holds Thanksgiving and the first three days of ads, yet its counts stayed inside those limits, so no period is marked abnormal.

Changes are in percent (rates) or counts; intervals in k/n.

| Body line | Kind | From | To | Shown | Note |
|---|---|---|---|---|---|
| 46 | change | 8 | 17 | +9.0 pp |  |
| 59 | change | 430 | 520 | +20.9% |  |
| 222 | change | 3050 | 2400 | −21.3% |  |
| 243 | change | 8 | 17 | +9.0 pp |  |
| 243 | interval of the difference |  |  | 408/2400">+7.2 to +10.8 pp |  |
| 282 | interval of the difference |  |  | 29/244">−10.2 to +2.0 pp |  |
| 296 | change | 430 | 520 | +20.9% |  |
| 345 | change | 16.0156 | 11.8852 | −4.1 pp |  |
| 345 | interval of the difference |  |  | 29/244">−10.2 to +2.0 pp |  |
| 413 | change | 70.082 | 71.0784 | +1.0 pp |  |
| 413 | interval of the difference |  |  | 290/408">−6.1 to +8.3 pp |  |
| 642 | change | 430 | 520 | +20.9% |  |

## Claims to audit

- (cause or attribution) Driven by new users
- (cause or attribution) Above floor, driven by new users
- (cause or attribution) WAU growth: driven by new users
- (experiment wording) Experiment portfolio
- (experiment wording) One of the two experiments has a hypothesis and a pass rule, and that one takes 16 weeks.
- (experiment wording) Implication Incomplete experiment record confirmed A test run without a pass rule cannot be decided when it ends.
- (experiment wording) Action Write the hypothesis, pass rule and sample needed for the ad creative test in the experiment record Owner Marketing manager Due Dec 8
- (experiment wording) 2 experiments, 3 empty cells, 0 decisions overdue
- (experiment wording) Experiment Hypothesis Goal metric Pass rule, set before the data Sample needed State
- (experiment wording) An experiment without a hypothesis, a goal metric and a pass rule written before the data cannot be decided.
- (experiment wording) Experiments and trust Tracking validation of the doubled sign-up conversion rate , Rule-of-three upper bound Experiment assignment and a sample ratio mismatch (SRM) test (this is not an experiment yet)

## Plans, tests and owners

- Decision owner on the threshold date: Growth lead
- Test by 2026-12-08: predict:  | reject:  | unclear: not stated
- Test by 2026-12-12: predict:  | reject:  | unclear: not stated
- Test by 2026-12-10: predict:  | reject:  | unclear: not stated
- Test by 2026-12-08: predict:  | reject:  | unclear: not stated
- Sizing on 'D7 retention': eligible per week 198; runs as next action 4

## Provenance (review.py trace)

- every k/n pair and every count in the prose is in the data table, and every data section is used

## Data table (step 1)

# Data table: sample memo app weekly metrics

This is the step 1 table for `2026-12-04-sample-weekly-okr.ko.html` and `2026-12-04-sample-weekly-okr.en.html`. The bodies are `2026-12-04-sample-weekly-okr.<code>.src.html`. The data is synthetic, and every number in the reports comes from this table. The step 8 review, with its findings and how each was resolved, is `2026-12-04-sample-weekly-okr.en.review.md`.

- Decision to support: whether to raise ad spend (assumed)
- Event in the same period: ads started on 11/24
- Unit of count: visits are devices, sign-ups and WAU are people

## Sources

| Source | Query | Period and time zone | Pulled at | Rows |
|---|---|---|---|---|
| Sample warehouse, `analytics.daily_visits` (synthetic) | Weekly sign-ups and visiting devices; the query is in the sign-up conversion card of the report | 2026-11-13 to 2026-12-03, KST | synthetic | 3, aggregated |

The other values came from the user (an OKR sheet and the ad dashboard).
The event log has one change in the period: ads started on 11/24 (`E20261124-1`, campaign).

## Values received

| Metric | 11/13 to 19 | 11/20 to 26 | 11/27 to 12/3 | Baseline |
|---|---|---|---|---|
| Visiting devices | not readable | 3,050 | 2,400 | none |
| Sign-ups | 256 | 244 | 408 | none |
| Sign-up CVR | 8.0% | 8.0% | 17.0% | floor 6%, target 15% |
| Used on sign-up day | 180 | 171 | 290 | none |
| WAU | 410 | 430 | 520 | floor 450 |
| New users within WAU | 180 | 171 | 290 | none |
| D7 retention (sign-up cohort) | 41/256 | 29/244 | available 12/10 | floor 10%, target 20% |
| Ad sign-ups in the 11/20 to 26 cohort | | 0/40 | | |
| Non-ad sign-ups in the 11/20 to 26 cohort | | 29/204 | | |
| Sign-ups by source, 11/27 to 12/3 | | | ads 210, non-ad 198 | |

## Back-calculated values

| Value | Calculation | Result | Value used in the report |
|---|---|---|---|
| Visiting devices, 11/13 to 19 | `stats.py back 8.0 --k 256` | 3,181 to 3,220 | about 3,200 |

## Computed values

| Value | Command | Result |
|---|---|---|
| Upper bound of ad cohort D7 | `stats.py ratio 0 40` | rule of three 7.5% |
| Sign-up CVR difference | `stats.py diff 244 3050 408 2400` | +9.0 pp, interval +7.2 to +10.8 pp |
| D7 cohort difference | `stats.py diff 41 256 29 244` | -4.1 pp, interval -10.2 to +2.0 pp |
| Ad cohort of 210 against non-ad 29/204 | `stats.py threshold 210 --vs 29 204` | higher with 46 or more, lower with 17 or fewer; 18 to 45 is the unclear zone (no confirmed difference) |
| Can 210 ad sign-ups be judged against the 10% floor on Dec 10 | `stats.py threshold 210 0.10 --expected 0.075` (0.075 is the 95% upper bound of the first ad cohort, 3/40) | decidable yes: cleared with 30 or more, short with 12 or fewer; at a true 7.5% the likely result is no call (80%), so the Dec 10 threshold compares with non-ad instead |
| Test of D7 14.2% to 18.0%, eligible people only | `stats.py size 0.142 0.18 --weekly-total 198 --observe-days 7` | 1,468 per arm; 198 non-ad sign-ups a week (Nov 27 to Dec 3) can see the checklist, so enrol 15 weeks plus observe 7 days, 16 weeks until the result |
| Signals, 10 weeks, the last judged | `stats.py xmr --rates 240/3100,...,408/2400`; `xmr --rates 38/250,...,29/244`; `xmr 395 ... 520 --neutral` | Sign-up CVR special cause (improvement), limits 7.7% to 8.3%; D7 retention special cause (concern), limits 12.8% to 19.1%; WAU, sign-ups and visiting devices special cause (increase or decrease), not counted as improvements |
| Progress of D7 retention to 20% | `stats.py pace 15.2 16.8 16.1 15.0 16.9 15.5 16.0 11.9 --target 20 --left 4` | 8 points; pace needed +2.0 pp per week; trend forecast 13.0% (interval 8.4% to 17.7%), short of the target |
| Progress of ad sign-ups' D7 | `stats.py pace 0 --target 20 --left 4` | 1 point: no call yet |
| Weekly changes written as counts | `stats.py change 3050 2400`; `change 244 408`; `change 430 520` | visiting devices -650 (-21.3%); sign-ups +164 (+67.2%); WAU +90 (+20.9%) |
| Retained and resurrected users in WAU (WAU minus new users) | `stats.py change 180 410`; `change 171 430`; `change 290 520` | 230, 259, 230 |
| Split of the WAU gain against Nov 20 to 26 | `stats.py change 171 290`; `change 259 230` | new users +119 (171 to 290), retained and resurrected -29 (259 to 230); net +90 |
| Lines of the WAU test (H2, Dec 12) | `stats.py change 259 288` | prediction 259 or fewer (the three-week maximum); 288 is 259 plus 29, the largest weekly move; unclear 260 to 288; rejection 289 or more |
| Lines of the visiting device recount (H1, Dec 8) | `stats.py change 2400 2520`; `change 2400 2521`; `stats.py ratio 408 3000` | rejection 2,520 or fewer, within +120 (+5.0%) of 2,400, a recount tolerance (assumed); prediction 3,000 or more, just under the nine weeks before (3,010 to 3,200), which gives 13.6% (408/3,000); unclear 2,521 to 2,999 |
| Ad sign-up conversion, Nov 27 to Dec 3 | ad visiting devices 420 + 380 + 200 = 1,000; `stats.py ratio 210 1000` | 21.0% (210/1,000) |
| Saving step without Social ads A | (150 - 14)/(290 - 52); `stats.py ratio 136 238`; `stats.py diff 118 171 136 238` | 57.1% (136/238); against 69.0% (118/171) the week before, -11.9 pp, interval -20.9 to -2.4 pp |

## Cohorts and campaigns (synthetic, like the rest of the example)

Day-1 and day-7 return by sign-up cohort, for the cohort table:

| Sign-up cohort | Sign-ups | Back on day 1 | Back on day 7 |
|---|---|---|---|
| 11/13 to 19 | 256 | 96 | 41 |
| 11/20 to 26 | 244 | 85 | 29 |
| 11/20 to 26, non-ad | 204 | 81 | 29 |
| 11/20 to 26, ads | 40 | 4 | 0 |
| 11/27 to 12/3 | 408 | 131 | available 12/10 |

Ad sign-ups of 11/27 to 12/3 by campaign (they add up to the 210 ad sign-ups; non-ad is 198 sign-ups from 1,400 visiting devices):

| Campaign | Visiting devices | Sign-ups |
|---|---|---|
| Search ads | 420 | 96 |
| Social ads A | 380 | 84 |
| Social ads B | 200 | 30 |

The report shows this table twice. The first chart uses only the rows above: no spend and no cohort per campaign were received, so every campaign is "no call yet".
The second chart is marked synthetic in the report and is not used for the verdict. It fills in what would arrive after 12/10, to show the form:

| Campaign | Spend (KRW) | D7 of its own cohort | Cost per retained user (KRW) | Call by the rule, allowed cost 25,000 |
|---|---|---|---|---|
| Search ads | 480,000 | 22 / 96 | 21,818 | scale up |
| Social ads A | 380,000 | 2 / 84 | 190,000 | cut back |
| Social ads B | 150,000 | 6 / 30 | 25,000 | keep (interval straddles the floor) |

## Drop-off points and channels (synthetic, like the rest of the example)

The funnel of Nov 27 to Dec 3 has five steps. Visits and the sign-up screen count devices, the other steps count users. The week before is given for the step comparison.

| Step | Nov 20 to 26 | Nov 27 to Dec 3 |
|---|---|---|
| Visit (devices) | 3,050 | 2,400 |
| Sign-up screen (devices) | 1,070 | 960 |
| Sign-up (users) | 244 | 408 |
| Used on sign-up day (users) | 171 | 290 |
| Saved 2 notes on sign-up day (users), the activation event | 118 | 150 |

The same five steps by channel, Nov 27 to Dec 3. Every column adds up to the row above (2,400, 960, 408, 290, 150).

| Channel | Visit | Sign-up screen | Sign-up | Used on sign-up day | Saved 2 notes |
|---|---|---|---|---|---|
| Search ads | 420 | 230 | 96 | 72 | 50 |
| Social ads A | 380 | 150 | 84 | 52 | 14 |
| Social ads B | 200 | 60 | 30 | 20 | 8 |
| Non-ad | 1,400 | 520 | 198 | 146 | 78 |

After sign-up, the cohort of Nov 20 to 26 (244 sign-ups, 7 days after sign-up):

| Value | Users |
|---|---|
| Used within 7 days | 190 |
| Used on 2 days or more within 7 days | 96 |
| No second day of use ("left"), 244 minus 96 | 148 |
| Left: saved a note, then left | 82 |
| Left: signed up, never used (244 minus 190) | 54 |
| Left: last sync failed | 8 |
| Left: hit the free storage limit | 4 |

D7 retention of the same cohort by notes saved on sign-up day (the rows add up to 29 of 244):

| Notes saved on sign-up day | Sign-ups | Back on day 7 |
|---|---|---|
| None | 73 | 2 |
| 1 | 78 | 9 |
| 2 to 4 | 60 | 10 |
| 5 or more | 33 | 8 |

What the charts compute from these tables (`scripts/charts.py`):

| Value | Chart | Result |
|---|---|---|
| Biggest drop-off before sign-up | `funnel` | Visit to sign-up screen, 1,440 devices; the other drops are 118 of 408 (sign-up to use on sign-up day) and 140 of 290 (use on sign-up day to 2 notes saved) |
| Step conversion against the week before, three steps compared, 98.33% interval of the difference | `step_change` | Visit to sign-up screen +4.9 pp (+1.8 to +8.1), better; sign-up to use on sign-up day +1.0 pp (-7.6 to +10.0), unclear; use on sign-up day to 2 notes saved -17.3 pp (-27.7 to -6.0), worse; sign-up screen to sign-up left out (devices, then users) |
| Biggest drop-off after sign-up | `funnel` | Used within 7 days to used on 2 days or more, 94 users |
| Largest group among the 148 who left | `leavers` | Saved a note, then left: 82 of 148, 55.4% (47.4% to 63.2%) |
| Cells clear of the average | `step_table` | Visit to sign-up screen: Search ads 230/420 above 40.0%, Social ads B 60/200 below. Use on sign-up day to 2 notes saved: Search ads 50/72 above 51.7%, Social ads A 14/52 below; Social ads B 8/20 is under 30 and left with its counts |
| Opportunity at visit to sign-up screen | `opportunity` | 150 x (54.8% / 40.0% - 1) = 55 more users saving 2 notes; simple arithmetic, an upper bound |

## Experiments

| Experiment | Hypothesis | Goal metric | Pass rule | State |
|---|---|---|---|---|
| Onboarding checklist | Writing three notes on day one gives a reason to open the app again | D7 retention | D7 rises and the difference interval is above 0 | planned |
| Ad creative B | not written | Sign-up CVR | not written | running since 11/24 |

## Missing

Ad spend and impressions, the definition of active, whether ad sign-ups are matched to later sessions, and the D7 result of the 11/27 to 12/3 cohort.

## Earlier weeks for the scorecard signal (synthetic)

The scorecard computes natural process limits from the weeks before the latest one (`stats.py xmr`). These earlier weeks are synthetic like the rest of the example.

| Week starting | WAU | Sign-ups / visiting devices | D7 retention of the sign-up cohort |
|---|---|---|---|
| Sep 25 | 395 | 240 / 3,100 | 38 / 250 |
| Oct 2 | 402 | 251 / 3,180 | 44 / 262 |
| Oct 9 | 388 | 236 / 3,050 | 40 / 248 |
| Oct 16 | 410 | 249 / 3,120 | 36 / 240 |
| Oct 23 | 399 | 244 / 3,010 | 43 / 255 |
| Oct 30 | 415 | 255 / 3,150 | 39 / 251 |
| Nov 6 | 405 | 248 / 3,090 | not received |

The signals section also draws use on sign-up day over the same ten weeks (used on sign-up day / sign-ups): 168/240, 178/251, 163/236, 176/249, 170/244, 181/255, 172/248, 180/256, 171/244, 290/408. It stays inside its limits, so the chart folds it under one line.

`stats.py xmr --rates 240/3100,...,244/3050,408/2400` puts the latest Sign-up CVR above its limits; WAU 520 is above its limits too. Both are signals that need explaining, which the scorecard rows do.

## Recount

At least 10 numbers from the conclusions, the key numbers and the tables above, each recomputed with stats.py.

| # | Number as shown | Command | Output | Match |
|---|---|---|---|---|
| 1 | Key number 1: 0.0% (0/40), at most 7.5% (rule of three) | `python3 -I scripts/stats.py ratio 0 40` | 0.00% (0/40), rule of three 7.50% (3/40), exact 7.22% | yes |
| 2 | Key number 2: 17.0%, 95% CI 15.6–18.6% | `python3 -I scripts/stats.py ratio 408 2400` | 17.00%, Wilson 15.55% ~ 18.56% | yes |
| 3 | Key number 2: +9.0 pp vs last week, interval +7.2 to +10.8 pp | `python3 -I scripts/stats.py diff 244 3050 408 2400` | +9.00 pp, 95% CI +7.23 ~ +10.80 pp | yes |
| 4 | Key number 3: 55.8%, 95% CI 51.5–60.0% | `python3 -I scripts/stats.py ratio 290 520` | 55.77%, Wilson 51.47% ~ 59.98% | yes |
| 5 | Key number 3: WAU +20.9%; reason 3: WAU rose by 90 | `python3 -I scripts/stats.py change 430 520` | +90, +20.9% | yes |
| 6 | Reason 3: new users +119 | `python3 -I scripts/stats.py change 171 290` | +119 (171 to 290) | yes |
| 7 | Reason 3: retained users −29 | `python3 -I scripts/stats.py change 259 230` | −29 (259 to 230), −11.2% | yes |
| 8 | Threshold: non-ad 14.2% (29/204); 46 or more higher, 17 or fewer lower | `python3 -I scripts/stats.py threshold 210 --vs 29 204` | base 14.22%; 46 or more (21.90%) higher; 17 or fewer (8.10%) lower | yes |
| 9 | Threshold can decide on Dec 10 (floor form, ad rate at its upper bound) | `python3 -I scripts/stats.py threshold 210 0.10 --expected 0.075` | decidable yes; at 7.5%: pass 0%, short 20%, spanning 80% | yes: the floor form would rarely decide, which is why the threshold compares with non-ad |
| 10 | D7 cohort difference −4.1 pp, interval −10.2 to +2.0 pp | `python3 -I scripts/stats.py diff 41 256 29 244` | −4.13 pp, 95% CI −10.21 ~ +2.00 pp | yes |
| 11 | Onboarding test: 1,468 per arm, 15 weeks to enrol plus 7 days, 16 weeks | `python3 -I scripts/stats.py size 0.142 0.18 --weekly-total 198 --observe-days 7` | 1,468 per arm; 14.8 weeks, rounded 15; with observation 16 weeks | yes |
| 12 | Visiting devices fell −21.3% (−650) | `python3 -I scripts/stats.py change 3050 2400` | −650, −21.3% | yes |
| 13 | Saving step without Social ads A 57.1% (136/238), against 69.0% (118/171) | `python3 -I scripts/stats.py diff 118 171 136 238` | 69.01% to 57.14%, −11.86 pp, CI −20.92 ~ −2.35 pp | yes |
| 14 | Ad sign-up conversion 21.0% (210/1,000) | `python3 -I scripts/stats.py ratio 210 1000` | 21.00%, Wilson 18.59% ~ 23.63% | yes |

## Senior analyst checklist

Answer every row: `pass` with the evidence, or the finding ID (R1, R2, ...).

| Item | Check | Question | Result | Evidence |
|---|---|---|---|---|
| A | Baseline integrity | Is every change measured against one declared, normal base? Recompute the headline change and any mix split against the last normal period | pass | Declared base "the week before": Nov 20–26 for rates and WAU (sign-up CVR 8.0% inside the limits 7.7% to 8.3%), the Nov 13–19 cohort for D7 (16.0% inside 12.8% to 19.1%). Each "to" value in the comparisons table has one base (recount 3, 5, 10) |
| B | Attribution | Does every 'main driver' or 'mostly because of' claim carry a decomposition number and its base? Does it survive the normal base? | pass | "Driven by new users" carries +119 new and −29 retained against Nov 20–26 (recount 6, 7). The Social ads A mix claim was replaced by a split: without Social ads A the step is still 57.1% (136/238) against 69.0% (recount 13). "Volume driven by ad spend" was rewritten as a same-week observation |
| C | Cost and unit economics | For a spend or acquisition decision: spend, CPC, cost per sign-up and per activated user, payback; or are they missing and requested first? Zero-conversion segments with real exposure get a stop rule from the upper bound | pass (R4) | Spend is listed under Missing data and requested by next action 5 (Marketing manager, Dec 10). The verdict calls the spend a learning budget because the data has no revenue. The 0/40 ad cohort gets a stop rule: 17 or fewer of 210 on Dec 10 stops the three campaigns, since its upper bound 7.5% is already below the 10% floor (recount 1, 8) |
| D | Behaviour change | What does the team do differently from the status quo, in budget or campaign count? Does 'keep' name what is stopped or started? | pass | Keep the three campaigns at today's budget, add no spend or campaign before Dec 10; started: the D7 count of the 210 ad sign-ups, session matching and the device recount (next actions 1 to 3) |
| E | Design | Is each comparison randomized? Observational comparisons are not called experiments and say they are not causal | pass | #funnel, #breakdown and #segments carry data-design="observational" with the note fill.py adds; the breakdown says channel differences are not causal, and the notes-saved split calls itself an association that needs a randomized test (next action 4) |
| F | Power realism | Can each threshold or re-judgment pass or fail on its date with its n (stats.py threshold --expected)? Is a planned test sized on the eligible population, with a realistic effect and the same goal metric as its action? | pass | The Dec 10 threshold uses the non-ad comparison, which decides at 17 or fewer and 46 or more (recount 8); the floor form would mostly give no call (recount 9). The onboarding test is sized on 198 eligible non-ad sign-ups a week: 16 weeks (recount 11), goal D7 retention, same as next action 4 |
| G | Provenance | Does every number trace to the data table (the provenance list below)? Does a check on one cohort use that cohort's own number? | pass | `review.py trace`: every k/n pair and every count is in the data table. The Dec 10 count is scoped to the 210 ad sign-ups of Nov 27 to Dec 3; its base is the fixed Nov 20–26 non-ad cohort (29/204), set before the result |
| H | Consistency | Do counts of rows below the floor match the statuses under one rule? Is each metric defined the same way everywhere? | pass | No chip claims a below-floor count; the scorecard has none below (D7 29/244, interval 8.4% to 16.6%, crosses the 10% floor, so "at the floor"). D7, WAU and sign-up CVR use one definition in data-metrics |
| I | Ladder gaps | Do the prediction and the rejection of each test leave results that decide nothing, without an unclear zone and its action? Is each measured quantity scoped to one cohort? | pass | Device recount: unclear 2,521 to 2,999 (show both counts, decide on D7). WAU split: unclear 260 to 288 (one more week, Dec 17). Ad D7: unclear 18 to 45 (keep budget, pool the Dec 4 to 10 cohort). The funnel breakpoint test shares its 10 pp boundary |
| J | Unused data and unsupported claims | Which data sections are unused, and would they change a claim? Is any 'no problem' or 'no bottleneck' claim made without a number? | pass | `review.py trace`: every data section is used. No absence claim; the checker's unsupported rule raised nothing |
| K | Metric fit | Does the verdict metric fit how often people need the product (one-shot or repeat)? Is a secondary metric proposed when the window does not fit? | pass | A notes app is used repeatedly, so D7 return fits the verdict; day-1 return (4/40 ads against 81/204 non-ad) is shown as the earlier signal |
| L | Ownership | Is there a named decision owner (a role is fine) for the decision date, and an owner for the first actions? | pass | Threshold owner: Growth lead. Next actions: Data engineer, Data analyst, Data engineer, Product manager, Marketing manager |

## Findings

| ID | Severity | Finding | Evidence | Fix | Resolution |
|---|---|---|---|---|---|
| R1 | blocker | The threshold and Next action 1 rest on "330 users in the Nov 27 to Dec 3 ad cohort", but no row of the data table gives that count. | Data table has only total sign-ups 408 for 11/27 to 12/3 and no ad/non-ad split for that week; `grep -n 330 examples/2026-12-04-sample-weekly-okr.data.md` finds only line 36, the `threshold 330 0.10` command itself. If 330 were right, non-ad sign-ups would be 408 − 330 = 78, down from 204, an unexplained mix shift. | Add the source row for the 11/27 to 12/3 ad sign-up count (or mark it assumed/estimated), then rerun `stats.py threshold <n> 0.10` with the sourced n. | fixed: the data table now has sign-ups by source for 11/27 to 12/3 (ads 210, non-ad 198), and the threshold uses 210 |
| R2 | major | The 0/40 ad-cohort result can come from broken return tracking for ad users, and no next action checks it. | `stats.py ratio 0 40`: "Zero events is not 0%. ... first check that tracking works (Twyman's law)". `stats.py diff 29 204 0 40`: −14.22 pp, CI −19.67 to −4.53 pp, Fisher p = 0.006232. A gap this clean next to a visiting-device count that fell (see R3) points at identity or attribution, not only at behavior. | Add a next action: confirm ad sign-ups can be matched to later sessions (same user ID, landing domain, cookie consent) before Dec 10; add a trap card for tracking. | fixed: new next action 1 matches the 40 ad sign-ups to later sessions by Dec 8; the zero trap now says a zero can be a tracking gap (X06) |
| R3 | major | The +9.0 pp CVR jump is more likely a denominator problem than a real gain, and the report still shows it as a key number with an interval that implies precision. | `stats.py change 3050 2400`: −650, −21.3% devices in the week ads started, while `stats.py change 244 408`: +67.2% sign-ups. `stats.py diff 244 3050 408 2400`: +9.00 pp, CI +7.23 to +10.80 pp; the CI only covers sampling noise, not a shrinking or redefined denominator (X33). | In key number 2, state that the CVR is not usable until visit counting is checked, or show sign-ups as a count instead of a rate. | rebutted: key number 2 is already graded low ('We do not know why it doubled in one week'), reason 2 says 'The sign-up spike came while visiting devices fell. Suspect the counting first.' (devices 3,050 to 2,400 in the data table), and the trap t-spike covers it; traps are left out of the packet by design. Next action 3 checks the counting rule by Dec 8 |
| R4 | major | Clearing the 10% D7 floor at 44/330 does not justify "raise ad spend" without any cost data. | `stats.py threshold 330 0.10`: 44 or more clears 10%. Non-ad D7 is 14.2% (29/204, CI 10.1 to 19.7%) and the target is 20%; "Missing: No ad spend, no impressions". An ad cohort at 13.3% would be below both non-ad users and target, and cost per retained user is unknown. | Make the raise condition include cost per retained user (spend ÷ D7 retained), or compare against the non-ad cohort (`stats.py threshold 330 --vs 29 204`) instead of the floor. | fixed: the threshold compares the ad cohort with non-ad 29/204 (`stats.py threshold 210 --vs 29 204`: higher with 46 or more, lower with 17 or fewer) raises spend only once the cost per retained user is known, and stops the three campaigns at 17 or fewer; next action 5 gets the ad spend (M11) |
| R5 | minor | Two alternative explanations are missing: seasonality and the partial ad week. | The 11/27 to 12/3 week spans the Black Friday to Cyber Monday period; the 40-user ad cohort covers only 11/24 to 26 (3 of 7 days, first days of a campaign, novelty X46). Retained WAU (WAU − new) went 230, 259, 230: `stats.py change 259 230` −11.2%. | Add a line in the conditions for the holiday week and for the 3-day first cohort; keep Reason 3 wording ("did not grow") since retained WAU fell. | fixed: new trap t-season for the three-day first ad cohort and the week after Thanksgiving (D35, X46); the Dec 10 result is judged with the Dec 4 to 10 cohort |
| R6 | minor | Key number 1 shows "0 users" and "at most 7.5%" without the rate format used elsewhere. | `stats.py ratio 0 40`: write as "0.0% (0/40, 95% CI 0.0~8.8%)", rule of three 7.50%, exact 7.22%. Other checks matched: 14.2% (29/204), 17.0% (CI 15.6 to 18.6%), 55.8% (CI 51.5 to 60.0%), WAU +20.9%, D7 −4.1 pp (CI −10.2 to +2.0), back-calc 3,181 to 3,220, size 1,468 per arm, 8 weeks. Ledger: `ledger.py ls --from examples --match ad`: no past decisions. Not an experiment, so SRM and fpr do not apply. | Show the value as "0.0% (0/40)" with the upper bound named "rule of three". | fixed: key number 1 shows 0.0% from {{r 0/40}} with '0/40 users, at most 7.5% (rule of three, 95% upper bound)' |

Verdict after review: `warn`. The direction holds (do not raise spend), but the Dec 10 threshold depends on an unsourced 330 and ignores cost, and ad-user return tracking must be verified before 0/40 is read as behavior. Author: `warn`, unchanged. The threshold now rests on the sourced 210 and on the cost per retained user, and tracking is checked first.

