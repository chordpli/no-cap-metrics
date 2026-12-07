# Review packet: Sample notes app weekly metrics: should we spend more on ads?

Report: `examples/2026-12-04-sample-weekly-okr.en.html` (lang en). Data: `examples/2026-12-04-sample-weekly-okr.data.md`.
Reviewer: follow `references/review.md`. Do not open the report HTML or its `.src.html`; work from this packet and the data files.

> This review was run on the version before the fixes (threshold on 330 ad sign-ups). The resolutions describe what changed in `2026-12-04-sample-weekly-okr.en.html` and `.ko.html`; both carry the same numbers.

## Conclusions to test

- Verdict: `warn`. Keep ad spend where it is. Watch one more week to see if ad sign-ups stay, then increase.
- Verdict reason: Of the first ad cohort of 40 users, none came back after 7 days. Sign-ups went up, but we do not know yet if they stay.
- Recommendation: Do not raise ad spend. Decide again on Dec 10 with the D7 retention of the ad cohort.
- Reason 1: Only 0.0% (0/40 users) of ad sign-ups came back.
- Reason 2: The sign-up spike came while visiting devices fell. Suspect the counting first.
- Reason 3: Most of the WAU gain is new users. The users who stay did not grow.
- Threshold that would change the decision: On Dec 10, look at the 330 users in the Nov 27 to Dec 3 ad cohort. If 44 or more come back, raise ad spend. If 22 or fewer, cut it. In between, watch one more week.
- Next action 1: Count D7 retention for the 330 users in the ad cohort
- Next action 2: Find in the counting rules why visiting devices fell
- Next action 3: Split WAU into new, retained and resurrected on the dashboard

## Key numbers as shown

| # | Name | Value | Change | n and interval | Confidence |
|---|---|---|---|---|---|
| 1 | D7 retention of ad sign-ups | 0 users | Non-ad sign-ups: 14.2% (29/204 users) | 0 of 40 users, at most 7.5% (95% upper bound) | Confidence low The sample is 40 users. |
| 2 | Sign-up conversion rate | 17.0% | vs last week +9.0 pp | 408 sign-ups/2,400 visiting devices, 95% CI 15.6–18.6% | Confidence low We do not know why it doubled in one week. |
| 3 | New users in weekly active users (WAU) | 55.8% | WAU vs last week +20.9% | 290 new users/520 WAU, 95% CI 51.5–60.0% | Confidence medium The definition of active is not checked yet. |

## Measurement conditions as stated

- Decision served: Whether to raise ad spend (assumed).
- Scope: Web sign-ups of a notes app built on synthetic data.
- Period: Three weeks (Nov 13 to 19, Nov 20 to 26, Nov 27 to Dec 3). Ads started on Nov 24.
- Time grain: The data has three weekly cells. That is too short to group by month, so we only compared week over week (WoW).
- Unit of count: Visits are devices. Sign-ups and active users are people.
- Data: About 3,200 visiting devices in the first week were back-calculated from Sign-up conversion rate 8.0% (256 users/≈3,200 devices). The upper bound for zero uses the rule of three (one-sided 95% upper bound 3/n).
- Missing: No ad spend, no impressions, no definition of active, and no D7 result for the Nov 27 to Dec 3 cohort.

Principles cited: T01, X06, T13, D16, X03, V09, X43, T02, T03

## Data table (step 1)

# Data table: sample memo app weekly metrics

This is the step 1 table for `2026-12-04-sample-weekly-okr.ko.html` and `2026-12-04-sample-weekly-okr.en.html`. The bodies are `2026-12-04-sample-weekly-okr.<code>.src.html`. The data is synthetic, and every number in the reports comes from this table.

- Decision to support: whether to raise ad spend (assumed)
- Event in the same period: ads started on 11/24
- Unit of count: visits are devices, sign-ups and WAU are people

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
| Baseline for an ad cohort of 330 | `stats.py threshold 330 0.10` | above with 44 or more, below with 22 or fewer |
| Test of D7 14.2% to 18.0% | `stats.py size 0.142 0.18 --weekly-total 400` | 1,468 per arm, 8 weeks |

## Missing

Ad spend and impressions, the definition of active, and the D7 result of the 11/27 to 12/3 cohort.

## Findings

| ID | Severity | Finding | Evidence | Fix | Resolution |
|---|---|---|---|---|---|
| R1 | blocker | The threshold and Next action 1 rest on "330 users in the Nov 27 to Dec 3 ad cohort", but no row of the data table gives that count. | Data table has only total sign-ups 408 for 11/27 to 12/3 and no ad/non-ad split for that week; `grep -n 330 examples/2026-12-04-sample-weekly-okr.data.md` finds only line 36, the `threshold 330 0.10` command itself. If 330 were right, non-ad sign-ups would be 408 − 330 = 78, down from 204, an unexplained mix shift. | Add the source row for the 11/27 to 12/3 ad sign-up count (or mark it assumed/estimated), then rerun `stats.py threshold <n> 0.10` with the sourced n. | fixed: the data table now has sign-ups by source for 11/27 to 12/3 (ads 210, non-ad 198), and the threshold uses 210 |
| R2 | major | The 0/40 ad-cohort result can come from broken return tracking for ad users, and no next action checks it. | `stats.py ratio 0 40`: "Zero events is not 0%. ... first check that tracking works (Twyman's law)". `stats.py diff 29 204 0 40`: −14.22 pp, CI −19.67 to −4.53 pp, Fisher p = 0.006232. A gap this clean next to a visiting-device count that fell (see R3) points at identity or attribution, not only at behavior. | Add a next action: confirm ad sign-ups can be matched to later sessions (same user ID, landing domain, cookie consent) before Dec 10; add a trap card for tracking. | fixed: new next action 1 matches the 40 ad sign-ups to later sessions by Dec 8; the zero trap now says a zero can be a tracking gap (X06) |
| R3 | major | The +9.0 pp CVR jump is more likely a denominator problem than a real gain, and the report still shows it as a key number with an interval that implies precision. | `stats.py change 3050 2400`: −650, −21.3% devices in the week ads started, while `stats.py change 244 408`: +67.2% sign-ups. `stats.py diff 244 3050 408 2400`: +9.00 pp, CI +7.23 to +10.80 pp; the CI only covers sampling noise, not a shrinking or redefined denominator (X33). | In key number 2, state that the CVR is not usable until visit counting is checked, or show sign-ups as a count instead of a rate. | rebutted: key number 2 is already graded low ('We do not know why it doubled in one week'), reason 2 says 'The sign-up spike came while visiting devices fell. Suspect the counting first.' (devices 3,050 to 2,400 in the data table), and the trap t-spike covers it; traps are left out of the packet by design. Next action 3 checks the counting rule by Dec 8 |
| R4 | major | Clearing the 10% D7 floor at 44/330 does not justify "raise ad spend" without any cost data. | `stats.py threshold 330 0.10`: 44 or more clears 10%. Non-ad D7 is 14.2% (29/204, CI 10.1 to 19.7%) and the target is 20%; "Missing: No ad spend, no impressions". An ad cohort at 13.3% would be below both non-ad users and target, and cost per retained user is unknown. | Make the raise condition include cost per retained user (spend ÷ D7 retained), or compare against the non-ad cohort (`stats.py threshold 330 --vs 29 204`) instead of the floor. | fixed: the threshold compares the ad cohort with non-ad 29/204 (`stats.py threshold 210 --vs 29 204`: higher with 46 or more, lower with 17 or fewer) and raises spend only once the cost per retained user is known; new next action gets the ad spend (M11) |
| R5 | minor | Two alternative explanations are missing: seasonality and the partial ad week. | The 11/27 to 12/3 week spans the Black Friday to Cyber Monday period; the 40-user ad cohort covers only 11/24 to 26 (3 of 7 days, first days of a campaign, novelty X46). Retained WAU (WAU − new) went 230, 259, 230: `stats.py change 259 230` −11.2%. | Add a line in the conditions for the holiday week and for the 3-day first cohort; keep Reason 3 wording ("did not grow") since retained WAU fell. | fixed: new trap t-season for the three-day first ad cohort and the week after Thanksgiving (D35, X46); the Dec 10 result is judged with the Dec 4 to 10 cohort |
| R6 | minor | Key number 1 shows "0 users" and "at most 7.5%" without the rate format used elsewhere. | `stats.py ratio 0 40`: write as "0.0% (0/40, 95% CI 0.0~8.8%)", rule of three 7.50%, exact 7.22%. Other checks matched: 14.2% (29/204), 17.0% (CI 15.6 to 18.6%), 55.8% (CI 51.5 to 60.0%), WAU +20.9%, D7 −4.1 pp (CI −10.2 to +2.0), back-calc 3,181 to 3,220, size 1,468 per arm, 8 weeks. Ledger: `ledger.py ls --from examples --match ad` → no past decisions. Not an experiment, so SRM and fpr do not apply. | Show the value as "0.0% (0/40)" with the upper bound named "rule of three". | fixed: key number 1 shows 0.0% from {{r 0/40}} with '0/40 users, at most 7.5% (rule of three, 95% upper bound)' |

Verdict after review: `warn`. The direction holds (do not raise spend), but the Dec 10 threshold depends on an unsourced 330 and ignores cost, and ad-user return tracking must be verified before 0/40 is read as behavior. Author: `warn`, unchanged. The threshold now rests on the sourced 210 and on the cost per retained user, and tracking is checked first.

