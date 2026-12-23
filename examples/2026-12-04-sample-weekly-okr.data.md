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
