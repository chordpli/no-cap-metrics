# Reading by role

The role chips in the reader's bar, right under the decision, follow this file. The section 1 rules are what `scripts/fill.py` uses to set `data-roles` on each block, and the section 2 table decides what to analyze for each role.
Picking a role in the chips shows only that role's blocks. The rest collapse into one line per section, "N for other roles hidden".
The verdict, key numbers, decision, the background section, metric definitions and the trust group (SRM, guardrail deterioration, measurement trust) stay visible whatever chips are chosen.

## 1. Chip and block rules

The role table is read from the `"roles"` key of `locales/<code>/strings.json`, one row per role: `[id, name, tooltip, match words, match groups]`.
Each language has its own names, tooltips and match words. The ids and groups are the same in every language.

For each block (`article.metric`, `article.trap`, `div.card`, and `section.block` with no blocks inside), `fill.py` joins the title, tags (`ul.tags`) and id, and looks for the "match words" (case-insensitive).
Besides words, it also assigns the role if the group the block sits in (`view:<data-view>`) or its section (`sec:<section id>`) is in "match groups".
Writing `data-roles="finance,cs"` directly on a block in the body file overrides the rules. `data-roles="all"` is always shown.
`scripts/check` warns about blocks that match no role. Add words to the table in the locale file, or write `data-roles` in the body.

The English table (`locales/en/strings.json`), shown here as documentation:

| id | Role | Chip tooltip | Match words | Match groups |
|---|---|---|---|---|
| exec | Leadership | Go or not, and what is traded for what | North Star, verdict, trade-off, revenue, growth, goal, key | view:business, sec:periods |
| marketing | Marketing | Which channel gets more money and which gets less | CAC, ROAS, LTV, ad, channel, social, traffic, acquisition, campaign, holdout, attribution, new, repeat, CRM, sign-up | view:acquisition, view:segment |
| pm | Product (PM) | Where users get stuck and what fix would move the metric | funnel, conversion, CVR, activation, feature, retention, reuse, return, experiment, MDE, segment, device, WAU | view:experience, view:segment, sec:funnel, sec:usage, sec:breakdown |
| strategy | Strategy | Business strategy, planning, BizOps: does each unit earn, and where to invest first | metric tree, unit economics, contribution margin, market, competition, stage, priority, investment, trade-off, growth | view:business |
| finance | Finance | When and how much of this revenue stays as profit and cash | contribution margin, profit, margin, refund, revenue, budget, cost, cash, payback, sensitivity, assumption, CAC | view:business |
| data | Data analysis | Can these numbers be trusted, and is the comparison fair | SRM, sample, power, confidence interval, tracking, definition, missing, back-calculated, Simpson, mix, decomposition, illusion, season, attribution | view:segment, sec:traps, sec:breakdown |
| ux | UX design | Where on screen people stop, and why | screen, drop-off, error, usability, checkout completion, step, funnel, interview | view:experience, sec:funnel, sec:usage |
| dev | Engineering | Did tracking or systems break the numbers, and what shipped when | tracking, event, error, latency, performance, deploy, release, log, payment error | |
| cs | CS and operations | What customers contact support about, and how fast it is solved | inquiry, ticket, support, CS, refund, handling time, complaint, customer support | |

## 2. Analysis by role

| Role | Question asked | Metrics and analyses to see | Cuts | Form of next action | Principles |
|---|---|---|---|---|---|
| Leadership | So what do we decide | Verdict, North Star, the three key numbers, the cost of the trade-off (what is gained and what is given up, in the same unit) | Business stage, period (MoM, YoY) | One of go, conditional go, stop, with a review date | T06, S42, D17, S40, S20 |
| Marketing | Which channel gets more money | CAC, CAC payback period, incrementality by channel (holdout), LTV:CAC, attributed ROAS and incremental ROAS, new and existing, CRM retention | Channel, campaign, new and existing, first-purchase cohort | Shift channel budget and run a holdout test | M14, M20, M34, M40, D28, V47, V48, V49, V24 |
| Product (PM) | What fix would move the metric | Funnel stage drop-off, activation, feature usage, segment behavior, experiment design and MDE | Device, new and existing, entry path, step | One experiment with its MDE, sample and duration | M05, U41, X40, D25, V07, D10, X23, T05 |
| Strategy | Does the business earn per unit, and where to invest first | Unit economics, metric tree, market and competitor benchmarks, business stage, investment priority | Business unit, branch of the metric tree, market | Investment order and a way to test its assumptions | S47, T08, P08, S12, S14, S20, S24, P26 |
| Finance | When does revenue stay as profit and cash | Contribution margin, revenue recognition and refunds, budget vs. actual, cash payback period, assumption sensitivity | Channel, product, payment date and refund settlement date | Budget adjustment and break-even values per assumption | S47, S50, S49, S48, V48, M20 |
| Data analysis | Can these numbers be trusted | Metric definitions and tracking, SRM, sample and power, missing and back-calculated values, Simpson's paradox and mix shift | Group, device, period, tracking version | Fix definitions, check tracking, conditions for remeasuring | D43, X03, X04, X06, X17, X43, X44, M08 |
| UX design | Where on screen do people stop, and why | Where drop-off happens by step, error rate, usability evidence (time, errors, learning), linking qualitative and quantitative | Device, screen version, step | A screen change with a usability test or interviews | U38, U41, U45, P15, P41, X40 |
| Engineering | Did tracking or system issues skew the numbers | Missing event tracking, payment error rate, performance (tail latency), deploy times against metric changes | App version, device, payment method, before and after deploy | Add tracking, fix errors, staged rollout | X06, X03, V37, P36 |
| CS and operations | What do customers contact support about | Inquiry types and trend (orders as denominator), refunds, payment error inquiries, handling time (median and 90th percentile) | Inquiry type, device, payment method | Pass the top inquiry types to the team that owns the cause, and set response standards | V16, S50 |

## 3. When there is no data

Do not invent a role's analysis the data cannot support. Put it as a row in the "Data gaps and follow-up tests" section.
In the row, write the role, the analysis wanted, the data needed (table name or column), and the judgment that data could change.
Tag the row `<tr data-roles="<id>">` so it shows when that role is chosen.

## 4. Chip behavior

- The first four in the table (leadership, marketing, product, strategy) show first, and the rest expand under "Other roles N". Changing the order changes which chips show first.
- Several roles combine as a union and never stay on together with "All". The choice stays in the URL as `#roles=marketing,pm`.
- The number on a chip is the count of blocks tagged with that role. Gap rows (`tr`) are not counted.
- Screen rules (bar, status line, expanding, accessibility) are in section 13 of `references/visual.md`.
