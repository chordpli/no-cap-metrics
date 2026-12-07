# Data table: online store, one year (synthetic)

This is the step 1 table for `2026-12-05-sample-commerce-year.<code>.html` (ko, en, fr, de, ja, pt-BR). The bodies are `2026-12-05-sample-commerce-year.<code>.src.html`.
The data is the nine CSV files in `2026-12-05-sample-commerce-year.data/`. The first four (daily, cohort, holdout, voc) feed the verdict. The other five (payments, payment_errors, deploys, support, budget) are for role analysis. `gen.py` always produces the same files from a fixed seed.
Decisions to support (assumed): whether to keep the paid social budget at the September level, and whether to roll back the mobile checkout screen.
Period unit: day (2025-11-01 to 2026-12-04, 399 slots), regrouped by week, month, quarter and year.

| Metric | Period | Numerator, denominator, unit | Value | Baseline |
|---|---|---|---|---|
| Revenue | 2026-11 | KRW | 665,186,400 | none |
| Revenue | 2026-10 | KRW | 544,259,600 | none |
| Revenue | 2025-11 | KRW | 629,530,000 | none |
| Purchase conversion | 2026-11 | orders 11,072 / visitors 250,431 | 4.42% | none |
| Purchase conversion | 2026-10 | orders 9,761 / visitors 225,410 | 4.33% | none |
| Mobile purchase conversion | 2026-11 | 5,030 / 156,002 | 3.22% | none |
| Mobile purchase conversion | 2026-10 | 5,406 / 157,784 | 3.43% | none |
| PC purchase conversion | 2026-11 | 6,042 / 94,429 | 6.40% | none |
| PC purchase conversion | 2026-10 | 4,355 / 67,626 | 6.44% | none |
| Mobile checkout completion | 09-17 to 10-14 | 5,130 / 9,089 events | 56.44% | 55% (assumed baseline) |
| Mobile checkout completion | 10-15 to 11-11 | 4,543 / 9,248 events | 49.12% | 55% (assumed baseline) |
| Paid social CAC | 2026-11 | ad spend 39,045,900 KRW / new buyers 2,262 | 17,262 KRW | none |
| Search ads CAC | 2026-11 | ad spend 28,147,300 KRW / new buyers 2,038 | 13,811 KRW | none |
| Holdout purchase rate | 10-05 to 11-01 | 945 / 200,500 users | 0.47% | none |
| Exposed purchase rate | 10-05 to 11-01 | 9,180 / 1,800,000 users | 0.51% | none |
| Attributed ROAS | 10-05 to 11-01 | attributed revenue 209,350,000 KRW / ad spend 98,400,000 KRW | 2.13 | 1 |
| Refunds | 2026-11 | KRW | 44,575,100 | none |

## Computed values

- Incremental purchases ≈ 9,180 − 945 × 1,800,000 / 200,500 = 696. Incremental revenue ≈ 45,382,893 KRW, incremental ROAS 0.46.
- Contribution margin (assumed: cost of goods 55%, payment fee 3%, shipping 3,000 KRW per order) = 226,103,493 KRW, 20,421 KRW per order, 34.0% of revenue.
- Six-month LTV (contribution margin basis) = cumulative revenue per buyer × 34.0%. Paid social 83,843 KRW gives 28,499 KRW, other 104,977 KRW gives 35,683 KRW.
- Device mix decomposition (stats.py mix): mix effect +0.24 pp, rate effect −0.15 pp.
- Holdout SRM: 90:10 design, chi-square 1.12, p 0.29.

## Values used in role analysis

| Role | Value | Period | Calculation |
|---|---|---|---|
| UX, engineering | Mobile payment error events 394/9,089 to 1,062/9,248 | 09-17 to 10-14, 10-15 to 11-11 | payments.csv error_events / attempts |
| UX, engineering | Card input validation errors 90 to 669 (579 of the 668 added) | same | payment_errors.csv, mobile |
| Engineering | Payment API latency median 797 ms, 813 ms. 90th percentile 2,090 ms, 2,089 ms | same | median of daily values |
| Data, engineering | Orders missed by analytics 52/5,182, 52/4,595 (mobile) | same | difference of pg_approved and analytics_orders |
| CS | Payment error contacts 72 (8,931 orders) to 257 (8,926 orders), median handling time 4.9 to 11.8 hours | weeks of 9/14 to 10/11, weeks of 10/12 to 11/8 | support.csv, weekly orders from daily.csv |
| Finance | Paid social budget 30 million KRW against spend of 32.32, 34.79 and 39.05 million KRW | 2026-09 to 11 | budget.csv, daily.csv ad_cost |
| Finance | Contribution margin at cost of goods 50%, 55%, 60%: 257, 226, 195 million KRW. Paid social CAC payback breaks even at 55.8% cost of goods | 2026-11 | contribution margin = net revenue × (1 − cost of goods) − payment revenue × 3% − orders × 3,000 KRW |
| Data | July 14 recorded visitors 1,940, back-calculated 5,662 | 2026-07-14 | 275 orders ÷ conversion on the same day of week in the weeks before and after, 559/11,510 |

## Category labels

The CSV labels are English in every report language. Earlier versions of these files used Korean labels. This is the mapping.

| Column | Korean label | English label |
|---|---|---|
| channel | 검색광고 | search ads |
| channel, channel_group | 소셜광고 | paid social |
| channel | 자연검색 | organic search |
| channel | 직접 | direct |
| channel | 추천 | referral |
| channel_group, code | 그 밖 | other |
| customer | 신규 | new |
| customer | 기존 | returning |
| device | 모바일 | mobile |
| group (holdout.csv) | 노출 | exposed |
| tag | 결제 오류 | payment error |
| tag | 배송 지연 | delivery delay |
| tag | 배송비 | shipping fee |
| tag | 상품 문의 | product question |
| code | 카드 정보 입력 검증 | card input validation |
| code | 본인 인증 시간 초과 | identity verification timeout |
| code | 결제사 응답 오류 | payment gateway error |
| change (deploys.csv) | 상품 상세 이미지 지연 로딩 | lazy loading for product detail images |
| change (deploys.csv) | 결제 화면 한 쪽으로 합침, 카드 번호 입력 칸 자동 나눔 | checkout merged into one page, card number field auto-split |
| change (deploys.csv) | PC 캠페인 배너 | PC campaign banner |
| change (deploys.csv) | 주문 조회 캐시 | order lookup cache |

`PC`, `holdout`, `A`, `B` and all numbers, dates and row orders are unchanged.

## Missing

Cost of goods, shipping cost, feature usage logs, usability tests, region, and competitor figures.
