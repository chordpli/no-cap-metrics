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
| Purchase conversion | 2025-11 | orders 10,404 / visitors 223,800 | 4.65% | none |
| Mobile purchase conversion | 2025-11 | 5,979 / 156,657 | 3.82% | none |
| PC purchase conversion | 2025-11 | 4,425 / 67,143 | 6.59% | none |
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
| Paid social ad spend | 2026-08 | KRW | 14,702,000 | none |
| Paid social ad spend | 2026-11 | KRW | 39,045,900 | none |
| Holdout test users | 10-05 to 11-01 | exposed 1,800,000 + holdout 200,500 | 2,000,500 | design 90:10 |
| Attributed purchases | 10-05 to 11-01 | platform_attributed_purchases | 3,950 | none |

## Computed values

- Incremental purchases ≈ 9,180 − 945 × 1,800,000 / 200,500 = 696. Incremental revenue ≈ 45,382,893 KRW, incremental ROAS 0.46.
- Contribution margin (assumed: cost of goods 55%, payment fee 3%, shipping 3,000 KRW per order) = 226,103,493 KRW, 20,421 KRW per order, 34.0% of revenue.
- Six-month LTV (contribution margin basis) = cumulative revenue per buyer × 34.0%. Paid social 83,843 KRW gives 28,499 KRW, other 104,977 KRW gives 35,683 KRW. Paid social LTV:CAC against 17,262 KRW at cost of goods 50%, 52%, 55%, 58%, 60%: 1.88, 1.79, 1.65, 1.52, 1.42.
- Device mix decomposition (stats.py mix): mix effect +0.24 pp, rate effect −0.15 pp.
- Holdout SRM: 90:10 design, chi-square 1.12, p 0.29.
- Base: the same month last year (2025-11). Abnormal: 2026-07-14 (visit tracking outage). October 2026 is used only as a marked second base.
- Year over year, 2025-11 to 2026-11: revenue +5.7%; visitors 223,800 to 250,431, +11.9% (stats.py change); order value 60,508 to 60,078 KRW, −0.7% (stats.py per 629530000 10404 --vs 665186400 11072), against 55,759 KRW in 2026-10 (544,259,600 / 9,761); purchase conversion −0.23 pp (95% CI −0.35 to −0.11 pp); mobile −0.59 pp (−0.72 to −0.46 pp, stats.py diff). PC visitors 67,143 to 94,429, +40.6%.
- Device mix against both bases (stats.py mix --base): base 2025-11, mix effect +0.23 pp, rate effect −0.46 pp, of which mobile −0.39 pp and PC −0.06 pp; base 2026-10, mix +0.24 pp, rate −0.15 pp.
- Daily paid social spend (stats.py per): August 474,258 KRW (14,702,000 / 31 days, shown as ₩0.47M), November 1,301,530 KRW (39,045,900 / 30 days, ₩1.30M). The added spend from August to November is 24,343,900 KRW (₩24.34M, about 24,000,000 KRW or ₩24M).
- Attributed ROAS in round numbers: attributed revenue ₩209M / ad spend ₩98M. Incremental purchases 95% interval 109 to 1,252 (1,800,000 × the Newcombe interval of the exposed minus holdout rate).
- Refunds as a share of revenue: 2025-11 41,427,800 / 629,530,000 = 6.58%; 2025-12 42,972,300 / 688,666,200 = 6.24%; 2026-10 33,125,200 / 544,259,600 = 6.09%; 2026-11 44,575,100 / 665,186,400 = 6.70% (mobile 20,357,900 / 303,911,000 and PC 24,217,200 / 361,275,400, both 6.70%). The other months, January to October 2026, run from 5.96% to 6.12%. The December check line is last December rounded up, 6.3%.
- Re-judgment of the checkout screen: about 4,624 checkouts per variant in 4 weeks (half of 9,248). stats.py threshold 4624 0.55 --expected 0.49: 2,610 or more clears 55%, 2,476 or fewer falls short, decidable.
- Next holdout sizing: eligible 2,000,500 users over 4 weeks, 500,125 a week (stats.py per 2000500 4). stats.py size 0.004713 0.0051 --weekly-total 500125: 511,742 per variant, 3 weeks. stats.py mde: 200,500 per variant gives relative 13.3%; a 20% holdout is about 400,100 users, relative 9.3%. The lift seen is relative +8.2%.

## Values used in role analysis

| Role | Value | Period | Calculation |
|---|---|---|---|
| UX, engineering | Mobile payment error events 394/9,089 to 1,062/9,248 | 09-17 to 10-14, 10-15 to 11-11 | payments.csv error_events / attempts |
| UX, engineering | Card input validation errors 90 to 669 (579 of the 668 added) | same | payment_errors.csv, mobile |
| Engineering | Payment API latency median 797 ms, 813 ms. 90th percentile 2,090 ms, 2,089 ms | same | median of daily values |
| Data, engineering | Orders missed by analytics 52/5,182, 52/4,595 (mobile) | same | difference of pg_approved and analytics_orders |
| CS | Payment error contacts 72 (8,931 orders) to 257 (8,926 orders), handling time in hours, mean of the four weekly medians 4.9 to 11.8, of the weekly 90th percentiles 20.8 to 41.1 | weeks of 9/14 to 10/11, weeks of 10/12 to 11/8 | support.csv, weekly orders from daily.csv |
| Finance | Paid social budget 30,000,000 KRW (₩30M) against spend of 32,321,800, 34,792,400 and 39,045,900 KRW (₩32.32M, ₩34.79M, ₩39.05M) | 2026-09 to 11 | budget.csv, daily.csv ad_cost |
| Finance | Contribution margin at cost of goods 50%, 55%, 60%: 257,134,058, 226,103,493 and 195,072,928 KRW (₩257M, ₩226M, ₩195M), 38.7%, 34.0% and 29.3% of revenue. Paid social CAC payback breaks even at 55.8% cost of goods | 2026-11 | contribution margin = net revenue × (1 − cost of goods) − payment revenue × 3% − orders × 3,000 KRW |
| Data | July 14 recorded visitors 1,940, back-calculated 5,662 | 2026-07-14 | 275 orders ÷ conversion on the same day of week in the weeks before and after, 559/11,510 |
| Marketing | Paid social CAC by month 10,979, 10,897, 11,004, 16,712, 17,190, 17,262 KRW; spend per new visitor 487 (August) and 667 (September to November) KRW; new buyers 1,336/30,176 new visitors (August), 2,262/58,569 (November), 926 more | 2026-06 to 11 | daily.csv paid social, customer new: ad_cost / orders, ad_cost / visitors |
| Marketing | Search ads CAC by month 13,484, 13,522, 13,427, 13,426, 14,308, 13,811 KRW. November paid CAC 15,626 KRW (67,193,200 / 4,300 paid new buyers), blended CAC 10,463 KRW (/ 6,422 new buyers) | 2026-06 to 11 | daily.csv ad_cost / new orders |
| Marketing | Paid social visitors 38,687 (August), 75,088 (November). Added spend per added attributed new buyer 26,289 KRW (24,343,900 / 926); two weeks of the attributed difference 432 (926 × 14 / 30), half of it 216 | 2026-08, 2026-11 | daily.csv |
| Finance | Ad spend per order 4,046 KRW (August), 6,069 KRW (November) | 2026-08, 2026-11 | daily.csv ad_cost / orders |
| Finance | Search ads budget 28,000,000 KRW (₩28M) against spend of 22,797,400, 25,381,600 and 28,147,300 KRW (₩22.80M, ₩25.38M, ₩28.15M) | 2026-09 to 11 | budget.csv, daily.csv |
| Finance | Revenue 665,186,400 KRW (₩665M) minus refunds 44,575,100 KRW gives net revenue 620,611,300 KRW (₩621M). Margin per order at cost of goods 50%, 55%, 55.8%, 60%: 23,224, 20,421, 19,973, 17,619 KRW. After ad spend 14,352 KRW per order ((226,103,493 − 67,193,200) / 11,072) | 2026-11 | as above |
| Finance | Paid social cumulative revenue per buyer in the 7 cohorts with 6 full months (9,863 buyers): 51,931 KRW in month 0, 61,376 KRW by month 1, 83,843 KRW by month 6. Other 26,831 buyers: 104,977 KRW by month 6 | cohorts 2025-11 to 2026-05 | cohort.csv |
| Growth | Next-month repeat: paid social 2,703/17,812, other 10,661/44,711 (12 cohorts). Month 6: 605/9,863 and 2,821/26,831. Paid social cohorts 2026-08 195/1,336, 2026-09 292/1,934, 2026-10 312/2,024. Revenue per returning buyer in month 1: 60,983 KRW paid social, 59,228 KRW other | cohorts | cohort.csv |
| Growth | November funnel, mobile: visitors 156,002, product views 96,788, carts 21,327, checkouts 10,234, orders 5,030. PC: 94,429, 58,575, 12,895, 8,409, 6,042. New 6,422/153,698, returning 4,650/96,733 | 2026-11 | daily.csv |
| UX, engineering | Mobile checkout completion from daily.csv orders / checkouts 5,130/9,089 and 4,543/9,248; PC 3,817/5,287 and 4,471/6,202. PC error events 161/5,287 and 197/6,202. Paid social share of mobile checkouts 2,767/9,089 and 2,718/9,248. Direct mobile orders / checkouts 832/1,366 and 737/1,402 | 09-17 to 10-14, 10-15 to 11-11 | daily.csv, payments.csv |
| UX, engineering | Mobile error codes before and after: card input validation 90, 669; identity verification timeout 120, 159; payment gateway error 103, 134; other 81, 100 | same | payment_errors.csv |
| CS | Four weeks before and after, tickets (per 1,000 orders): delivery delay 170 (19.0), 185 (20.7); shipping fee 112 (12.5), 109 (12.2); product question 491 (55.0), 454 (50.9); payment error 72 (8.1), 257 (28.8). Handling hours, mean of the four weekly medians, then of the 90th percentiles: delivery delay 9.5 to 9.3, 31.5 to 29.1; shipping fee 2.8 to 3.1, 10.1 to 9.6; product question 4.3 to 3.6, 13.7 to 14.3. Payment error tickets a week: 16, 21, 17, 14, 20 before the release, then 58, 68, 71, 60, 51, 75, 59, 66 | weeks of 9/7 to 11/30 | support.csv |
| Data | Daily rows 7,980 (channel × new and returning × device × day) | 2025-11-01 to 2026-12-04 | daily.csv |

## Period regroupings

fill.py regroups the daily orders and visitors of `daily.csv` for the periods charts. These are the sums it shows, recomputed from the CSV. The weekly grain has 58 weeks, 56 complete; the chart shows the last 26.

- Last 14 days, orders/visitors (day, then 7 days ending that day): 12-04 375/8,570, 2,843/65,069; 12-03 359/8,196, 3,104/70,616; 12-02 368/7,967, 3,087/70,053; 12-01 370/8,005, 3,059/69,493; 11-30 436/9,665, 3,015/68,785; 11-29 485/11,751, 2,932/66,709; 11-28 450/10,915, 2,825/64,037; 11-27 636/14,117, 2,741/61,775; 11-26 342/7,633, 2,458/55,461; 11-25 340/7,407, 2,446/55,158; 11-24 326/7,297, 2,444/54,837; 11-23 353/7,589, 2,454/54,535; 11-22 378/9,079, 2,436/54,283; 11-21 366/8,653, 2,439/54,569
- Jul 14 275/1,940; Jul 7 and Jul 21 together 559/11,510 (277/5,718 and 282/5,792); 7 days ending 2025-12-05, the same weekdays a year before the last 7 days: 2,813/60,603
- Weeks from Monday, orders/visitors: 06-01 2,086/44,907; 06-08 2,072/44,408; 06-15 2,110/44,760; 06-22 2,102/44,629; 06-29 2,031/43,586; 07-06 1,980/42,288; 07-13 2,022/39,356; 07-20 1,999/42,967; 07-27 2,016/43,183; 08-03 2,019/43,156; 08-10 2,023/43,126; 08-17 2,019/43,017; 08-24 1,998/42,776; 08-31 2,163/48,042; 09-07 2,173/47,974; 09-14 2,189/48,156; 09-21 2,173/48,377; 09-28 2,252/49,476; 10-05 2,317/51,124; 10-12 2,169/50,663; 10-19 2,132/50,645; 10-26 2,170/52,186; 11-02 2,455/54,849; 11-09 2,457/55,739; 11-16 2,436/54,283; 11-23 2,932/66,709
- Week in progress: 2026-11-30 to 12-04 1,908/42,403, previous same days 2026-11-23 to 11-27 1,997/44,043
- Months, orders/visitors: 2025-11 10,404/223,800; 2025-12 11,350/242,956; 2026-01 8,809/189,068; 2026-02 7,265/156,176; 2026-03 10,118/217,129; 2026-04 8,909/190,522; 2026-05 9,675/208,125; 2026-06 8,961/190,967; 2026-07 8,843/185,265; 2026-08 8,950/191,800; 2026-09 9,344/206,174; 2026-10 9,761/225,410; 2026-11 11,072/250,431
- Month in progress: 2026-12-01 to 12-04 1,472/32,738, 2026-11-01 to 11-04 1,385/31,361, 2025-12-01 to 12-04 1,519/31,787
- Quarters, orders/visitors: Q1 2026 26,192/562,373; Q2 2026 27,545/589,614; Q3 2026 27,137/583,239. In progress: Q4 2026 to 12-04 (65 days) 22,305/508,579, 2026-07-01 to 09-03 (65 days) 18,696/396,489

- Revenue by week from Monday, KRW (in 10,000 KRW): 06-01 116,859,900 (11,686); 06-08 115,553,800 (11,555); 06-15 118,644,400 (11,864); 06-22 118,063,400 (11,806); 06-29 113,938,800 (11,394); 07-06 111,256,700 (11,126); 07-13 112,670,800 (11,267); 07-20 112,162,500 (11,216); 07-27 113,902,500 (11,390); 08-03 113,446,600 (11,345); 08-10 113,705,300 (11,371); 08-17 113,373,000 (11,337); 08-24 112,515,800 (11,252); 08-31 120,817,700 (12,082); 09-07 121,687,600 (12,169); 09-14 122,032,200 (12,203); 09-21 121,202,100 (12,120); 09-28 125,650,100 (12,565); 10-05 129,372,500 (12,937); 10-12 120,618,500 (12,062); 10-19 117,799,300 (11,780); 10-26 122,981,800 (12,298); 11-02 147,946,800 (14,795); 11-09 148,498,900 (14,850); 11-16 145,841,400 (14,584); 11-23 174,229,200 (17,423)
- Revenue by month, KRW (in 10,000 KRW): 2025-11 629,530,000 (62,953); 2025-12 688,666,200 (68,867); 2026-01 491,699,200 (49,170); 2026-02 409,388,200 (40,939); 2026-03 568,205,800 (56,821); 2026-04 500,995,700 (50,100); 2026-05 541,842,100 (54,184); 2026-06 502,522,000 (50,252); 2026-07 496,353,300 (49,635); 2026-08 502,627,600 (50,263); 2026-09 521,031,700 (52,103); 2026-10 544,259,600 (54,426); 2026-11 665,186,400 (66,519)
- Revenue by quarter, KRW (in 10,000 KRW): Q1 2026 1,469,293,200 (146,929); Q2 2026 1,545,359,800 (154,536); Q3 2026 1,520,012,600 (152,001)
- Revenue in progress, KRW (in 10,000 KRW): week of 11-30 to 12-04 115,912,800 (11,591), 11-23 to 11-27 118,920,000 (11,892); 2026-12-01 to 12-04 88,703,800 (8,870), 2026-11-01 to 11-04 83,923,500 (8,392), 2025-12-01 to 12-04 91,478,900 (9,148); Q4 2026 to 12-04 1,298,149,800 (129,815), 2026-07-01 to 09-03 1,049,780,700 (104,978); last 7 days 171,222,000 (17,122), previous 7 days 163,365,300 (16,337), a year before 170,096,700 (17,010)

- The ko and ja reports write amounts in units of ten thousand (3,905만 원, 3,905万ウォン). `review.py trace` reads those as rounded numbers.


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
