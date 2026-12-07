# How to write report sentences

Read in step 6 (writing the body).
The readers of this report are engineers, product managers, marketers and executives. Most of them scan only the first screen and close it (W22, U02).
So write the conclusion first, give numbers their denominators, and say what you do not know.
IDs in parentheses are entries in `references/knowledge/`. The 64 principles are in `references/knowledge/writing.md`, and the 7 techniques for building one line are in `references/knowledge/expression.md`.
The checker applies the rules of the report language. Rules marked "Korean reports (lang=ko)" apply only to Korean reports, and their data lives in `locales/ko/strings.json` (the `"check"` key).

## Contents

| Section | When |
|---|---|
| 1. Order | Before filling the body skeleton |
| 2. What goes in each field | When writing the first screen |
| 3. Sentences | Every sentence |
| 3-1. Separating the body from supporting explanation | When a body sentence or field runs long |
| 3-2. Five views and time grains | When laying out the metrics section and the gaps section |
| 4. Numbers | Sentences with numbers |
| 5. Certainty | When writing interpretations and causes |
| 6. Recommendations | When writing the decision box |
| 7. What not to write | When the checker flags something |
| 8. Rewritten examples | To get a feel for it |
| 9. Removing adverbs and modifiers | When polishing after writing |
| 10. Fixing habitual phrasing | When the checker counted habitual phrasing |
| 11. Writing the verdict line and titles | When writing the verdict, titles and the sentence above a chart |
| 12. Check lists | When changing the check lists |
| 13. Terms per language | During the terminology pass, before building |

## 1. Order

Write conclusion, reasons, conditions, in that order (W01, W02, W03).

- The three blocks on the first screen summarize the whole document. A reader who closes it after the verdict must still know what to do (W09).
- The first line of each section (`.takeaway`) is that section's conclusion. Not "Metric status" but "The two that missed the floor are both retention metrics" (W24, W26, D30).
- Do not stop at findings. After the fact the calculation showed, write what to do about it (W06).
- Group reasons in threes at most (W14). Move the fourth and beyond to later sections.
- Answer the question a sentence raises right below it (W11). If the verdict is "stop", the next sentence is "why".

## 2. What goes in each field

`scripts/check` warns when a field exceeds its length limit. If it does, do not squeeze the sentence; move content down to later sections.
The three lines of a key-number card are measured by width, not character count. One line is 311px at 1440 wide. For Korean reports (lang=ko) that is about 40 characters of mixed text with numbers and spaces, about 33 for mostly Hangul, and about 30 for the confidence line.

| Field | What to write | Length (ko) |
|---|---|---|
| Verdict line `.verdict-line` | The conclusion telling what to do. At most one number | 60 characters |
| Verdict reason `.verdict-why` | One or two sentences with the strongest reason. Numbers with their denominators | 170 characters |
| Key-number name `.kpi-label` | The metric name exactly as in the data | 22 characters |
| Change `.kpi-delta` | What it was compared with, and the before and after values | One line |
| n `.kpi-n` | Numerator and denominator, interval or upper bound | One line |
| Confidence `.kpi-conf` | Grade and a one-line reason | One line |
| Recommendation `.reco-line` | One firm sentence | 80 characters |
| Threshold `.threshold` | When, at what value, do what | 210 characters |
| Next action `.what` | One action line: English starts with the verb, Korean ends with it | 60 characters |

The length column shows the Korean limits. Each language sets its own in `check.limits` of `locales/<code>/strings.json`. English (en) uses 110 characters for the verdict line, 300 for the verdict reason, 40 for the key-number name and 150 for the recommendation.

Write an action in the verdict line rather than a metric name.
"7-day reuse rate 0%" is a finding; "Stop growing ads and first find out why reuse is 0" is a verdict.

## 3. Sentences

- Korean reports (lang=ko): write in 해요체 polite style. `scripts/check` fails the formal 합니다체 style (pattern `check.formal` in `locales/ko/strings.json`) unless `--allow-formal` is given. Other languages use the plain register of a work report.
- One idea per sentence (W30). For Korean, 30 to 50 characters is the norm (W31), and the checker warns above 110 characters. Each language sets this as `check.sentence` (English: 200 characters).
- Show who does what (W32). Not "checking is needed" but "the data owner checks it".
- Call the same thing by one name (W41). Do not mix reuse rate, retention and return visits; follow the name in the data. The same goes for groups of people. Do not rename "people who used it on sign-up day" as "new users" or "same-day users".
- Write terms in the form given in the glossary of the report language, `locales/<code>/glossary.md` (W40, W38). Do not add explanatory parentheses in the body. `fill.py` wraps the first occurrence in each section in a dotted-underline tooltip that shows the definition (`references/visual.md` section 11).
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

This principle comes first. Keep it simple with only the core, and put supporting explanation elsewhere.
The body holds only conclusions, numbers and judgments. One idea per sentence, and no longer than 70 characters for Korean reports (`check.body_sentence`; English 130).
The body is the three first-screen sections, the first line of each section (`.takeaway`), and the visible lines of cards (`.metric-read`, trap card titles).

| Supporting explanation | Where it goes | Mark left in the body |
|---|---|---|
| Calculation steps, interval of the difference, test values | `<details><summary>Calculation and definition</summary>` inside the card | A one-line conclusion ("hard to call it chance") |
| Assumptions and their reasons | `<details><summary>Assumptions</summary>`, the data field of the measurement conditions | "(assumed)" after the value |
| Back-calculation method | The data field of the measurement conditions | ≈ before the number |
| Definitions (numerator, denominator, period) | The card's details | None |
| Term explanations | Dotted-underline tooltip and the collapsible glossary at the end (`{{glossary}}`) | The term only, no explanatory parentheses |
| Explanation of principles and sources | The sources section | `{{src ID}}` |

`scripts/check` warns on body sentences longer than the limit and on lines with two or more explanatory parentheses (parentheses longer than six characters).
Keep the structure of the decision box (one recommendation sentence, three reasons, threshold, next actions). Do not add new fields to the decision box.

Shorten sentences, not content units. The character count may go down.

| Content unit | Examples |
|---|---|
| Metrics | Key numbers, metric cards, funnel stages |
| Data | Received counts, numerators and denominators, recomputed rates and changes |
| Analysis | Tests (SRM, difference), intervals of differences, mix decomposition, MDE, sample size |
| Interpretation | The reading line for each metric, interpretation traps |
| Measurement conditions | Period, definitions, assumptions, missing data |
| Actions | Next actions, thresholds that would change the decision, rerun design |
| Sources | Rows of the sources table |

- If a unit's explanation is long, cut it to one or two lines and move the rest into that card's `<details>` or the appendix section (`#appendix`). Explanations removed from the first screen (verdict reason, explanation of reasons, threshold calculation, done-when criteria) go to the appendix.
- Do not delete sections, cards, traps or source rows. Only shorten sentences.
- If you revised a previous version, compare units with `scripts/check new.html --against=previous.html`. It warns when a unit from the previous version is missing.
- Each data type has a minimum set. A variant comparison (A/B) needs an SRM test, intervals of differences per metric, guardrail metrics, a funnel, three or more traps, a rerun sample size, and next actions. A period trend needs intervals of differences against the previous period, a floor or guardrail, three or more traps, gaps, and next actions. Every type includes the five-view table (section 3-2) and the "Time grain" field in the measurement conditions. `scripts/check` warns when one is missing.

## 3-2. Five views and time grains

Put what marketers, product managers and strategy owners each look at into one report. Do not split it by team.
Do not delete views that have no data either. In the view table of the gaps section, write what would be needed to see them.

| View | `data-view` | Question | Metrics to see | Sources |
|---|---|---|---|---|
| Acquisition and cost | `acquisition` | Did customers grow as much as the money spent | paid CAC, blended CAC, CAC payback period, performance by channel, incrementality (holdout, geo experiments, MMM calibration), LTV:CAC, attributed ROAS and incremental ROAS | M11, M14, M15, M20, M30, M34, M38–M41, V48 |
| Experience and behavior | `experience` | Where do users get stuck | Drop-off by step, feature usage, activation definition, behavior by segment, linking usability tests, interviews and support inquiries to numbers | D25, V07, U42, U45 |
| Business and strategy | `business` | Does selling more generate more profit, and what is traded for it | Contribution margin per customer or order, the place in the North Star and metric tree, the cost of the trade-off, business stage, competitor and industry benchmarks | S47, T06, T08, S20, S01 |
| Experiments and trust | `trust` | Can these numbers be trusted | SRM, interval of the difference, guardrail metrics, MDE | X04, X10, D07, T05 |
| Segment cuts | `segment` | What does the total hide | Channel, new and existing, device, region, cohort, plan. Whether splitting reverses the direction of the total (Simpson) | D20, X43, X44 |

- Wrap the metrics section in `<div class="group" data-view="..." id="...">` per view. If a group spans two views, put it in the closer one.
- Put a `<table class="views">` in the gaps section with one `<tr data-view="...">` row per view. The columns are the view, where this report looked (a link to the metrics section), and what is needed to see it. If it was not looked at, write "none" and the data needed.
- Use segments in the verdict only when they are large enough to change it and respond differently (D20, X41). Keep segments you did not use in the table too, with the reason.
- Put a "Time grain" field in the measurement conditions. Write the smallest grain in the data and the grains you regrouped into. Put how a period in progress was handled inside `<details>`.
- The rules for comparing periods are in section 12 of `references/stats-checklist.md`, and period charts in section 12 of `references/visual.md`.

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

The tag of an interpretation trap card is one of three (W51).

| Word | Meaning | Sentences you can write |
|---|---|---|
| Confirmed | Stands on the received counts and their calculation alone. Also includes checking against definitions or terms written in the data | "Hard to call it chance", "The counts did not go down" |
| Suspected | There are signs, but it rests only on back-calculation or assumptions, or the data to separate it was not received | "We suspect this first", "We could not separate them" |
| Possible | Only a possibility, with no supporting signs | "Guess: it may be that X" |

The order for choosing is the table in section 9 of `references/stats-checklist.md`. Do not raise or lower it by feel.

- Do not hedge. Write how far it is certain (W52). Split it into two sentences, like "It is not chance. The cause is still unknown."
- Do not mix fact and guess in one sentence. Start guesses with "Guess:".
- Do not put things that are not in the data into the conclusion. Write missing data under "Missing" in the measurement conditions.
- Write cause phrases such as "thanks to", "rose because of", "is the result of" only when there is an experiment (D32). Without one, write "in the same period there was X". Causes that need data you did not receive (ad spend, impressions) to separate are "suspected" at most.
- The same number reads differently depending on its frame (U49). Write key numbers with both frames, like "210 people used it on sign-up day (98.1%), 4 others".

Add a premise to sentences built on unchecked values.
A value that is exactly 0 or doubled in a week should make you suspect tracking first (X03), so qualify it with "according to the dashboard" or "if this value is right".
Check whether the recommendation holds whether the value is right or wrong. If it does, write it in the reasons line like "if right, A; if wrong, B; either way, C".
If a group's size differs from the total for the period, write both. Write it like "141 of 248 sign-ups were caught in the 7-day cohort".

## 6. Recommendations

- One recommendation, stated firmly (W02). "We could consider X" is not a recommendation.
- Up to three reasons for the recommendation. Each gets one number and one principle ID.
- Write next actions as who does what by when (W53, P45). If the owner is unknown, write the role and "to be assigned".
- A done-when criterion is a result you can see. Not "review" but "a one-line result from opening the usage records of 20 people drawn from the cohort" (P46).
- Do not end with "keep watching". Write the threshold: when, at what value, do what (D16).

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
| "Direct traffic appears to be missing ad tags." | "Guess: visits from ad links without UTM tags may have been counted as direct." | Guess marked |

## 9. Removing adverbs and modifiers

- If the meaning stays the same without it, cut it (W36, W54). After writing, read each sentence with its adverbs and modifiers covered, one at a time.
- Use numbers instead of degree adverbs (W42, W54). Not "conversion rose sharply" but "conversion rose +10.1 pp".
- Use "most" only when you showed the ranking with numbers. If you did not compare, write "one large cause".
- Add a hedge only to uncertainty with a reason (W52). Write "still unknown" where the interval contains 0 or data is missing, and do not add "seems to" to confirmed facts.
- Taste is not evidence (W64). "Looks clean" is not a reason for a verdict.

The degree adverbs the checker counts are the `check.adverbs` list of the report language (section 12). Quotes and the glossary section are not counted.

## 10. Fixing habitual phrasing

The checker counts the habitual patterns in `check.patterns` of the report language (section 12). Each entry is a regular expression and a fix.
English (en) examples: "in order to" becomes "to", "due to the fact that" becomes "because", "in terms of" becomes naming the thing directly, and "it is important to note that" is cut in favor of stating the point.

Korean reports (lang=ko): these are the patterns that creep into Korean reports out of habit. The examples below are Korean sentences.

| Pattern | Before | After | Source |
|---|---|---|---|
| '-적' suffix | "구조적인 문제가 있어요" | "가입 단계에 문제가 있어요" | W36 |
| Stacked '-의' | "가입자의 7일 재방문의 비율" | "가입자 7일 재방문율" | W57 |
| '것이다' ending | "확인이 필요한 것이에요" | "확인해야 해요" | W36 |
| '-들' plural | "모든 사용자들의 기록들" | "모든 사용자의 기록" | W59 |
| '~에 대해' | "전환율에 대해 분석했어요" | "전환율을 봤어요" | W61 |
| '~를 통해' | "실험을 통해 확인했어요" | "실험으로 확인했어요" | W61 |
| '~에 있어서' | "판정에 있어서 중요한 것은" | "판정에서 중요한 것은" | W61, W45 |
| Double passive | "효과가 있는 것으로 보여져요" | "효과가 있어 보여요" | W60 |
| '~에 의해' | "로그가 개발팀에 의해 수정됐어요" | "개발팀이 로그를 고쳤어요" | W32, W45 |
| '-하게 되었다' | "광고를 중단하게 됐어요" | "광고를 멈췄어요" | W36 |

Use the passive only when the actor does not matter to the verdict (W63). Write sentences that carry an owner and a due date in the active voice.

## 11. Writing the verdict line and titles

| Technique | Like this | Source |
|---|---|---|
| Put in the conclusion and a number | Instead of "Weekly metrics", "Sign-ups rose 12% and 7-day return visits fell 3 pp" | E01 |
| Make the action visible | Instead of "Improvement is needed", "Stop new ads and first find out why return visits are low" | W53 |
| Do not hide the answer | Do not write teaser titles like "Conversion rate: what happened?" | E03 |
| Keep it short | Verdict within its length limit, the sentence above a chart in one line. Period and unit go in the caption | E05 |
| A common frame with words only this report has | Put the metric name and numbers into the frame "Stop X and do Y first" | E06 |

The sentence above a chart is what the chart shows, not a label (E07, U36, U56).
If the verdict will not fit in one sentence, the judgment is not formed yet, so go back to step 5 (E04).

## 12. Check lists

The word lists and patterns `scripts/check` reads are no longer kept in this file. They live in `locales/<code>/strings.json`, under the `"check"` key, and the checker applies only those of the report language.

- `banned`: banned words (section 7). Caught as failures.
- `formal`: the formal-style pattern (section 3). Empty for languages without such a rule.
- `adverbs`: degree adverbs, one word per entry (section 9). Counted as warnings only. Banned words do not go here.
- `patterns`: habitual phrasing and translationese, one `[regular expression, fix]` pair per entry (section 10).
- `limits`, `body_sentence`, `sentence`: length limits (sections 2, 3 and 3-1).

The Korean degree adverbs and the Korean translationese patterns that used to be fenced in this file are in `locales/ko/strings.json` (`check.adverbs` and `check.patterns`). Edit them there.

### Other languages

English, French, German, Japanese and Brazilian Portuguese have their own lists in `locales/<code>/strings.json`.
The checker applies only the rules of the report language, so a Korean pattern never fires on an English report and the reverse.

## 13. Terms per language

Every report goes through the terminology pass in SKILL.md step 6. The glossary of the report language (`locales/<code>/glossary.md`) is the source: its first column is the preferred term, "Avoid" lists competing names. One concept keeps one name in the whole report, the glossary and the chart labels. Abbreviations are spelled out once at first use. `scripts/check` warns on an avoid word and on a report that mixes the preferred term with an avoid word ("two names for one concept").

### Korean (ko)

- Register: 해요체 in reports. Glossary definitions are one or two 해요체 sentences.
- Abbreviations stay in Latin capitals (SRM, MDE, CVR, ROAS, CAC, LTV, WAU, MMM, YoY, WoW, MoM). Spell each out once in the first sentence that uses it: Korean first when the Korean name is standard ("표본 비율 불일치(SRM)", "최소 검출 효과(MDE)"), acronym first otherwise ("CAC(고객 획득 비용)", "ROAS(광고비 대비 매출)"). Headings, KPI labels and table cells may use the short form.
- Loanwords settled in Korean are written in Hangul: 가드레일 지표, 홀드아웃, 드라이버 지표, 리텐션, 코호트, 퍼널, 유닛 이코노믹스. Do not mix in "guardrail", "holdout", "activation".
- AARRR stages: 획득, 활성화, 유지, 매출, 추천, also in metric tags and funnel notes.
- Most often wrong: attribution is 기여 분석 (기여 ROAS, 기여 매출), never 귀속; practical significance is 실질적 유의성 기준, never 실용 경계; sample ratio mismatch is 표본 비율 불일치.
- Keep the dashboard's own metric name (Sign-up CVR) and use only that name inside the report, not a second one like 가입률.
- Particles follow standard Korean spacing: a particle attaches to the Latin word, number, symbol or code before it with no space (`SRM으로`, `2예요`, `13.6%가`, `` `fill.py`가 ``). `scripts/check` warns on a space before a particle in Korean reports. Units: %p for percentage points; 군당 for "per variant".

### English (en)

- Experiment vocabulary follows Kohavi, Tang and Xu (2020): variant (not arm or group), goal metric (not primary metric), driver metric, guardrail metric, sample ratio mismatch (SRM), minimum detectable effect (MDE), practical significance boundary.
- "Threshold" means only the decision threshold set in advance. The experiment's minimum worthwhile difference is the "practical significance boundary".
- Spell out an abbreviation once at its first use in running text or a KPI label, then use the short form: sample ratio mismatch (SRM), minimum detectable effect (MDE), customer acquisition cost (CAC), customer lifetime value (LTV), marketing mix modeling (MMM), weekly active users (WAU). Fixed labels that readers take as words stay short: 95% CI, D7, A/B, p-value, WoW, MoM, QoQ, YoY.
- Marketing terms follow Google Ads and GA4 help: return on ad spend (ROAS), incremental ROAS, attribution, conversion rate, holdout group. Write "conversion rate" in prose; CVR stays only in the glossary's Find column.
- Name the full metric once and keep it: "sign-up conversion rate", "purchase conversion rate", "North Star Metric". Do not switch to "sign-up rate" or "North Star".
- Percentage-point differences use "pp"; intervals are "95% confidence interval" or "difference interval". Plain short sentences, no em dashes, no hype words.
- The report's judgment words are "verdict" and "decision". Do not use "call" as a second name.

### French (fr)

- Loanwords: keep the English words French practitioners write as is: North Star Metric, holdout, ROAS, CAC paid and CAC blended, dark social, sample ratio mismatch (SRM). Everything else takes its French name (indicateur garde-fou, effet minimal détectable, intervalle de confiance, marge sur coûts variables).
- Base word: "indicateur" for metric, never "métrique" (indicateur levier, indicateur garde-fou, indicateur cible, arbre des indicateurs).
- Abbreviations: spell out once at first use in the report body, French name first, abbreviation in parentheses: chiffre d’affaires (CA), coût d’acquisition client (CAC), valeur vie client (LTV), effet minimal détectable (MDE), modèle de mix marketing (MMM). Then use only the short form.
- Marketing terms follow Google Ads and GA4 French help: entonnoir de conversion (not tunnel), taux de conversion (not taux de transformation), site or trafic référent, ROAS (retour sur dépenses publicitaires).
- Statistics: intervalle de confiance (IC), valeur p (not p-value), khi-deux, puissance statistique, taille d’échantillon. Write "intervalle de confiance à 95 %" as one phrase so the checker reads 95 % as a constant.
- Numbers and units: decimal comma, narrow space as thousands separator, non-breaking space before %, :, and "pt" for percentage points. "granularité" for the time grain, never "maille".
- Register: neutral, impersonal "on" and the infinitive for actions; no "afin de", no "au niveau de".
- Most often wrong: tunnel vs entonnoir, maille vs granularité, taux de coût vs taux de coût d’achat, marge de contribution vs marge sur coûts variables, p-value vs valeur p.

### German (de)

- Loanwords: keep English where German practitioners write it so: Holdout, Guardrail, Funnel, Conversion-Rate, Retention, Checkout, Release, ROAS, Paid CAC, Blended CAC, Sample Ratio Mismatch (SRM), Minimum Detectable Effect (MDE). Join them to German base words with a hyphen (Guardrail-Kennzahl, Holdout-Gruppe, Checkout-Abschlussrate).
- Base word: "Kennzahl" for metric, never "Metrik" (Treiberkennzahl, Guardrail-Kennzahl, Zielkennzahl, Kennzahlenbaum). Fixed English names stay: North Star Metric, One Metric That Matters.
- Classic statistics and accounting stay German: Konfidenzintervall (KI), Teststärke (not statistische Power), Stichprobengröße, Dreierregel, Deckungsbeitrag, Wareneinsatzquote, CAC-Amortisationsdauer.
- Abbreviations: spell out once at first use in the body, long form first: Kundenakquisitionskosten (CAC), Return on Ad Spend (ROAS), inkrementeller ROAS (iROAS), Customer Lifetime Value (LTV), Marketing-Mix-Modell (MMM). Then the short form only.
- Marketing terms follow Google Ads and GA4 German help: Conversion-Rate with hyphen (not Konversionsrate, not "Conversion Rate"), Attribution, attribuiert.
- Numbers and units: decimal comma, dot as thousands separator, "Pp." for percentage points, "Mio. KRW", "95-%-KI" with hyphens. "Granularität" for the time grain; "Einheit" is reserved for "Zähleinheit".
- Register: Sie-form for instructions, plain nominal style, no "Metrik" compounds.
- Most often wrong: Driver-Metrik vs Treiberkennzahl, Guardrail-Metrik vs Guardrail-Kennzahl, Konversionsrate vs Conversion-Rate, Vertrauensintervall vs Konfidenzintervall, CAC-Amortisation vs CAC-Amortisationsdauer.

### Japanese (ja)

- Register: です・ます. Definitions are one or two short sentences.
- Abbreviations stay in Latin capitals and are spelled out once in the first sentence that uses them, full-width parentheses: サンプル比率の不一致（SRM）, 最小検出効果（MDE）, ROAS（広告費用対効果）, CAC（顧客獲得コスト）, LTV（顧客生涯価値）. Headings, KPI labels and table cells may use the short form.
- Loanwords practitioners write in katakana stay katakana: ガードレール指標, ホールドアウト, アトリビューション, アクティベーション, リテンション, コホート, ファネル, サンプルサイズ. No Latin-script mixing (guardrail, holdout) and no calques (帰属).
- Japanese words where they are standard: コンバージョン率, 信頼区間, 検出力, 増分, 限界利益, しきい値, 前年同期比.
- AARRR stages: 獲得, アクティベーション, リテンション, 収益, 紹介, also in metric tags and funnel notes.
- Most often wrong: attribution is アトリビューション (not 帰属); practical significance is 実務的有意性の基準 (not 実用上の境界); threshold is しきい値 (not 基準線); sample size is サンプルサイズ (not 標本サイズ).
- Numbers: ポイント for percentage points, 群あたり for "per variant", no space between number and unit.

### Brazilian Portuguese (pt-BR)

- Loanwords kept in English, as Brazilian growth and data teams write them: holdout, guardrail (in "métrica de guardrail"), SRM, North Star Metric, outliers, CAC blended, payback, trade-off. Everything else is translated.
- Spell out each abbreviation once at first use, Portuguese first: custo de aquisição de cliente (CAC), custo da mercadoria vendida (CMV), retorno do investimento em publicidade (ROAS), valor da vida útil do cliente (LTV), efeito mínimo detectável (MDE), modelagem de mix de marketing (MMM). SRM is glossed with its English name: sample ratio mismatch (SRM).
- Marketing wording follows Google Ads Ajuda and GA4 in pt-BR: "retorno do investimento em publicidade", "valor da vida útil", "atribuição", "taxa de conversão". Ad spend is always "investimento em mídia", budget is "verba".
- Experiment wording: métrica-alvo (not métrica principal), métrica de entrada (not métrica impulsionadora), métrica de guardrail, grupo (variant), limite de significância prática. "Limiar" is reserved for the decision threshold.
- "Regra do 3" for the 3/n bound, never "regra de três" (that is the school proportion rule). "Grupo de controle" is the A/B control and is not a synonym of holdout.
- Numbers: comma decimal, dot thousands, "p.p." for percentage points, "IC de 95%", "mi KRW" for millions. Day-of-week wording is "composição de dias da semana" and "índice de dia da semana".
- Register: neutral "você" imperative in actions ("Divida", "Reveja"), short sentences, no hype words.

## Things with no original source found

No public source was found for So What and Why So, a word-count standard for English sentences, a general rule for rounding decimals, or a one-page report template. The IPCC-style certainty scale is T17.
The three certainty words (confirmed, suspected, possible) are this skill's own, following W51 and W52.
