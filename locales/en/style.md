# Style of English reports

Read before writing a report in this language. The word lists the checker applies are in `strings.json` beside this file (`check`), the preferred terms in `glossary.md`.

- Experiment vocabulary follows Kohavi, Tang and Xu (2020): variant (not arm or group), goal metric (not primary metric), driver metric, guardrail metric, sample ratio mismatch (SRM), minimum detectable effect (MDE), practical significance boundary.
- "Threshold" means only the decision threshold set in advance. The experiment's minimum worthwhile difference is the "practical significance boundary".
- Spell out an abbreviation once at its first use in running text or a KPI label, then use the short form: sample ratio mismatch (SRM), minimum detectable effect (MDE), customer acquisition cost (CAC), customer lifetime value (LTV), marketing mix modeling (MMM), weekly active users (WAU). Fixed labels that readers take as words stay short: 95% CI, D7, A/B, p-value, WoW, MoM, QoQ, YoY.
- Marketing terms follow Google Ads and GA4 help: return on ad spend (ROAS), incremental ROAS, attribution, conversion rate, holdout group. Write "conversion rate" in prose; CVR stays only in the glossary's Find column.
- Name the full metric once and keep it: "sign-up conversion rate", "purchase conversion rate", "North Star Metric". Do not switch to "sign-up rate" or "North Star".
- Percentage-point differences use "pp"; intervals are "95% confidence interval" or "difference interval". Plain short sentences, no em dashes, no hype words.
- The report's judgment words are "verdict" and "decision". Do not use "call" as a second name.
