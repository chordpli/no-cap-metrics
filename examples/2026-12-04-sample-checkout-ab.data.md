# Data table: checkout button copy A/B

This is the step 1 table for `2026-12-04-sample-checkout-ab.ko.html` and `2026-12-04-sample-checkout-ab.en.html`. The bodies are `2026-12-04-sample-checkout-ab.<code>.src.html`. The input is `2026-12-04-sample-checkout-ab.csv` (synthetic) in the same folder.

- Decision to support: whether to switch the button copy to B
- Design: A and B split 50:50. No primary metric or practical margin was given
- Unit of count: visitors are people (assumed), the rest are events

## Values received (two-week totals)

| Metric | A | B |
|---|---|---|
| Visitors | 10,100 | 10,850 |
| Checkout starts | 1,202 | 1,391 |
| Purchases | 484 | 551 |
| Refunds | 20 | 41 |
| Revenue | 14,520,000 KRW | 15,570,000 KRW |

## Computed values

| Value | Command | Result |
|---|---|---|
| SRM | `stats.py srm 10100 10850` | chi-square 26.85, p = 2.2e-07 |
| Allowed range for one re-test week | `stats.py srm 5238 5237 --tolerance` | 5,070 to 5,405 per group |
| Purchase conversion difference | `stats.py diff 484 10100 551 10850` | +0.29 pp, interval -0.30 to +0.87 pp |
| Refund rate difference | `stats.py diff 20 484 41 551` | +3.31 pp, interval +0.42 to +6.19 pp |
| Revenue per visitor | `stats.py mean --sum 14520000 --n 10100` | 1,437.62 KRW, no interval |
| Re-test sample | `stats.py size 0.048 0.0528 --weekly-total 10475` | 32,607 per arm, 7 weeks |
| MDE of a two-week re-test | `stats.py mde 0.0479 10475` | +0.86 pp |

## Assumptions

- Practical margin: 0.5 pp, about 10% relative to purchase conversion (assumed because the team did not set one)
- No business stage verdict (optional for an A/B test)
