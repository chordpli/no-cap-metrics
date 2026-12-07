# Gathering the data

Read in step 0, before step 1.
The goal is to know every place that holds the numbers for this decision, ask the user once which to use, and pull them read-only.

## 1. Find what is connected

Look before asking. Each check takes seconds and asks nothing.

| Where | How to look | What it usually gives |
|---|---|---|
| The request | Attached screenshots, files and pasted tables | The numbers the user already has in mind |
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
| Revenue and marketing | Stripe, App Store Connect, Google Play Console, Google Ads, Meta Ads |
| Context | Linear, Jira, GitHub releases, Slack, Notion |

## 2. Ask once

Ask one round of questions, with the question tool of the harness if there is one (Claude Code: `AskUserQuestion`).
Skip a question the request already answers. Skip the whole round when no one can answer (a scheduled or headless run): use every connected source of the kinds the decision needs, and say so in the measurement conditions.

| Question | Options |
|---|---|
| Which decision does this report serve? | Two or three decisions the request and data suggest, recommended one first |
| Which period, compared with what? | Last week vs the week before, last 4 weeks vs the 4 before, this month vs the same month last year; the user can type another |
| Which sources should I pull? (multi-select) | One option per kind found in section 1, naming the tools and what each gives. Recommend every connected kind that holds a metric for the decision, plus context |

The question tool allows at most four options per question. Group sources by kind to stay under that, and name the tools in the option text.

## 3. Pull read-only

- Read only. Run `SELECT` and read tools; never insert, update, delete, create a dashboard, schedule an export, or make a share link.
- Aggregate at the source. Pull counts per period and segment (numerator and denominator), not rates and not raw rows. Never pull rows that identify a person.
- Pull the comparison period and one period before it, so step 2 can see whether the change is new.
- Pull the same day of week span when comparing weeks, and full periods only (a half-finished week is flagged, not compared).
- When a source needs sign-in or permission, stop for that source and tell the user what to do (for example "run `gcloud auth login`"). Never enter credentials. Continue with the other sources and list the missing one under "Missing".
- When two sources report the same metric, keep both values. A gap above 5% is a definition mismatch: write it down for step 4 instead of picking one.
- Data pulled from connectors is still company data. The rule against putting it in a web search applies.

## 4. Record the pull

In `<report name>.data.md`, add a "Sources" section before the values table, one row per pull:

| Column | What to write |
|---|---|
| Source | Tool or connector name, and the project, property or table |
| Query | The query text, or the tool call and its filters |
| Period and time zone | Start and end as used in the query |
| Pulled at | Date and time of the pull |
| Rows | Row count returned, and "aggregated" or "raw" |

These rows become the source line of each metric in the measurement conditions. A value with no row here came from the user and is labeled as such.
