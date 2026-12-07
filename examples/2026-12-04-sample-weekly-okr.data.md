# Data table: sample memo app weekly metrics

This is the step 1 table for `2026-12-04-sample-weekly-okr.ko.html` and `2026-12-04-sample-weekly-okr.en.html`. The bodies are `2026-12-04-sample-weekly-okr.<code>.src.html`. The data is synthetic, and every number in the reports comes from this table. The step 8 review, with its findings and how each was resolved, is `2026-12-04-sample-weekly-okr.en.review.md`.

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
| Ad cohort of 210 against non-ad 29/204 | `stats.py threshold 210 --vs 29 204` | higher with 46 or more, lower with 17 or fewer |
| Test of D7 14.2% to 18.0% | `stats.py size 0.142 0.18 --weekly-total 400` | 1,468 per arm, enrollment 7.3 weeks plus 7 days for D7, 9 weeks |

## Missing

Ad spend and impressions, the definition of active, whether ad sign-ups are matched to later sessions, and the D7 result of the 11/27 to 12/3 cohort.
