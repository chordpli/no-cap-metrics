# Glossary

The glossary keeps the industry terms of a report short in the body and explained on demand. The body uses the term alone, with no explanation in parentheses. A tooltip and a collapsible list at the end of the report carry the definitions.

## One file per report language

Each report language has its own glossary at `locales/<code>/glossary.md`: `ko`, `en`, `fr`, `de`, `ja` and `pt-BR`. `scripts/l10n.py` picks the file of the report language (`<html lang>`) and falls back to `en` when the file is missing. All files have the same rows in the same order and the same principle IDs, so a term means the same thing in every language.

## Columns

| Column | Meaning |
|---|---|
| Preferred term | The word the report uses, as practitioners in that language say it. English loanwords stay where analysts use them (CAC, ROAS, holdout). |
| English | The English name. Shown in the tooltip when it differs from the term. |
| Definition | One or two plain sentences. It is the tooltip text, word for word. |
| Find | Comma-separated forms as they appear in a report body, including common plurals and inflections. |
| Avoid | Comma-separated vague or wrong wordings to replace with the term. Often empty. Never a word that is also in Find. |
| Principles | IDs of the principles in `references/knowledge/` that the term comes from. Empty for skill words. |

## How the scripts use it

- `scripts/fill.py` wraps the first occurrence of each term in each section in a dotted-underline tooltip (`span.term`) that shows the definition. At most 12 terms are wrapped per section. Matching is case-sensitive, respects word boundaries and tries the longest Find word first. Find words must be at least 2 characters and start with a letter. Macro output, charts, code, links, and the sources and glossary sections are not wrapped.
- The `{{glossary}}` macro lists only the terms whose Find words appear in the body, in table order, in a collapsible "N terms" block.
- `scripts/check` gives a warning for each Avoid word found in the body text, and a second warning when a report uses both the preferred term (or a Find form) and an Avoid word of the same row ("two names for one concept"). Latin words match on word boundaries; Korean, Japanese and Chinese words match anywhere.
- The header row is the row right above the `|---|` separator; its words do not matter, so each language names its columns in its own words.

## Adding a language

1. Copy `locales/en/glossary.md` to `locales/<code>/glossary.md`.
2. Translate the header row. If its first cell is a new word, add it to `GLOSSARY_HEADS` in `scripts/fill.py` and to the header list in `scripts/check`.
3. Keep every row, the row order and the Principles column. Write the term practitioners in that language use, a plain definition, and the Find forms as they appear in a report body.
4. Fill Avoid only where a common wrong or vague wording exists.
5. Check the row count: `cd scripts && python3 -c "import l10n,fill; l10n.use('<code>'); print(len(fill.load_glossary()))"` must match the other languages.

## English terms

The same table as `locales/en/glossary.md`. The first column is the preferred term; "Avoid" lists competing names that the checker flags.

### Metrics and structure

| Preferred term | English | Definition | Find | Avoid | Principles |
|---|---|---|---|---|---|
| North Star Metric | North Star Metric | The one metric the team aligns on. It captures both the value customers get and the business result. | North Star Metric, North Star | Northstar | T06 |
| driver metric | driver metric, input metric | A metric the team moves directly to push the North Star Metric or a goal metric up. | driver metric, driver metrics, input metric, input metrics |  | T07, D07 |
| goal metric | goal metric | The metric the decision is judged on. In an experiment it is set before the start. | goal metric, goal metrics | primary metric, success metric, target metric | D07, X30 |
| guardrail metric | guardrail metric | A metric that must not get worse while the goal metric goes up. If it gets worse, the report warns about it separately from the verdict. | guardrail metric, guardrail metrics, guardrail, guardrails | safety metric, protection metric | D07 |
| OMTM | One Metric That Matters | The one metric used for the verdict at the current business stage. | OMTM, One Metric That Matters |  | D14 |
| metric tree | metric tree | A tree that splits a large metric into products and sums. Use it to find which branch moved. | metric tree, metric trees |  | T08 |
| funnel | funnel | The steps from visit to sign-up, activation and purchase, and the share of users left at each step. | funnel, funnels |  | D25 |
| AARRR | acquisition, activation, retention, revenue, referral | A framework that splits product metrics into five stages: acquisition, activation, retention, revenue and referral. | AARRR | pirate metrics | D11 |
| activation | activation | The state where a signed-up user first experiences the core value of the product. The team defines what counts as activation. | activation |  | V07 |
| conversion rate | conversion rate (CVR) | Of the users who entered a step, the share who moved on to the next step. | conversion rate, conversion rates, CVR | conversion ratio | D25 |
| acquisition channel | acquisition channel (paid, owned, referral, direct) | The way a user arrived. Paid is advertising and owned is your own channels. Referral is other sites and shared links, and direct is traffic with no known source. | acquisition channel, acquisition channels, paid channel, paid channels, owned channel, owned channels, referral traffic, direct traffic |  | M18 |
| dark social | dark social | Visits from links shared through messaging apps and email that leave no source and are counted as direct. | dark social |  | M18 |
| HEART | Happiness, Engagement, Adoption, Retention, Task success | A framework for choosing user experience metrics in the order goals, signals, metrics. | HEART |  | T15, D10 |

### Activity and retention

| Preferred term | English | Definition | Find | Avoid | Principles |
|---|---|---|---|---|---|
| WAU | weekly active users | The number of users active at least once in a week. State what counts as activity. | WAU, weekly active users | weekly users | T13 |
| DAU/MAU | DAU/MAU ratio | The average share of monthly active users who come on a given day. It shows how often people visit. | DAU/MAU, stickiness |  | T14 |
| L28 | L28 (days active in last 28 days) | The distribution of how many of the last 28 days each user was active. It shows frequent users better than DAU/MAU alone. | L28, L7 |  | T14 |
| new, retained, resurrected | new, retained, resurrected | Active users split into those who came for the first time this period, those who also came last period, and those who came back after a break. | new users, resurrected users, resurrected |  | T13 |
| quick ratio | quick ratio | (new + resurrected) / churned. Above 1 means more users come in than leave. | quick ratio |  | T13 |
| cohort | cohort | A group of users who joined in the same period. Retention is tracked cohort by cohort. | cohort, cohorts |  | D20, V09 |
| D7 retention | D7 retention | The share of users who came back on day 7 (or within 7 days) after joining. State whether it is N-day, unbounded (any time after that day) or a bracket. | D7, D1, D30 | 7-day survival | T12 |
| retention curve | retention curve | The line that joins a cohort's retention day by day. If it flattens instead of falling to 0, some users stay. | retention curve, retention curves |  | T10 |
| PMF | product-market fit | The state where the product meets a market need, so users stay and grow on their own. | PMF, product-market fit | product market fit | T10, T11 |
| mix shift | mix shift | The overall rate moves because the share of each group changes while each group's own rate stays the same. | mix shift, mix shifts, composition shift |  | X43, M08 |

### Statistics and experiments

| Preferred term | English | Definition | Find | Avoid | Principles |
|---|---|---|---|---|---|
| confidence interval | confidence interval | If you measured the same way many times, 95% of these ranges would contain the true value. All intervals in this report are 95% confidence intervals. | confidence interval, confidence intervals, CI | error range | X10 |
| Wilson interval | Wilson score interval | A confidence interval for a rate. It never goes below 0, even with a small sample or a rate near 0. | Wilson |  | T02 |
| Newcombe interval | Newcombe interval | A confidence interval for the difference between two rates. Judge by whether this interval contains 0, not by whether the two separate intervals overlap. | Newcombe, difference interval |  | T03 |
| rule of three | rule of three | A way to estimate the 95% upper bound as 3/n when there are 0 events. | rule of three |  | T01 |
| SRM | sample ratio mismatch | The variant sizes in an experiment differ from the planned split. With an SRM, other metrics are not interpreted as effects. | SRM, sample ratio mismatch | group size mismatch, traffic imbalance | X04 |
| MDE | minimum detectable effect | The smallest difference the chosen sample size and power can detect. A smaller difference means "not seen", not "none". | MDE, minimum detectable effect | smallest detectable difference | T05 |
| practical significance boundary | practical significance boundary | The difference the team agreed must be reached before it changes a decision. If the team set none, the value is an assumption and is marked "(assumed)". | practical significance boundary, practical significance | practical threshold, practical boundary, meaningful difference | T05 |
| statistical power | statistical power | The probability that an experiment detects a difference when one exists. Usually set to 80%. | statistical power |  | X17, X21 |
| sample size | sample size | The number of people needed in each variant of an experiment. It follows from the baseline rate and the MDE. | sample size, sample sizes, per variant | per arm | T04, X19 |
| threshold | threshold | A number set in advance. If the value crosses it, the decision changes. | threshold, thresholds | cutoff line, cut-off line | D16 |

### Cost and revenue

| Preferred term | English | Definition | Find | Avoid | Principles |
|---|---|---|---|---|---|
| CAC | customer acquisition cost | Ad spend per new customer. Paid CAC divides by customers who came from ads only. Blended CAC divides by all new customers. | CAC, customer acquisition cost |  | M11, M15 |
| CAC payback period | CAC payback period | The number of months it takes for a customer's contribution margin to pay back the CAC. | CAC payback period, CAC payback, payback period |  | M14 |
| ROAS | return on ad spend | Revenue divided by ad spend. If it uses the revenue the ad tool attributes, it includes revenue that would have happened without the ads. | ROAS, return on ad spend | ad ROI | M20 |
| attribution | attribution | Giving credit for one conversion to one ad or channel. Attributed conversions are not incremental conversions, and their count is usually higher. | attribution, attributed |  | M34 |
| incrementality | incrementality, lift | The extra amount compared with no ad or no change. It is measured with a holdout or an experiment. Incremental revenue divided by ad spend is incremental ROAS (iROAS). | incrementality, incremental, iROAS |  | M30 |
| holdout | holdout group | A group of users deliberately left out of an ad or a change. It is the baseline for measuring incrementality. | holdout group, holdout groups, holdout, holdouts | hold-out, hold out group | M30, M32 |
| MMM | marketing mix modeling | A model that estimates each channel's contribution from time series of ad spend and revenue by channel. It is calibrated with incrementality test results. | MMM, marketing mix modeling, marketing mix model |  | M38, M40 |
| LTV | customer lifetime value | The net profit a customer generates over the whole relationship. It is calculated from contribution margin, not revenue. | LTV, CLV, lifetime value |  | V48 |
| contribution margin | contribution margin | Revenue minus the variable costs of each sale, such as cost of goods, fees and shipping. | contribution margin |  | S47 |

### Periods

| Preferred term | English | Definition | Find | Avoid | Principles |
|---|---|---|---|---|---|
| YoY | year over year | Change compared with the same period a year earlier. For metrics with seasonality, judge on this rather than on the previous period. | YoY, year over year, year-over-year |  | X58 |
| period over period | DoD, WoW, MoM, QoQ | Change compared with the previous day, week, month or quarter. Check that the length and the day-of-week mix are the same. | WoW, MoM, QoQ, period over period |  | D35, X45 |
| moving average | moving average | A line made of the average of the last few days, moved forward one day at a time. A 7-day moving average removes the day-of-week effect. | moving average, moving averages, rolling average |  | X59 |
| seasonality | seasonality | Ups and downs that repeat by year, month or day of week. A day-of-week index is the average for one day of the week divided by the overall average. | seasonality, day-of-week index |  | X57 |
| growth accounting | growth accounting | Splitting a change in active users or revenue into what came in new, what grew and what was lost. | growth accounting |  | T13, X60 |

### Skill words

Labels on the report screen that this skill defines. The body does not explain them; the tooltip and the glossary list do.

| Preferred term | English | Definition | Find | Avoid | Principles |
|---|---|---|---|---|---|
| verdict | verdict (go, conditional go, stop, hold) | The conclusion of this report: go, conditional go, stop or hold. | verdict |  |  |
| confidence grade | confidence grade | How much to trust a key number. High means the counts and definitions were checked. Medium means a value was back-calculated or its definition was not checked. Low means question this value first. | confidence grade |  | T17 |
| certainty | likelihood wording (confirmed, suspected, possible) | How sure the report is about one interpretation trap. Confirmed means checked against the data and the calculation. Suspected means there are signs. Possible means it is only a possibility. | certainty |  | T17 |
| back-calculation | back-calculation | A count worked out backwards from a rate and its numerator (or denominator). It is marked with ≈ in the report. | back-calculated, back-calculation, ≈ |  |  |
| assumption | assumption | A value set to make a judgment when the data did not include it. It is marked with "(assumed)" in the report. | (assumed) |  |  |
