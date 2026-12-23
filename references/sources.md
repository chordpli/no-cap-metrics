# Gathering the data

Read in step 2, before writing the data table.
The goal is to know what the service or attempt is for, find every place that holds the numbers for this decision, ask the user once which to use, and pull them read-only.

## 1. Find what is connected

Look before asking. Each check takes seconds and asks nothing.

| Where | How to look | What it usually gives |
|---|---|---|
| The request | Attached screenshots, files and pasted tables | The numbers the user already has in mind |
| Intent sources | Attached PRDs, strategy reports, service decks and briefs; the repo (README, pricing or plan config, tracking event names); links the user gave (product detail page, landing page) | What the service or attempt is for, and the goal set before the data (section 2) |
| The working folder | List data files (`*.csv`, `*.xlsx`, `*.parquet`, `*.json`, `*.sql`), skipping `node_modules` and `.git` | Exports and saved queries |
| Connectors (MCP servers) | Tool names in this session, and deferred tools found by searching for words such as analytics, events, funnel, query, sql, warehouse, sheet, dashboard, ads, campaign, payment, subscription, crash, release | Product analytics, warehouses, spreadsheets, ad and payment platforms |
| Command-line tools | `command -v` for `bq`, `psql`, `mysql`, `sqlite3`, `duckdb`, `snowsql`, `gcloud` | Warehouse and database queries, if already signed in |
| Context sources | Issue trackers, chat, docs, release notes among the connectors | Events in the same period: launches, deploys, price changes, incidents |
| The decision ledger | `ledger.py ls --from <output folder>` | Which sources and definitions past reports on this project used |

Group what you found by kind. A connector that fails to connect still counts: list it, marked "not connected".

| Kind | Examples |
|---|---|
| Product analytics | GA4, Amplitude, Mixpanel, PostHog, Heap |
| Warehouse or database | BigQuery, Snowflake, Redshift, Postgres, MySQL, DuckDB |
| Spreadsheets and files | Google Sheets, Excel, CSV exports |
| Revenue | Stripe, App Store Connect, Google Play Console |
| Ad spend | Meta Ads Manager and Google Ads: a connector, or an export by campaign and day |
| Sign-ups by source, per user | The GA4 export in BigQuery, or a warehouse or lake table that keeps each user's first source |
| Screen behavior | Session replay and heatmap tools such as Microsoft Clarity |
| Context | Linear, Jira, GitHub releases, Slack, Notion |

Three kinds decide whether a spend question can be answered at all. Look for them by name, and if one is missing, say so in the question round and under "Missing data" (section 7).

| Kind | What to pull | What it unlocks | Its limits |
|---|---|---|---|
| Ad spend | Spend, impressions and clicks per campaign per day, in the account's currency and time zone | Cost per sign-up, cost per retained user, and any scale-up or cut call | The platform's own conversions follow its attribution setting and are partly modeled, so they do not match product sign-ups: take spend from the ad platform and results from the product. Campaign names must map to the source the product records (UTM campaign); write the mapping down. Time zones differ between the platform and the product |
| Sign-ups by source, per user | For each user who signed up: the sign-up date and the campaign or source of the first visit; then the same users' later activity, counted per campaign and sign-up week | Reuse and retention per campaign (the campaign's own cohort) | An analytics identifier is per browser or device, not per person, until it is joined to the product's user id. First-touch and session source are different fields: say which one was used. Visitors who declined consent are missing. Pull counts per campaign and week, never the user rows |
| Screen behavior | Where users stall on the step the funnel names: rage clicks, dead clicks, scroll depth, a few recordings | The likely reason for a drop-off, as a guess to test | It is a sample of sessions kept for a limited time, with no denominator for the whole audience: it explains, it does not measure. Recordings can show personal data; describe them, do not copy them |

- A longer history is a source too. A signal needs 7 points and a trend or a target-reach call needs 8, so pull weeks back to the start of the quarter (or 8 full periods, whichever is longer) when the source has them.

## 2. Understand the subject

Before any number, write what is being judged. Metrics only read as good or bad against what the thing is for.

1. Scope: the whole service, a period, one campaign, one feature or experiment, or a strategy. The scope picks the frame (`references/frameworks.md` section 1 and section 8, SKILL.md "When the data looks like this").
2. The service in four lines: who it is for, the moment users get value, how it makes money, and what the team is trying now. These become the "Background" section of the report, with "where to look" drawn from the objective below. Stage itself is judged in step 3.
3. The objective of the attempt and its key metric, from the table in `references/frameworks.md` section 1. Write it in the goal row of the metric definitions with its basis:

| `data-basis` | When | Verdict cap |
|---|---|---|
| `stated` | A document dated before the data gives a number (target or floor). Add `data-doc` with the file or link and its date (`git log -1 --format=%cs -- <file>`, or the date in the document) | none |
| `direction` | A document gives only the direction ("grow activation") | `warn` |
| `assumed` | Inferred from the signals below, or the document date is unknown | `warn` |

Inferring a campaign objective, strongest signal first:

1. The ad platform's campaign objective, optimization event and bid strategy.
2. A dated brief, ticket or decision record.
3. The landing page's main call to action.
4. UTM medium, campaign name and audience (new, retargeting, existing customers).
5. The creative's copy.

Two matching signals: proceed with it as assumed. One signal: put it in the question round. Signals that disagree (the brief wants purchases, the campaign optimizes clicks) are a finding, not noise.

- With no intent source at all, infer from metric and event names, mark it assumed, and continue. Do not stop.
- Read the repo only as far as README, pricing config and a grep for tracking event names. The valuable finding is "the core action is not tracked".
- Documents are intent and the data is the test. A gap between what a page promises and what users do is a caveat card.
- Write the subject and goal at the top of `<report name>.data.md` before recomputing, so the goal is fixed before the numbers are seen and the reviewer sees its basis.
- The service summary changes slowly: keep it in `<output folder>/context.md` and on the next report reread only documents changed since its date.

## 3. Ask once

Ask one round of questions, with the question tool of the harness if there is one (Claude Code: `AskUserQuestion`).
Skip a question the request already answers. Skip the whole round when no one can answer (a scheduled or headless run): use every connected source of the kinds the decision needs, and say so in the metric definitions.

| Question | Options |
|---|---|
| Which decision does this report serve, and is the goal right? | Two or three decisions the request and data suggest, recommended one first, each naming the assumed objective and key metric. Ask only when the goal rests on one signal or none |
| Which period, compared with what? | Last week vs the week before, last 4 weeks vs the 4 before, this month vs the same month last year; the user can type another |
| Which sources should I pull? (multi-select) | One option per kind found in section 1, naming the tools and what each gives. Recommend every connected kind that holds a metric for the decision, plus context |

The question tool allows at most four options per question. Group sources by kind to stay under that, and name the tools in the option text.

## 4. Pull read-only

- Read only. Run `SELECT` and read tools; never insert, update, delete, create a dashboard, schedule an export, or make a share link.
- Aggregate at the source. Pull counts per period and segment (numerator and denominator), not rates and not raw rows. Never pull rows that identify a person.
- Pull the comparison period and one period before it, so step 3 can see whether the change is new.
- Pull the same day of week span when comparing weeks, and full periods only (a half-finished week is flagged, not compared).
- When a source needs sign-in or permission, stop for that source and tell the user what to do (for example "run `gcloud auth login`"). Never enter credentials. Continue with the other sources and list the missing one under "Missing data".
- When two sources report the same metric, keep both values. A gap above 5% is a definition mismatch: write it down for step 3 instead of picking one.
- Data pulled from connectors is still company data. The rule against putting it in a web search applies.

## 5. Record the pull

In `<report name>.data.md`, add a "Sources" section before the values table, one row per pull:

| Column | What to write |
|---|---|
| Source | Tool or connector name, and the project, property or table |
| Query | The query text, or the tool call and its filters |
| Period and time zone | Start and end as used in the query |
| Pulled at | Date and time of the pull |
| Rows | Row count returned, and "aggregated" or "raw" |
| Limits | Identifiers that differ between numerator and denominator, the source priority used when a visitor has several, exclusions, and what is not connected (for example ad spend, so no CAC). They become the "Definitions and limits" row of the metric definitions |

These rows become the source line of each metric in the metric definitions. A value with no row here came from the user and is labeled as such.

## 6. Record the changes

Releases, merged pull requests, closed tickets, campaign starts and price changes found in the context sources go into the project's event log, so the next report sees them without asking:

```bash
python3 -I scripts/ledger.py event --from <output folder> --date 2026-11-24 --kind campaign --title "Instagram ads start" \
  --metrics "Sign-up CVR,D7 retention" --expect "Sign-up CVR up, D7 flat" --ref <link>
```

- Use the date users first saw the change. A merge date is earlier than a release date; if only the merge date is known, say so in the title.
- Give `--metrics` and `--expect` for changes meant to move a metric. Their effect check comes due 14 days later (`--review` to change it), and `due` lists it. `events --json` carries the goal metrics, the expectation and the checked result, and the event log section shows them as columns: this is where a report judges each attempt.
- Skip routine changes no metric should notice. The log is for reading charts, not a copy of the commit history.

## 7. When a source is missing

Missing data changes what the report may conclude, not only what it shows. The charts apply these holds and `scripts/check` keeps the text from undoing them.

| Missing | The report still shows | The report does not conclude | First next action |
|---|---|---|---|
| Ad spend | Sign-ups and conversion per campaign, each against the rest | Scaling ad spend up or down. The `campaigns` chart calls every campaign without spend "no call yet", and a verdict marked `data-call="scale"` or `"cut"` fails the check | Get spend per campaign and day from the ad platform |
| Sign-ups by source per user | Reuse of the whole sign-up cohort | Reuse per campaign. The reuse cell of a campaign without its own cohort stays empty and says why | Get sign-up date and first source per user, aggregated per campaign and week |
| Fewer than 8 periods | The values, the pace needed to reach the target, and the range of moves seen | A trend, or whether the target will be reached. The `pace` chart holds its call | Pull earlier periods, or name the date the eighth point arrives |
| Fewer than 30 in a rate's denominator | The counts and the interval | A state for that value: it is drawn hollow and left out of lines, scales and limits | Wait for the sample, or pool periods |

- Write each missing source under "Missing data" in the metric definitions with the conclusion it blocks: "Ad spend: no scale-up or cut call".
- To show what a table will look like once the data arrives, an example may fill it with made-up values in a separate chart marked `"synthetic": true`. A real report does this only when the user asks for a mock-up, and never uses those values in the verdict.
