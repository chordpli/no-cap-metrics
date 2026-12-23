# How to write report sentences

Read sections 1 to 6 in step 5, before writing the body. The rest is for looking up.
Most readers scan the first screen and close the report (W22, U02), so write the conclusion first, give numbers their denominators, and say what you do not know.
IDs in parentheses are entries in `references/knowledge/`. Rules of one language are in `locales/<code>/style.md`.

## Contents

| Section | When |
|---|---|
| 1. Order | Before filling the body skeleton |
| 2. What goes in each field | When writing the first screen |
| 3. Sentences | Every sentence |
| 3-1. Separating the body from supporting explanation | When a body sentence or field runs long |
| 3-2. Five views and time grains | Full report only: laying out the metrics and data gaps sections |
| 3-3. Four groups and the reading strip | When ordering the evidence sections and writing what each one means |
| 3-4. The diagnosis ladder | When a metric card, funnel or segment is not good: what healthy looks like, why it looks like this, what tests it |
| 4. Numbers | Sentences with numbers |
| 5. Certainty | When writing interpretations and causes |
| 6. Recommendations | When writing the decision box |
| 7. What not to write | When the checker flags something |
| 8. Rewritten examples | To get a feel for it |
| 9. Removing adverbs and modifiers | When polishing after writing |
| 10. Habitual phrasing | When the checker counted habitual phrasing |
| 11. Writing the verdict line and titles | When writing the verdict, titles and the sentence above a chart |
| 12. Where the word lists live | When changing the check lists |
| 13. Terms | During the terminology pass, before building |

## 1. Order

Write conclusion, reasons, conditions, in that order (W01, W02, W03).

- The three blocks on the first screen summarize the whole document. A reader who closes it after the verdict must still know what to do (W09).
- The first line of each section (`.takeaway`) is that section's conclusion. Not "Metric status" but "The two that missed the floor are both retention metrics" (W24, W26, D30).
- Do not stop at findings. After the fact the calculation showed, write what to do about it (W06).
- Every evidence section repeats that order on a small scale: its claim, then what we see, so what and now what, then its charts (section 3-3). A chart is never the first thing in a section.
- Group reasons in threes at most (W14). Move the fourth and beyond to later sections.
- Answer the question a sentence raises right below it (W11). If the verdict is "stop", the next sentence is "why".

## 2. What goes in each field

`scripts/check` warns when a field exceeds its length limit. If it does, do not squeeze the sentence; move content down to later sections.
The three lines of a key-number card are measured by width, not character count. One line is 330px at 1440 wide. For Korean reports (lang=ko) that is about 42 characters of mixed text with numbers and spaces, about 35 for mostly Hangul, and about 32 for the confidence line.

| Field | What to write | Length (ko, en) |
|---|---|---|
| Verdict line `.verdict-line` | The conclusion telling what to do. At most one number | 60, 110 characters |
| Verdict reason `.verdict-why` | One or two sentences with the strongest reason. Numbers with their denominators | 170, 300 characters |
| Key-number name `.kpi-label` | The metric name exactly as in the data | 22, 40 characters |
| Change `.kpi-delta` | What it was compared with, and the before and after values | One line |
| n `.kpi-n` | Numerator and denominator, interval or upper bound | One line |
| Confidence `.kpi-conf` | Grade and a one-line reason | One line |
| Recommendation `.reco-line` | One firm sentence | 80, 150 characters |
| Threshold `.threshold` | When, at what value, do what | 210 characters |
| Next action `.what` | One action line: English starts with the verb, Korean ends with it | 60 characters |

The length column shows the Korean limit, then the English one where the checker has one. Other languages: `check.limits` of `locales/<code>/strings.json`.

Write an action in the verdict line rather than a metric name.
"7-day reuse rate 0%" is a finding; "Stop growing ads and first find out why reuse is 0" is a verdict.

## 3. Sentences

- Korean reports (lang=ko): write in 해요체 polite style. `scripts/check` fails the formal 합니다체 style (pattern `check.formal` in `locales/ko/strings.json`) unless `--allow-formal` is given. Other languages use the plain register of a work report.
- One idea per sentence (W30). For Korean, 30 to 50 characters is the norm (W31), and the checker warns above 110 characters. Each language sets this as `check.sentence` (English: 200 characters).
- Show who does what (W32). Not "checking is needed" but "the data owner checks it".
- Call the same thing by one name (W41). Do not mix reuse rate, retention and return visits; follow the name in the data. The same goes for groups of people. Do not rename "people who used it on sign-up day" as "new users" or "same-day users".
- Write terms in the form given in the glossary of the report language, `locales/<code>/glossary.md` (W40, W38). Do not add explanatory parentheses in the body. `fill.py` wraps the first occurrence in each section in a dotted-underline tooltip that shows the definition.
- If you use an industry term not in the table, first add a row to the glossary. Only then does it get the underline and enter the glossary at the end.

Use metric names from the data (WAU, Sign-up CVR) as is, since they are the reader's words, but write the numerator and denominator in words on the n line so the meaning is clear ("210 of 214 weekly active users", "318 sign-ups / 1,546 visiting devices").
Words this report brings in (cohort, tracking, UTM, statistical terms) are either replaced with plain words or added to the glossary and explained by tooltip. "a value whose records were checked" over "a value whose instrumentation was checked".
Explain a mark like ≈ once, on the first card where it appears on the first screen ("≈ means back-calculated"). The tooltip shows the meaning. If it does not fit on one line, make room by dropping words that repeat the big number (the before/after difference).
If it is unclear which group a count in the verdict line belongs to, drop the count and give the total and the group together in the reason sentence.
Put the plain words first for statistical values and the constant in parentheses. "at most 2.1% (95% upper bound)" rather than "95% upper bound 2.1%".
If you rename something from the data, give the original name at its first occurrence. Write it like "baseline (the dashboard's 'guardrail')".

Sentences to cut

- Cut preview sentences (W37). "We will look at this in detail below" carries no information.
- Cut sentences that repeat the previous one (W19, W44).
- Replace adjectives and adverbs with numbers (W42). Not "rose sharply" but "rose +10.1 pp".

## 3-1. Separating the body from supporting explanation

The body holds conclusions, numbers and judgments; supporting explanation goes one click away. The body is the first screen, the first line of each section (`.takeaway`) and the visible lines of cards. One idea per sentence, 70 characters at most in Korean (`check.body_sentence`; English 130).

| Supporting explanation | Where it goes | Mark left in the body |
|---|---|---|
| Calculation steps, test values, definitions | `<details>` inside the card | A one-line conclusion ("hard to call it chance") |
| Assumptions, back-calculation | `<details>`, the data field of the metric definitions | "(assumed)" after the value, ≈ before the number |
| Term explanations | Tooltip and the folded glossary (automatic) | The term only, no explanatory parentheses |
| Principles and sources | The folded references section | `{{src ID}}` |

Shorten sentences, not content. An analysis, a caveat, a definition or a source the reader might need is folded or moved to the appendix (`#appendix`), never dropped because the page looks long. When revising an earlier version, `scripts/check new.html --against=previous.html` warns about a unit that disappeared.
What each kind of report must contain at least is enforced by `scripts/check` ("makeup" warnings), so it is not listed here.

## 3-2. Five views and time grains

For a full report. A brief report skips the views table and needs only the "Time grain" field.

Put what marketers, product managers and strategy owners each look at into one report. Do not split it by team.
Do not delete views that have no data either. In the view table of the data gaps section, write what would be needed to see them.

| View | `data-view` | Question | Metrics to see | Sources |
|---|---|---|---|---|
| Acquisition and cost | `acquisition` | Did customers grow as much as the money spent | paid CAC, blended CAC, CAC payback period, performance by channel, incrementality (holdout, geo experiments, MMM calibration), LTV:CAC, attributed ROAS and incremental ROAS | M11, M14, M15, M20, M30, M34, M38–M41, V48 |
| Experience and behavior | `experience` | Where do users get stuck | Drop-off by step, feature usage, activation definition, behavior by segment, linking usability tests, interviews and support inquiries to numbers | D25, V07, U42, U45 |
| Business and strategy | `business` | Does selling more generate more profit, and what is traded for it | Contribution margin per customer or order, the place in the North Star and metric tree, the cost of the trade-off, business stage, competitor and industry benchmarks | S47, T06, T08, S20, S01 |
| Experiments and trust | `trust` | Can these numbers be trusted | SRM, interval of the difference, guardrail metrics, MDE | X04, X10, D07, T05 |
| Segment cuts | `segment` | What does the total hide | Channel, new and existing, device, region, cohort, plan. Whether splitting reverses the direction of the total (Simpson) | D20, X43, X44 |

- Wrap the metrics section in `<div class="group" data-view="..." id="...">` per view. If a group spans two views, put it in the closer one.
- Put a `<table class="views">` in the data gaps section with one `<tr data-view="...">` row per view. The columns are the view, where this report looked (a link to the metrics section), and what is needed to see it. If it was not looked at, write "none" and the data needed.
- Use segments in the verdict only when they are large enough to change it and respond differently (D20, X41). Keep segments you did not use in the table too, with the reason.
- Put a "Time grain" field in the metric definitions. Write the smallest grain in the data and the grains you regrouped into. Put how a period in progress was handled inside `<details>`.
- The rules for comparing periods are in section 13 of `references/stats-checklist.md`, and period charts under "periods" in `references/charts.md`.

## 3-3. Four groups and the reading strip

A dashboard leaves the analysis to the reader; a decision report does it. For every chart it says what the chart shows, how to judge it and what to do (W01, W06, W24, D48).

The four groups, their order and the markup are in `references/visual.md` section 15.

| Part | Write | Do not write |
|---|---|---|
| Claim (`.takeaway`, card `h3`) | A sentence a reader can repeat in a meeting: "The ad cohort sits entirely below the floor" | A topic or a question: "Cohorts", "Where do users drop?" |
| Observation | The fact, with its numbers and denominators: "0 of 40 ad sign-ups and 29 of 204 non-ad sign-ups came back on day 7" | A description of the chart ("the table shows cohorts by week") or an interpretation |
| Implication | The judgment for the decision, its state and its certainty: "Zero may be missing tracking. Until sessions are matched it is not blamed on the ads" | A restatement of the fact, or a cause the data cannot separate |
| Action | The next action this finding leads to, by number, and the date to look again | "Keep watching", or a second copy of an action already in the decision panel |

- One claim per section. Two claims are two sections or two cards.
- The state of a section answers "what does this mean for the decision", not the average of its metrics: a funnel whose biggest drop-off is known but unexplained is `warn`, a campaign table without spend is `hold`.
- A judgment that rests on a back-calculated number or on data not received is suspected at most (`references/stats-checklist.md` section 9).
- Write an action once, in the decision panel, and point at it with `data-next`. "Nothing to do until Dec 10" is a valid action and "monitor" is not.
- When the data cannot answer the section's question, say that and set `hold`. Do not fill the gap with the nearest number that exists, and do not write in the strip a call the chart refused to make.
- Read the first screen and the strips alone, in order. If they do not retell the report, a section is in the wrong place or a claim is a label.

## 3-4. The diagnosis ladder

A chart that only says "it went down" leaves the reader with the analyst's job. In a full report every metric card whose badge is `warn`, `bad` or `hold` carries a three-tier ladder (`div.diag`); a brief report carries one only when an open cause decides what to do next, on that card. The markup is in `references/visual.md` section 16.

| Tier | What it holds | Write | Do not write |
|---|---|---|---|
| 1. Reading (`dg-read`) | The healthy shape of this chart and why (`dg-norm`), where it is now and the call (`dg-now`, `data-call`) | "WAU and same-day users should drift apart, because the gap is returning users. The two lines overlap: nobody returns." | A restatement of the value, or a healthy shape without its reason |
| 2. Cause hypotheses (`dg-hyp`) | Two or three causes that cannot all be true (P08, P09), each with supporting evidence, contrary evidence, a confidence and the data that tells them apart | "H1 The device count changed its rule. For: devices fell 21% the week ads started. Against: none found." | Two names for one cause, or a cause with no evidence either way |
| 3. Test action (`dg-test`) | The cheapest action that tests the leading hypothesis, a prediction set now (X30), the result that rejects it (P17), and what we learn if it is rejected (P49, D45) | "Recount on the old rule by Dec 8: 3,000 devices or more. 2,520 or fewer rejects H1, and H2 becomes the lead." | "Monitor", a prediction without a number, or a rejection criterion no result could meet |

- The first hypothesis of a surprising number (doubled, exactly zero, against the expected direction) is a measurement or definition error (X03). It stays first even when it is not the lead.
- Evidence rests on numbers in the data table, written with macros. Confidence is about the hypothesis, not the number: `high` when the data points one way and nothing found points the other, `mid` when there are signs both ways or the evidence rests on back-calculation, `low` when only the logic supports it. A hypothesis with no support in the data is `low`, and its supporting line says what is missing ("Campaign data was not received").
- The prediction names the metric, the direction, the size and the date (P16), and aims at an input the team controls (T07). The date fits the report's next actions; link the test to the action with `data-next`, or add an action (five at most), or leave the link out.
- The rejection criterion is a result the test can produce. Either the prediction and the rejection meet at one value, so every result decides something, or the test states the zone between them in `p.dg-unclear`: the results that count as unclear and what is done then (a second week, a larger cohort, a different test). The checker fails a test whose prediction and rejection share no value and which has no unclear zone.
- The measured quantity belongs to one cohort. A test that counts "returning users this week" mixes several sign-up weeks; count the returns of the one cohort the hypothesis is about.
- "If rejected, we learn" names the next hypothesis or the decision that changes. A hypothesis can be wrong; the ladder must say what is learned either way.

The ledger keeps every test (`ledger.py add`). When its date passes, `ledger.py due` lists it, the next report compares the prediction with the data, `ledger.py hyp <id> --result supported|refuted|unclear` grades it, and the same card shows the grade in a `div.dg-prev` line above the new reading.

## 4. Numbers

Do not type numbers by hand. Put them in with the macros of `scripts/fill.py`. Macros add the denominator and the attributes the checker reads.

- Write rates with numerator and denominator (X16). `rn 210/1546 devices` produces "13.6% (210/1,546 devices)".
- Put a comparison point next to each number (W46, D23, D29): the previous period's value, the floor, or the target.
- Write changes in rates in percentage points and changes in counts in % (W49). "+10.1 pp, from 10.5% to 20.6%".
- Write rates of change together with the actual counts (D35). "+47.6%, from 145 to 214 users".
- Rates have one decimal, counts are whole numbers. The decimal mark and the thousands separator follow the number format of the report language in `locales/<code>/strings.json` (W47, W48).

Write zero events with the upper bound, like "0 of 141 users, at most 2.1% (95% upper bound)".
Put `~` before back-calculated numbers in macros. `rn ~16/~480 devices` produces "3.3% (≈16/≈480 devices)". Numerator only is `~5/57`.
Mark assumed values "assumed". Without it, readers take them as measured.
Do not use a back-calculated number as if it were received. Not "only 40 users" but "about 40 users by back-calculation".
After writing, match every number against the received data one by one. `scripts/check` recomputes rates from numerator and denominator.

## 5. Certainty

The tag of a caveat card is one of three (W51).

| Word | Meaning | Sentences you can write |
|---|---|---|
| Confirmed | Stands on the received counts and their calculation alone. Also includes checking against definitions or terms written in the data | "Hard to call it chance", "The counts did not go down" |
| Suspected | There are signs, but it rests only on back-calculation or assumptions, or the data to separate it was not received | "We suspect this first", "We could not separate them" |
| Possible | Only a possibility, with no supporting signs | "Hypothesis: it may be that X" |

The order for choosing is the table in section 9 of `references/stats-checklist.md`. Do not raise or lower it by feel.

- Do not hedge. Write how far it is certain (W52). Split it into two sentences, like "It is not chance. The cause is still unknown."
- Do not mix fact and guess in one sentence. Start guesses with "Hypothesis:".
- Do not put things that are not in the data into the conclusion. Write missing data under "Missing data" in the metric definitions.
- Write cause phrases such as "thanks to", "rose because of", "is the result of" only when there is a randomized experiment (D32). Without one, write "in the same period there was X". Causes that need data you did not receive (ad spend, impressions) to separate are "suspected" at most.
- "Main driver", "mostly", "most of the rise" need the decomposition number and its base in the same sentence or card: "against the last normal week, 3.1 pp of the 5.2 pp came from the rate within the other campaigns" (`references/stats-checklist.md` sections 7 and 15).
- An absence claim ("no bottleneck at first use", "no impact") needs the number that shows it in the same sentence, from the data table. Without one, cut the claim. The checker warns on absence words without a number.
- When the same metric is defined in more than one place (the metric card, the metric dictionary, a caveat), every place uses the same numerator and denominator. After a definition is corrected, search the report for the old wording.
- The same number reads differently depending on its frame (U49). Write key numbers with both frames, like "210 people used it on sign-up day (98.1%), 4 others".

Add a premise to sentences built on unchecked values.
A value that is exactly 0 or doubled in a week should make you suspect tracking first (X03), so qualify it with "according to the dashboard" or "if this value is right".
Check whether the recommendation holds whether the value is right or wrong. If it does, write it in the reasons line like "if right, A; if wrong, B; either way, C".
If a group's size differs from the total for the period, write both. Write it like "141 of 248 sign-ups were caught in the 7-day cohort".

## 6. Recommendations

- One recommendation, stated firmly (W02). "We could consider X" is not a recommendation.
- Up to three reasons for the recommendation. Each gets one number, and in a full report one principle ID.
- Write next actions as who does what by when (W53, P45). If the owner is unknown, write the role and "to be assigned".
- A done-when criterion is a result you can see. Not "review" but "a one-line result from opening the usage records of 20 people drawn from the cohort" (P46).
- Do not end with "keep watching". Write the threshold: when, at what value, do what (D16).
- The recommendation changes what the team does, in numbers: budget, the campaigns kept, stopped and started, from which date. "Hold expansion" says what expansion is and what stops now (`references/frameworks.md` section 12).
- The threshold names who decides on its date (`data-owner`, a role is fine), and the sample on that date can decide (`stats.py threshold --expected`, `references/stats-checklist.md` section 16).
- Not every action is "to be assigned". Data only the user can give (a spend export, owner names) is the first action, with a date.

Write the denominator with the count in a threshold. "30 or more" alone gets confused with a 30% target. Write it like "30 or more of 210 users".
If the denominator is not set yet, say it is assumed, and add a rate threshold so it still works if the denominator changes.
If a due date uses a word without a date, such as "next meeting", add "date to be set".

## 7. What not to write

`scripts/check` catches these as failures or warnings.

| Pattern | Instead |
|---|---|
| Em dash, ellipsis | Break the sentence with a comma or period |
| Arrows | Write "from A to B" |
| Three items joined by middle dots | Join them with commas |
| Banned words: emphasis adverbs and empty praise | Replace with a number or delete |
| Lists of six or more | Group into five or fewer, or turn into a table |
| Exclamation marks, emoji | Delete |

Banned words come from `check.banned` of the report language. English (en): "very", "really", "truly", "basically", "game-changer".
Korean reports (lang=ko): the banned words are `매우`, `정말`, `결국`, `사실상`, `단순히`, `진정한`, `뛰어난`, `훌륭한` (`check.banned` in `locales/ko/strings.json`).

Fix translationese too (W45). In English, prefer the verb to a noun phrase: "check the data" rather than "verification of the data is required". Korean reports (lang=ko): "~를 확인해요" rather than "~에 대한 확인이 요구돼요".

## 8. Rewritten examples

| First draft | Rewritten | What changed |
|---|---|---|
| "WAU has risen for three consecutive weeks, showing a positive trend." | "290 of 520 WAU were new that week. A rise in WAU does not tell us whether more people stayed." | A finding turned into a conclusion, with the denominator |
| "The reuse rate is critically low at 0%." | "0 of 40 users in the ad cohort reached D7 retention. That is at most 7.5% (95% upper bound)." | Adverb replaced with a number, upper bound for zero events |
| "CVR improved twofold." | "Sign-up CVR rose from 8.0% to 17.0%. The cause is still unknown." | Before and after values, what is certain separated from what is unknown |
| "Continuous monitoring is required." | "On 12/10 we judge again with an ad cohort of 330 users. If 44 or more, we grow ads." | Date, threshold and denominator |
| "WAU rose because we increased ads." | "Most of the WAU increase is new users. Without ad spend data, we could not check the link to ad volume." | Only as far as the data shows, with the missing data named |
| "Direct traffic appears to be missing ad tags." | "Hypothesis: visits from ad links without UTM tags may have been counted as direct." | Guess marked |

## 9. Removing adverbs and modifiers

- If the meaning stays the same without it, cut it (W36, W54). After writing, read each sentence with its adverbs and modifiers covered, one at a time.
- Use numbers instead of degree adverbs (W42, W54). Not "conversion rose sharply" but "conversion rose +10.1 pp".
- Use "most" only when you showed the ranking with numbers. If you did not compare, write "one large cause".
- Add a hedge only to uncertainty with a reason (W52). Write "still unknown" where the interval contains 0 or data is missing, and do not add "seems to" to confirmed facts.
- Taste is not evidence (W64). "Looks clean" is not a reason for a verdict.

The degree adverbs the checker counts are the `check.adverbs` list of the report language (section 12). Quotes and the glossary section are not counted.

## 10. Habitual phrasing

`scripts/check` counts the patterns of the report language (`check.patterns` in `locales/<code>/strings.json`) and prints the fix. In English, "in order to" becomes "to" and "it is important to note that" is cut. The Korean table is in `locales/ko/style.md`.
Use the passive only when the actor does not matter to the verdict (W63). Sentences with an owner and a due date are active.

## 11. Writing the verdict line and titles

| Technique | Like this | Source |
|---|---|---|
| Put in the conclusion and a number | Instead of "Weekly metrics", "Sign-ups rose 12% and 7-day return visits fell 3 pp" | E01 |
| Make the action visible | Instead of "Improvement is needed", "Stop new ads and first find out why return visits are low" | W53 |
| Do not hide the answer | Do not write teaser titles like "Conversion rate: what happened?" | E03 |
| Keep it short | Verdict within its length limit, the sentence above a chart in one line. Period and unit go in the caption | E05 |
| A common frame with words only this report has | Put the metric name and numbers into the frame "Stop X and do Y first" | E06 |

The sentence above a chart is what the chart shows, not a label (E07, U36, U56).
If the verdict will not fit in one sentence, the judgment is not formed yet, so go back to step 4 (E04).

## 12. Where the word lists live

`locales/<code>/strings.json`, key `check`: `banned` (failures), `adverbs` and `patterns` (warnings), `formal`, and the length limits. Only the lists of the report language apply. Edit them there.

## 13. Terms

Read `locales/<code>/style.md` for the report language. The glossary beside it is the source of terms: the first column is the preferred term, "Avoid" lists competing names, and `scripts/check` warns on an avoid word.

- One concept keeps one name in the whole report, the glossary and the chart labels. Spell an abbreviation out once, at first use.
- Headings, objective titles, badges, tags and labels are noun phrases made of the terms an analyst or growth PM of that language writes in a company report. No everyday verbs, invented compounds, metaphors or questions: "급등은 먼저 의심" becomes "급등 지표 검증 필요", "What we see" becomes "Observation".

## Things with no original source found

No public source was found for So What and Why So, a word-count standard for English sentences, a general rule for rounding decimals, or a one-page report template. The IPCC-style certainty scale is T17.
The three certainty words (confirmed, suspected, possible) are this skill's own, following W51 and W52.
