# Data table: checkout button copy A/B

This is the step 1 table for `2026-12-04-sample-checkout-ab.ko.html` and `2026-12-04-sample-checkout-ab.en.html`. The bodies are `2026-12-04-sample-checkout-ab.<code>.src.html`. The input is `2026-12-04-sample-checkout-ab.csv` (synthetic) in the same folder.

- Decision to support: whether to switch the button copy to B
- Design: A and B split 50:50. No primary metric or practical margin was given
- Unit of count: visitors are people (assumed), the rest are events
- Base: control A over the same two weeks; B's share of visitors is compared with the design split of 50%

## Values received (two-week totals)

| Metric | A | B |
|---|---|---|
| Visitors | 10,100 | 10,850 |
| Checkout starts | 1,202 | 1,391 |
| Purchases | 484 | 551 |
| Refunds | 20 | 41 |
| Revenue | 14,520,000 KRW (1,452만 원) | 15,570,000 KRW (1,557만 원) |

## Values received (by week)

| Variant | Week | Visitors | Checkout starts | Purchases | Refunds | Revenue (KRW) |
|---|---|---|---|---|---|---|
| A | 1 | 5,120 | 612 | 248 | 9 | 7,440,000 |
| A | 2 | 4,980 | 590 | 236 | 11 | 7,080,000 |
| B | 1 | 5,490 | 702 | 281 | 19 | 8,010,000 |
| B | 2 | 5,360 | 689 | 270 | 22 | 7,560,000 |

## Computed values

All values below come from `python3 -I scripts/stats.py`.

| Value | Command | Result |
|---|---|---|
| SRM | `stats.py srm 10100 10850` | chi-square 26.85, p = 2.2e-07 (0.0000002) |
| SRM week 1, week 2 | `stats.py srm 5120 5490`, `stats.py srm 4980 5360` | p = 0.00033, p = 0.00019 |
| B's share of visitors, two weeks | `stats.py ratio 10850 20950` | 51.79% (10,850/20,950), interval 51.11 to 52.47% |
| B's share, week 1 and week 2 | `stats.py ratio 5490 10610`, `stats.py ratio 5360 10340` | 51.74% (5,490/10,610), 51.84% (5,360/10,340) |
| Extra visitors in B | `stats.py change 10100 10850` | +750 |
| Largest B count without SRM against A's 10,100 (dedup test boundary) | `stats.py srm 10100 10573`, `stats.py srm 10100 10574` | p = 0.001003 at 10,573; p = 0.00098 at 10,574 |
| Allowed range for one re-test week | `stats.py srm 5238 5237 --tolerance` | 5,070 to 5,405 per group |
| Purchase conversion difference | `stats.py diff 484 10100 551 10850` | +0.29 pp, interval -0.30 to +0.87 pp |
| Purchase conversion difference, week 1 and week 2 | `stats.py diff 248 5120 281 5490`, `stats.py diff 236 4980 270 5360` | +0.27 pp (-0.56 to +1.10), +0.30 pp (-0.54 to +1.13) |
| Checkout start rate difference | `stats.py diff 1202 10100 1391 10850` | +0.92 pp, interval +0.03 to +1.81 pp, p-value 0.0435 |
| Net purchases (purchases minus refunds) | `stats.py change 484 464`, `stats.py change 551 510` | A 464 (484 - 20), B 510 (551 - 41) |
| Net purchase rate difference | `stats.py diff 464 10100 510 10850` | 464/10,100 vs 510/10,850, +0.11 pp, interval -0.47 to +0.68 pp |
| Net purchases per purchase | `stats.py ratio 464 484`, `stats.py ratio 510 551` | 464/484, 510/551 |
| Refund rate difference | `stats.py diff 20 484 41 551` | +3.31 pp, interval +0.42 to +6.19 pp |
| Refund rate difference, week 1 and week 2 | `stats.py diff 9 248 19 281`, `stats.py diff 11 236 22 270` | +3.13 pp (-0.80 to +7.08), +3.49 pp (-0.93 to +7.87) |
| Extra refunds in B | `stats.py change 20 41` | +21 |
| Refund count that makes B higher than A, on 551 purchases | `stats.py threshold 551 --vs 20 484` | 39 or more |
| Refund count that makes B higher than A, on 519 purchases | `stats.py threshold 519 --vs 20 484` | 37 or more |
| Revenue per visitor | `stats.py per 14520000 10100 --vs 15570000 10850` | A 1,437.62 KRW (shown 1,438), B 1,435.02 KRW (shown 1,435), no interval |
| Revenue per purchase | `stats.py per 14520000 484 --vs 15570000 551` | A 30,000 KRW, B 28,257.71 KRW (shown 28,258) |
| Revenue per purchase by week | `stats.py per 7440000 248 --vs 7080000 236`, `stats.py per 8010000 281 --vs 7560000 270` | A 30,000 and 30,000 KRW; B 28,505.34 (shown 28,505) and 28,000 KRW |
| B orders implied by revenue at 30,000 KRW | `stats.py per 15570000 30000`, `stats.py per 8010000 30000`, `stats.py per 7560000 30000` | 519 (two weeks), 267 (week 1), 252 (week 2) |
| B purchases without revenue | `stats.py change 551 519`, `stats.py change 281 267`, `stats.py change 270 252` | -32, -14, -18 |
| Dedup test boundary: half of the 32 explained | `stats.py per 32 2`, `stats.py change 551 535` | 16, so 535 unique orders |
| B conversion at 519 orders | `stats.py ratio 519 10850`, `stats.py diff 484 10100 519 10850` | 4.78% (519/10,850); -0.01 pp against A |
| Re-test sample | `stats.py size 0.048 0.0528 --weekly-total 10475` | 32,607 per arm, 7 weeks |
| Re-test sample for the observed gap | `stats.py size 0.048 0.0508 --weekly-total 10475` | 94,025 per arm, 18 weeks |
| Can the 7-week threshold decide | `stats.py threshold 32607 0.0479 --expected 0.0528` | decidable; whole interval above A's 4.79% with 98% probability |
| MDE of this test (10,100 per arm) | `stats.py mde 0.0479 10100` | +0.88 pp |
| Chance that at least one of five rate comparisons looks significant with no effect | 1 − 95% to the fifth power | 22.6% |
| MDE of a two-week re-test | `stats.py mde 0.0479 10475` | +0.86 pp |

## Assumptions

- Practical margin: 0.5 pp, about 10% relative to purchase conversion (assumed because the team did not set one)
- Eligible weekly inflow for the re-test: 10,475 visitors who reach the checkout step and see the button (both arms; the two-week average of 20,950)
- Single price of 30,000 KRW per order, inferred from A's revenue matching 30,000 times its purchases to the won in both weeks
- No business stage verdict (optional for an A/B test)
