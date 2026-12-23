# Changelog

## Unreleased

### A leaner skill, sized to the question

The skill was run on three questions beside its old version and beside no skill at all. The old version answered correctly but turned a two-number question into a 158 KB report, and read about 310 KB of rules for one A/B test.

- Step 1 sizes the answer: a quick answer in chat with no file, a brief (`fill.py --skeleton --brief`), or the full report. `scripts/check` asks less of a brief and warns when its open text is too long for one.
- `SKILL.md` went from 47 KB to about 16 KB and its description under the 1,024 character limit. `references/visual.md` keeps what an author needs; the chart catalogue is `references/charts.md`, the template's internals are `references/design.md`, and per-language writing rules are `locales/<code>/style.md`. `charts.py help <kind>` prints one chart's fields.
- `evals/` holds six questions with synthetic data and graders.

### Calculations the runs had to do by hand

- `stats.py peek`: what reading a test early does to its p-value and false win rate. `stats.py fade`: whether a lift lasted past its first days. The minimum detectable effect in the chart and in `stats.py mde` now agree.
- `stats.py cost`: cost per result with the exact interval of the count, the results a goal needs, what the last extra spend bought, and what the next budget has to bring.
- `campaigns` takes a cost goal on a later result (`result`, `results`). A row whose whole interval is over the goal is cut without waiting for its cohort, which also settles a campaign with zero results. Rows are ordered by that cost.
- **Fixed:** the cost per retained user divided spend by the wrong count when the return cohort was not the whole sign-up group. It is now the cohort's own spend over its retained users (`cohort.spend`), or the cost per result over the cohort's return rate.
- `stats.py size --have N`: how many more are needed when part of the sample is already in.
- `reuse.goal` judges the return rate against a goal instead of a floor.
- `stats.py mix` accepts a segment that started or stopped, and counts it as mix.
- `signals` takes `changed` for a metric whose definition moved, and calls it not comparable instead of an improvement.
- The decision block can compare two to four options, "no change" among them. `decision_rule` can say a test is still running (`running_until`), and that it runs on although a guardrail failed. On a phone each option becomes its own block.
- Guardrails: `hold` while the cause can be fixed, `bad` when the harm is clear, and customer harm stops the test now. The cost of waiting is written beside the cost of acting.

### What a blind comparison found

Independent analysts graded the answers without knowing who wrote them. The new version came first on the ads question and the quick question, and last on the A/B test, behind an answer written without any skill. Five more comparisons followed (push copy twice, the A/B test again, a landing page, a retention drop): each time the answer without a skill was narrowly preferred, with the numbers right on both sides. The reason given was apparatus the decision did not need, which is what the brief drops now. One run per setup, and the last rules here have not been graded yet. Several of the errors came from this skill's own tools.

- **Fixed:** `stats.py peek` called 8.3% the false win rate. That counts losses too; a false win for the new version goes from 2.5% to 4.2%. The output now gives both, names the O'Brien-Fleming limit and prints the Pocock limit beside it.
- **Fixed:** `stats.py fpr` assumed 80% power without saying so. It states the power, and `--test <base> <lift> <n>` uses the power the test really had.
- **Fixed:** the experiment chart showed a significance level of 0.05 as part of the plan when the plan gave none. It is now marked as assumed.
- `stats.py project`: a test in the middle. Results in hand stay fixed; it gives where both groups end, the chance of reaching the goal, the line in counts and what waiting costs.
- A cause hypothesis graded high or mid without a number behind it gets a warning. The experiment chart says "rule set on, by" where it said "date set and owner", which read as the decider.
- `scripts/check` no longer counts the numerator and denominator behind a rate as sentence length, and its message for a rate without n names the macro to write. The scripts leave no cache files in the skill folder.
- New rules: both sides of a threshold lead to different actions, a base period left out is named, a proposal gets its ceiling, an open window is checked against how much of it has passed, clearing one suspect does not convict the other, a check says what happens on both sides of its cut-off, a follow-up test is sized for the guardrail too.
- `stats.py mix` names a segment whose denominator moved while its numerator did not, the mark of a changed definition or a bot filter. It used to advise reporting that part as a better rate.
- A guardrail row of the `delta` chart takes its own limit. It used to be called "inside the practical boundary" of the goal metric while it was over its own limit. From six rows on the chart drops the per-row advice to re-run.
- The experiment chart no longer says that a running test can only be fixed or dropped when its plan still allows shipping.
- A brief is no longer asked for the rows of a full report, and projected numbers no longer have to be called back-calculated.
- `stats.py fade --days` tests the days without a chosen cut, so a cut picked after seeing the data is not the only p on the page.
- `stats.py cost --next` prints the line the next budget step has to reach, counted on the added money alone, with the chance of passing it if that money buys nothing. Extra results that cannot be told from none are reported as two counts.
- Rules: a plan made before the data stands, and a departure is called one. The cost of waiting is measured from today's split. A guardrail states the largest rise it lets through. A budget choice includes "same total, moved", and the first screen says what the recommendation gives up.

### Values that came out wrong

Expert reviewers rebuilt reports from the same data and compared them number by number, and two more read the fixes. These things were wrong without any check noticing.

- **Fixed:** a computed value typed into the text (`{{ref calc ...}}`) passed every check whatever it said. Arithmetic is now a formula, `{{calc 210/1546-10% +%p}}`: the build works it out, `scripts/check` works it out again, and one that can be seen to come out a hundred times off is refused, as is a unit like bps or "% of users". `review.py trace` looks up the numbers of each formula and change, and the numbers of a value copied from a script or written into a tag by hand, in the data table with its sign. A copied value and its interval have to share a row, and an interval that lost the minus of one end is reported. A slip that lands on another number of the table still passes, and trace says how many values it matched that way.
- **Fixed:** `review.py trace` skipped counts typed as plain text in some places: `999/5,000 users`, ₩9.65M, a count after a colon ("Week 48: 347 users"), a number of hours like 1,546 and a count like 2,050 that could pass for a year. It read the last day of `12/11–14` as a count. The usual ways to write a date, a week or a clock time in the six report languages are no counts, and a data table may keep the notation of the report (4.836 in German, 2 250 in French). A decimal typed as plain text, like 4.6 orders, is listed when the table lacks it, without failing.
- **Fixed:** no report could be built on Python 3.11 or older. The scripts run on 3.9 and later, and the self-test looks for the usual slips.
- **Fixed:** `--comparisons` widened the intervals but left the sample size, the smallest detectable effect and the segments of a mix at the uncorrected level. From 10% to 12% with three comparisons, a test needs 5,124 users in each group, not 3,841.
- **Fixed:** `stats.py project` drew the two arms from separate rates in "if B equals A from now", which gave the wrong chance (40% where 35% is right). A group without an event yet no longer makes a chance certain.
- **Fixed:** signals of rare events, in rates and in plain counts. After periods of only 0% (or 100%) no jump was ever a signal, and after one or two events a single event, or a row of zeros, was one. The limits are never narrower than Fisher's exact test gives now, a run is added up, and a judged window is also judged on its total. In simulations of a process that never changed, with 6 to 30 earlier periods and under 5 events expected in each (under 1 for a count), up to 53% of the charts had a signal when the latest period was judged, and now 3% at most; with the last seven judged it was up to 88%, now 10%. The price: a small rise of a rare event takes more periods to show.
- **Fixed:** the limits of a rate took its baseline as exact. After eight periods of 100 people, a period of 5,000 had a signal in about a third of the charts where nothing had changed, now in under 3%. Between equal periods the limits are about 6% wider. Periods of a few events that happen to look alike no longer make them narrower than chance.
- `stats.py xmr --measure`, and `"count": false` in a row of `scorecard` or `signals`, for whole numbers that are measured and not counted, such as days. They keep the usual limits. Time and percent units are taken as measured without it.
- **Fixed:** a scorecard row judged a latest value on 12 people when one older period had no denominator. A sample under the minimum is not judged there either.
- **Fixed:** with a declared `baseline` and `judge`, one row with an empty or small period stopped the whole report. That period makes its own window shorter now. Neither window borrows another period to fill up, so a week after a known change does not slip into the baseline. Rows with different numbers of periods are refused there, since the first 8 weeks of one are not those of the other. The message says to put `null` before the first value of a metric measured later. A `baseline` or `judge` inside a row of `signals` was ignored without a word and is refused too. The note under the scorecard says which periods are judged and where the limits come from; it named the default windows whatever was declared. Where the judged window is empty, the signals chart says that an earlier period was read, as the scorecard does.
- **Fixed:** a point that sits exactly on its limit could be drawn outside it while the text said inside. Dots, hover text and verdict read one result.
- **Fixed:** the scorecard called two bad rows `good`: a row far short of its target when no floor was set, and a row past its target with a signal of concern. Its summary counts every target not met, also in rows with a floor.
- **Fixed:** means of a few values used the normal distribution, so four weeks against four weeks showed a difference that was not there about 10% of the time instead of 5%. They use Student's t.
- **Fixed:** a scorecard row whose shown periods are all empty, such as D30 retention in a weekly report, was read as a count: its target of 35% stood as "35 users", and its signal came from the wrong limits.
- **Fixed:** the scorecard wrote the change of a percentage typed without its n in percent: from 43% to 45% it read "+2%". It reads +2.0 pp.
- **Fixed:** the metric dictionary printed a count over a count as a rate ("450%" for 450 users). It keeps the unit written in it. Korean particles after a filled-in value follow its last sound.
- **Fixed:** in Korean and Japanese reports an amount in won was always rounded to units of ten thousand, so 3,300 won read "0만 원". Under 1,000,000 it is written in full, and in the other languages an amount from 1 to 10 million won keeps two decimals (₩1.05M).
- **Fixed:** in German, French and Portuguese reports a count typed with a point, `{{rn 1.202/15.460 Nutzer}}`, was read as 1.2 of 15.46. A number that can be read two ways is refused, with what to type instead.
- **Fixed:** the year example gave the range of its LTV:CAC as 1.55 to 1.75. It is 1.52 to 1.79.
- **Fixed:** a change that rounds to zero read "+0.0 pp", a small fall included. It has no sign now. A small change in a count, `{{d 0.46>0.49 notes}}`, read "+0.0notes". It reads +0.03 notes, and the number of decimals can be set there too.
- **Fixed:** `stats.py pace` and its chart drew the forecast too narrow for a few points: with 8 points it held 91% of the time, not 95%.
- `--comparisons` also sets the level of `fpr` and `peek`, which say the p-value they hold for, and a command it does not touch says so.
- **Fixed:** a glossary entry was added for a term nobody wrote ("D16" brought in "D7 retention"), a term with a comma in its name was never found, and the event log pointed at dotted lines on charts that had none.
- **Fixed:** on a phone an opened chart table pushed the page sideways. The seven tables scroll inside their own box, and `__reportCheck()` measures with every folded block open.
- **Fixed:** the plugin manifest kept version 1.0.0, so installed copies never received an update. It has no version now, and each commit counts as one.

### Less to read on the page

- A brief closes its definitions, caveats, references, terms and diagnosis ladder to one line each. The line keeps the section's conclusion, a link into a section opens it, and print shows all of it. The two test briefs went from 3,458 to 2,107 and from about 6,500 to 4,284 open characters with nothing removed.
- A brief no longer has to carry metric cards, which repeated its key numbers. It needs the chart that proves the headline.
- A brief has no glossary, no legend of grades and no empty references: terms and grades explain themselves in tooltips, and the references appear when the text cites a rule.
- The `delta` chart takes `"sides":["A","B"]` and shows both rates with their counts beside the difference.
- A brief drops the reading strips, folds the two grade legends into one block and shows no empty bar above its first section.
- The rules of the campaign table are folded, and undecided rows of a `delta` chart share one note on what the sample could detect.
- The campaign table fits its column at 1440px with a cost goal.

### Fewer false alarms

- The Korean phrase "을 넘어" is allowed in numeric comparisons. `review.py trace` reads 18만 7,000 as one number. A before and after chart is no longer checked as an A/B test. Whole-number ranges that touch count as sharing a boundary.
- An action's title and its owner, date and done-when parts are measured as separate sentences. A campaign cut on cost alone no longer needs a cohort. Date ranges are not counted as untraced numbers.
- The ledger takes the project name from the folder around an output folder such as `reports/`.
- The self-test runs its broken examples in parallel.

A senior analyst review found errors that passed the checker and the step 8 review: a change split against a week with paused ads, a spend decision with no cost on the page, a re-judgment no sample could decide. These rules catch or prevent that class of error.

### Baseline, attribution and cost

- One normal baseline. Step 1 marks each period normal or abnormal, and the metric definitions declare the base (`dd data-baseline`, `data-abnormal`). `scripts/check` fails a base listed as abnormal and warns when one value is compared with two bases outside `data-alt-baseline`, or when periods are compared without a declared base. `stats.py mix --base <label>=<segments> --abnormal <label>` splits one change against several bases and prints a table to cite, with each segment's rate effect and the interval of its own difference (`references/stats-checklist.md` section 15).
- Attribution claims ("main driver", "mostly because of") carry their decomposition number and base, and are confirmed only when the normal base agrees. A check of one cohort uses that cohort's numbers (`references/stats-checklist.md` section 7).
- Cost and unit economics. A spend, acquisition or ads decision shows cost or requests it as the first action and lists it as missing; `scripts/check` warns otherwise, with cost and topic words per language in `locales/*/strings.json`. Learning-budget framing when revenue is near zero, and a stop rule from the upper bound for segments with exposure and no conversions (`references/frameworks.md` section 11).
- Observational or randomized. A section that compares segments carries `data-design`; `fill.py` adds a note to an observational one, and the checker warns when it is missing or when an observational section uses the word for experiment (`references/frameworks.md` section 10).
- Decisions that can decide. `stats.py threshold --expected` says whether a re-judgment can pass or fail with its n and how likely each zone is; `stats.py size --observe-days` adds the observation window. A sizing table carries `data-sizes`, `data-eligible` and `data-next`, and the checker warns when the action it points at uses another metric (`references/stats-checklist.md` section 16).

### Verdict, consistency and review

- A verdict that changes behaviour, and a verdict metric that fits the product's rhythm (`references/frameworks.md` sections 12 and 13). The threshold names its decision owner (`data-owner`, shown at its end), and the checker warns when every next action is unassigned.
- One rule for "below the floor": the scorecard calls a rate below the floor only when its whole interval is, and an interval across the floor is "at the floor" (hold). The checker compares "N below the floor" in a chip or badge with the scorecard.
- Diagnosis ladders leave no undecidable gap: a test whose prediction and rejection share no value states its unclear zone and its action in `p.dg-unclear` (rendered in the ladder), or the checker fails it. Absence claims ("no bottleneck") need a number in the same sentence.
- `review.py trace` lists every k/n pair and prose count missing from the data table and every data section no number of the report uses. The review packet adds the comparisons and their bases, claims of cause and absence, ladder tests, sizing, owners and the trace list, and ends with a Recount table and a senior analyst checklist (items A to L); `review.py done` requires 10 recounted numbers and an answer to every item (`references/review.md`).
- The examples carry the new markup and content: a declared base, observational designs, decision owners, unclear zones and traced numbers.

### Layout

- A new sentence no longer starts with a word or two at the end of a line. `fill.py` wraps each sentence of multi-sentence prose in `span.snt` (per-language sentence ends, abbreviations and decimals kept whole, top level only, the same output on rebuild), and the page script starts a sentence on a new line when it would run from the end of one line onto the next. A sentence that fits in the space left stays. `scripts/check` fails a nested `span.snt`.
- The funnel is drawn as a trapezoid by default, and with `"forms"` the trapezoid comes first, then bars and flow. The trapezoid shows the numbers and hover text of the bars, including the share of the first step and a detached step of another cohort.
- Small funnels by segment: every row answers on hover and focus with the share kept of the step before (k/n), the drop-off and, on the red row, "biggest drop-off". One Tab stop per panel and the arrow keys walk its rows. A key above the panels names the red tone in all six languages.

## 1.0.0 (2026-12-05)

The first public release. It builds on the first internal version and adds what came out of using it on real reports.

### Languages

- Reports are written in the user's language. `locales/<code>/strings.json` holds the fixed labels, page script text, chart and period text, number, date and currency formats, the role table, and the checker's vocabulary and writing rules; `locales/<code>/glossary.md` holds the glossary. Korean, English, French, German, Japanese and Brazilian Portuguese (`pt-BR`, region folders are supported) are included; other languages get English labels with their own `<html lang>`.
- `scripts/l10n.py` formats numbers per language (13.6% / 13,6 % / 1.234,5) and reads them back to one plain form, so `scripts/check` runs the same arithmetic checks in every language. Writing rules apply per language: Korean keeps its polite-ending and particle rules; English, French, German, Japanese and Brazilian Portuguese have their own banned words, adverb lists, sentence-length limits and gloss patterns.
- `fill.py --lang <code>` (or a `.<code>.` file name) sets `<html lang>` and the page strings; `fill.py --skeleton --lang <code>` prints the body skeleton with the labels of that language.
- The template picks a font stack per language (Korean, Japanese, Chinese, Latin), keeps whole words for Korean, uses strict line breaking for Japanese and Chinese (with phrase-aware wrapping for Japanese, and sentences split on 。 for the length rule) and hyphenation for French and German. Signed ranges read "−8.8 to −5.9" instead of two dashes.
- Examples come in several languages: the one-year store report in Korean, English, French, German, Japanese and Brazilian Portuguese, the A/B test and the weekly OKR review in Korean and English. All docs, comments, help and checker messages are in English.

### The first screen

- The first screen is defined as the verdict, the three key number cards, and the recommendation sentence. On a 1440x900 window they fit in the first 810px. The rest of the decision panel (reasons, threshold, next actions) follows right below. `__reportCheck()` reports `fitsFirstScreen` by that rule and keeps the whole panel's bottom as a reference value.
- Spacing follows six tokens, multiples of 4px. Cards keep 16px between them and 12px between blocks inside. `__reportCheck()` reports gaps that are too tight.

### Color

- Series and status colors share one lightness step in OKLCH, so no series stands out by accident.
- Emphasis goes to the verdict band alone. A selected role chip uses a light tint, a dark border, a check mark, and bold text rather than a solid fill.

### One light page and a new palette

- Dark mode and the display button are gone. A report ships one light page; `scripts/check` fails a report that adds dark mode values (`prefers-color-scheme: dark`, `[data-theme]`) or a display button, and `fill.py` drops the button from bodies written before. The page strings for the button left all six `strings.json` files.
- The palette comes from Design Seeds "Color Heaven" (source colors 9AABD2, 527099, 3A4663, 6A5D8A, B492BA, E6D8E1). The source colors were too soft for the dataviz palette validator, so only lightness and chroma were raised: blue `--s1` 476aa8, mauve `--s2` b67db8, violet `--s3` 64519c, cool greys 4a5168 and 8a91a5 for the rest, ink 232a3d, rose `--bad` b43c6c. Values, contrast and separation are in `references/visual.md` section 7.

### Content

- Shorter text no longer means less content. Analysis, data, sources, interpretation, metrics, measurement conditions, and actions all stay; long explanations move into collapsible panels or the appendix.
- Terms are underlined once per section with a tooltip, and a collapsible glossary at the end lists only the terms the report uses.

### Perspectives and periods

- Metrics are read from five perspectives: acquisition and cost, experience and behavior, business and strategy, experiment and trust, and segments. A table at the end says which perspectives the report covered and what data each missing one would need, per role.
- With daily data, `scripts/stats.py period` finds the smallest unit and regroups into week, month, quarter, and year. It compares like with like, computes DoD to YoY, a 7-day moving average, and a day-of-week index, and marks unfinished periods. Charts get a tab per unit.

### Charts

- New chart kinds: a line with its interval band, a year-over-year overlay, a dumbbell for two values per row, and a slope chart for two periods.
- Labels at the left and right edges of a chart stay inside it on a 390px screen.

### Role chips

- Readers can filter the report by role: executive, marketing, product, and strategy up front, and five more (finance, data, UX, engineering, CS and operations) under one toggle. Each chip shows how many blocks it keeps, and a chip with none is dimmed with a tooltip that points to the gaps section.
- Several roles combine as a union, and "All" is exclusive. The choice stays in the URL (`#roles=...`). Hidden blocks are collapsed, never removed, and a link into a collapsed block opens it.
- A status line always says which roles are on and how many blocks are hidden, on screen, for a shared link, and in print.
- Role chips and section links sit on a sticky two-row bar under the header. Each row scrolls sideways when it overflows, by drag, wheel, swipe, keyboard, or arrow buttons, with fades at the edges. The current section is marked as you scroll. Scrolling down collapses the chip row, and scrolling up or focusing the bar expands it.

### From a live dashboard

- `scorecard` chart: every key result of an OKR review in one table with the last periods, the change, a status set by rule (below floor only when the whole 95% interval is past it; can't tell on a crossing interval or n under 30; watch within 10% of the floor or after a 20% drop beyond noise), floor and target, progress from the first period, direction and a small trend. A hand-set status needs a reason, shown in the row. Count changes show a percent only on a base of 100 or more.
- Event log: `ledger.py event`, `events`, `check` keep deploys, features, campaigns, price changes, incidents and tracking changes per project, with the metrics each should move; `due` lists changes whose effect check is due. In a report, one `data-events` block numbers the events by date; every dated chart draws the same number and the report gets an event log section with a note on changes within 7 days of each other.
- Daily lines leave out days whose denominator is under 20 and say how many; on spans of up to 92 days each day is a dot, hollow under 50.
- Metric cards can carry "if it rises, if it falls, act when" lines and a "Not the same as" line; a `<pre class="query">` in a definition becomes a folded query with a copy button.
- `references/frameworks.md` section 6 writes the status rule as a table; `references/stats-checklist.md` adds comparing a segment with the total without it, and counts before percents on small bases.

### Charts in narrow cards

- Interval, difference and dumbbell charts stack when their own box is under 540px (a container query, so a half-width card counts, not only a phone): the row name and value share the first line and the plot gets the full width below. Row names keep at least 6.5em, so a short label such as "11-16 주" no longer breaks into three lines.
- `fill.py report.html` on a finished report no longer adds a second role bar, and term tooltips get the same particle glue on the first build, so rebuilding a finished file changes nothing (`selftest` checks it).

### Gathering the data

- Step 0 runs before every report. The skill first looks for data within reach without asking: attachments, data files in the working folder, connectors (MCP servers, including deferred tools), signed-in command-line tools such as `bq` and `psql`, context sources (issue trackers, chat, release notes) and the ledger. It then asks one round of questions (decision, period, sources to pull, grouped by kind) and pulls the chosen sources read-only, aggregated at the source, with the comparison period and one before it. Each pull is recorded in the "Sources" section of the data table. A source that needs sign-in is reported and skipped. `references/sources.md` holds the procedure.

### Following the expert canon

A review of how Few, Tufte, IBCS, Amazon's weekly business review, Wheeler, Microsoft ExP, Spotify, Minto, Amplitude and Kaushik build metric reports changed the parts that had followed one internal dashboard.

- The scorecard asks two questions per key result. Signal: is the latest value outside its natural process limits from the periods before it (`stats.py xmr`; XmR for counts, Laney p' for rates; 8 in a row on one side also counts; too little history and provisional limits are said)? Against target: a bullet graph with floor and target bands and the previous period, plus one word. Colored status dots, fixed "20% worse" and "within 10%" rules, "two periods in a row" and confidence intervals as a test of weekly movement are gone (X65, X66, U78, U79).
- Rows carry a role (north star, input, guardrail, context; context is shown apart and not judged), the OKR type (committed or aspirational, read as a 0 to 1 score), a target basis (otherwise "provisional target") and, for rows with a signal or below the floor, an explanation. Red marks only the bad side, with a glyph and a word. Every cell shows its evidence on hover. The checker warns past 6 judged rows (D47, D48, M46).
- Every report has a "What is judged" section right after the jump bar: who the service serves, when users get value, how it makes money, what is being tried and why, and where to look. The checker fails a report without it.
- A/B reports state their rule in a `decision_rule` chart (Spotify's conditions: quality, goal metric, guardrails, deterioration) and the recommendation follows from it; the checker fails a verdict that differs. `data-srm="fail"` adds a "results invalid" banner and requires `hold`. A difference whose interval contains 0 prints the smallest difference the sample could detect; a borderline p asks for a re-run (X67).
- The verdict line must be a claim ending like a sentence, not a topic; an optional question line sits above it. Charts take a `sub` line (who, what, when, unit, n).
- Smaller fixes: the biggest funnel drop-off is the largest absolute loss and open windows are marked (V55); segment comparisons need 25 events on each side, offer Benjamini-Hochberg and mark post-hoc segments as hypotheses (X68); days left out of a daily line stay as grey dots on the axis; event numbers say "after", not "because"; long sparks get the natural-limit band (U80). Eleven principles were added (420 in all).

### Segments, funnels and leavers

- `interval` compares segments: `"compare":"rest"` puts higher, lower, difference unclear or no call on each row, against the sum of the other rows rather than a total that includes the row itself. Bonferroni widens the intervals for the rows compared, rows under 100 in the denominator get no call, and a segment holding half the numerator or more gets a concentration note. `"second"` with `k2` adds a hollow dot for the next stage on the same denominator.
- `stage_mix` draws one 100% bar per funnel step, so a segment whose band widens down the steps visibly keeps more of its people.
- `funnel` names its biggest drop-off: the step that keeps the smallest share of the step before it.
- Step 4 splits the people who left by their day-0 state (did not use, used a lot, ran out of credits, hit an error) and compares return rates; if every group returns about equally little, the cause is upstream.
- The measurement conditions get an optional "Definitions and limits" row: identifiers per numerator and denominator, the source priority for visitors with several sources, shared exclusions, and the date an event uses. The "Sources" record has a matching column.
- The event legend under daily charts is a block, not a paragraph, so the checker no longer reads twelve events as one long sentence. In the event log, a change with no goal metric shows no "not checked yet".

### Knowing what is judged

- Step 0 first reads the intent sources: attached PRDs, strategy reports, service decks, the repo (README, pricing config, tracking event names) and links the user gave. It writes the scope, the service in four lines, and the objective of the attempt with its key metric, before any number is recomputed. Campaign objectives are inferred from the strongest signal available (platform objective, dated brief, landing page call to action, UTM, creative); signals that disagree are a finding. `references/sources.md` section 2.
- The measurement conditions get a goal row with `data-basis`: `stated` (a number and date set before the data, with `data-doc`), `direction` or `assumed`. `fill.py` labels it, and `scripts/check` fails a missing goal, a missing basis, a stated goal with no document, and a `good` verdict on a goal that was not stated. X30 used to live only in the docs; it is now checked.
- `references/frameworks.md` section 1 has a table from objective (awareness, acquisition, activation, retention, reactivation, revenue, referral, feature or experiment) to key metric, supporting metrics, guardrail and common trap. For one attempt, that key metric is the OMTM.
- The event log is where a report judges each attempt: `ledger.py events --json` carries goal metrics, expectation and the checked result, and the event log section shows them as columns (worked, made it worse, no change, cannot tell, not checked yet).
- The review asks whether another plausible objective would flip the verdict, and praise gets the same tests as criticism.

### Layout rebuilt from the canon

The page layout was rebuilt from first principles against Few, Tufte, IBCS, Knaflic and Amazon's weekly business review. `references/visual.md` section 14 gives the reason for each choice. Where this section differs from the entries above (the bar under the header, cards 16px apart, six spacing tokens, the 540px stacking width), this section is the current state.

- Reading path: only a small masthead comes before the verdict. The contents row and the role chips moved from under the header to under the decision (the reader's bar), where the evidence they filter starts. `fill.py` builds the bar in place of the body's `nav.jump`: contents first, with a first link back to the verdict, then the chips; the display button is back in the masthead.
- One flat surface instead of cards on a grey page. An ink rule opens a section, a mid-grey rule a group, a hairline a unit. The decision panel is the only filled block, and the key numbers are one ruled row of three columns.
- Metric cards are rows: name, state and number in a stub on the left, the reading and its chart on the right (about 680px instead of 276px). `fill.py` puts the reading above the chart whatever order the body used.
- Type: the verdict line is the largest text (32px), key numbers are 30px and section claims 22px. Small names are 12px uppercase in Latin scripts. Digits have one width wherever numbers are compared, and tables are as wide as their content instead of the page.
- Color: badges are filled only for `warn` and `bad` and on the verdict; `good` and `hold` are an outline with the shape and the word. Funnel bars are grey and only the step that loses the most takes the series color.
- Evidence on hover: every `title` and SVG `<title>` in the body opens at once in the page's own tooltip, on tap too. Cells tint under the pointer and inline values get a dotted underline, so a reader sees what has evidence behind it.
- Narrow cards and phones: row charts stack below 620px of their own width with the row name on its own line, so a row name no longer wraps word by word. The scorecard becomes one block per key result below 760px, with the period names beside the values (`data-label` on its cells). Fact lists stack on phones.
- Print: units, figures and table rows are not split, headings stay with what follows, the decision panel gets a rule, and the scorecard prints stacked on a portrait page.
- `scripts/check` estimates the first screen from the new sizes, with a line-fill allowance per script (Latin, Korean, Japanese). On the twelve reports built with it, the estimate is within one line of the browser. `__reportCheck()` counts the padding of a flat unit as its gap, leaves sideways-scrolling rows and query boxes out of `wide`, and marks the section a jump lands on.
- From a survey of published chart and page forms (NHS "Making Data Count", ONS, IBCS 2.0, experiment tools): any chart takes `"source"`, the third line of a fixed frame of claim, measurement and source; inside an objective the scorecard puts rows below the floor first; `interval` ranks compared segments by value (`"sort": false` keeps the order); `delta` draws a difference whose interval includes 0 with a grey dot. `references/visual.md` section 14 lists what was taken and what was not.
- Also: a seventh spacing token (`--space-7`, 56px between sections), the locale key `fill.jump_label` in all six languages, and blocks of the "what is judged" section always shown under a role filter.

### A reading for every chart, a menu by question, and calls that wait for data

A prototype built from a live dashboard had the charts and the menu; the report had the analysis, the verdict and the actions. This change joins them: the charts and the menu come in, and no chart stands without its reading. Where this section differs from the entries above (the palette, weights of 650 and 700, the scorecard's "routine variation" words, conditions right after the context section, the scorecard inside the metrics section), this section is the current state.

- Four questions order the evidence: where are we, why, what to do, can we trust it. A section says its question with `data-q` (the id decides otherwise), `fill.py` groups the contents by them and gives each link the state of its section, and `scripts/check` warns when the page order disagrees. At 1400px and wider the contents are a rail beside the text column; once the first screen is out of view the rail shows the verdict above the menu. Below that width the contents stay a row of the reader's bar.
- Every section of the first three questions carries a reading strip (`dl.sowhat`) under its claim and before its charts: what we see, so what (a state and a certainty), now what. `data-next="N"` reuses next action N of the decision panel, so an action is written once. The checker fails a section without a strip, a judgment without a state, a certainty or a sentence, and an action without an owner and a date.
- New chart kinds, one per menu item: `signals` (small process behaviour charts on one baseline window and one judged window, worst first), `pace` (the pace needed to reach a dated target), `cohort` (a cohort table with a call per cohort), `campaigns` (a call per campaign set by rule), `tree` (a north star as a chain of inputs on one cohort, with each input's share of the change), `portfolio` (experiments with their empty cells and the sample each needs) and `switch` (tabs over charts drawn in advance, for a level such as all or one campaign).
- One signal rule for the whole report: `stats.py xmr --baseline N --judge M` builds limits from the baseline window and judges the last points; `scorecard` and `signals` both use it and the checker fails a report where one metric reads two ways. The words follow NHS Making Data Count: common cause variation, special cause of improvement or concern, and, for a stable process with a target, its assurance. A count that spend buys (`"neutral": true`, `--neutral`) is an increase or a decrease and is not counted as an improvement.
- Calls that wait for data (`references/stats-checklist.md` section 14): under 8 points `pace` gives no trend and no target-reach call (`stats.py pace`); a rate on fewer than 30 is a hollow dot left out of lines, scales and limits and gets no state; a change with another within 7 days cannot be marked as worked or made worse, and shows its before and after counts instead; without spend `campaigns` makes no scale-up or cut call, and without a cohort of a campaign's own sign-ups its reuse cell stays empty with the reason. A verdict marked `data-call="scale"` or `"cut"` fails the check unless every campaign has spend.
- A metric dictionary (`data-metrics` in the conditions) defines each metric once. Charts and metric cards point at it with `"metric"` and `data-metric`; a second name, floor or target, or a second value for the same metric and period, stops the build and fails the check.
- `line_ci`: a line across a period without usable data is dashed; each period's column is its hover and keyboard target, and the tooltip says where the interval sits against each baseline. It and `pace` use the width of a metric row. `funnel` marks a step counted in another unit than the step before it. Any chart takes `"synthetic": true` and then says on its first line that its numbers are made up.
- Step 0 looks for three sources by name: ad spend per campaign, sign-ups by source per user, and at least 8 periods of history. `references/sources.md` lists what to pull from each, its limits, and what the report may not conclude without it.
- Color: the page is achromatic with one blue. Categories add teal and violet only; the fourth and fifth slices are greys for "the rest". Status colors are reserved for states. Type: Pretendard first in the font stack when the reader has it (nothing is downloaded or embedded), and three weights, 400, 500 and 600. A unit made of Latin letters now takes a space after its number in every chart ("2,400 devices").
- The event log is named "Changes and effects" and can sit in a section the author writes around the event block, with its claim and reading strip.
- Examples: all ten were rebuilt. The weekly OKR review shows the whole menu, with a campaign table as received (every call on hold) next to one filled with values marked synthetic. `scripts/selftest.py` has 57 more cases for the rules above.

### Signals that can be read, drop-off points and segments

Where this section differs from the entries above (the small signal grid, "Funnel as a trapezoid or a flow diagram: No", the funnel named as the only form), this section is the current state.

- `signals` is drawn to be read, not glanced at. A judged special cause (concern or improvement) takes a row of its own with a 200px plot, a change in volume sits two to a row at 160px, and metrics inside their limits fold under one line when any signal is shown (`"fold": false` keeps them open). The upper limit, the center, the lower limit and the latest value are written beside each plot at their own height, in 12px text. On a phone every plot keeps its height in one column.
- `funnel` takes `"forms": ["trapezoid", "flow"]` (or `true`): a view switch over the same steps. Bars stay first, so they show without scripts and in print. The trapezoid's edges are the counts over the largest count, with no minimum width. The flow draws the people who go on as a band and the people who do not as a short stream that bends down to one depth and closes in a flat end as wide as its count, on one even scale. In both, the series color is the actual count and red is only the biggest loss; a change of the unit of count is one dashed line with one mark, and the loss across it is a count, not a share.
- `step_change`: each step's conversion against the previous period as a dumbbell. A step is colored only when the interval of the difference, widened for the steps compared, excludes 0. A step counted in another unit than the one before it is left out and named, and under 30 on either side there is no call.
- `leavers`: the last state of the people who left (used normally, never used, ran out, failed), as one 100% bar and a row per state with its interval. The note follows from the largest state and says that a state at leaving is not a cause. Under 30 leavers there are no shares.
- `funnel_small`: one small funnel per segment on one scale; segments under 100 at the first step are left out by name. `step_table`: segment by step, with ▲ or ▼ only where the cell's 95% interval, widened for its column, is clear of the average of all segments, counts only under 30, and no mark on a step that changes its unit. `opportunity`: how many more would reach the outcome if one step converted like its best segment, with later steps held, labelled on the chart as simple arithmetic and an upper bound; a best segment needs 100 at the step, 25 events and an interval clear of the average. `stage_mix` takes steps with their own units.
- One table for several charts: `<script type="application/json" data-set="name">` holds it and a spec says `"from": "name"`. An empty `<h3 data-claim></h3>` takes the claim its chart computed from the numbers, and `scripts/check` fails a computed title edited by hand, a funnel whose first panel is not the bars, a trapezoid wider than its count, a step or a cell marked without a clear interval or on fewer than 30, an opportunity without its simple-arithmetic line, and a signal plot under 160px or without its values.
- "Why" is laid out as two groups: where people leave (`#funnel`, `#usage`) and the same question per segment (`#breakdown`, `#segments`). Roles: product and UX read `#usage`; marketing, product and data read `#breakdown`. `references/visual.md` sections 5, 6, 14 and 15 and `references/stats-checklist.md` section 14 hold the rules.
- `pace` puts the name of the target date on a row of its own when it would run into the name of the latest period on a phone.
- The weekly OKR example shows all of it on synthetic data, in Korean and English. `scripts/selftest.py` has 54 more cases (381 in all), one or more per new chart that break it and expect the failure.

### Charts over time: an axis to read, a column to hover, a key for every mark

Where this section differs from the entries above (bars without grid or ticks, a 100 by 20px scorecard trend, a judged window shaded to the right edge), this section is the current state. The rules are in `references/visual.md` section 5, "Charts over time".

- Value axis: `bars` with more than four periods, `line_ci`, the daily line, `signals` and `pace` draw three to five round gridlines and number them in a gutter on the left (`charts.y_ticks`). An axis that does not start at zero says so under the chart. The daily line also ticks its months, and plots are taller: 128px for `line_ci`, 132px for `pace`, 136px for the daily line.
- Hover column: every period is one column over the full height of the plot instead of a 9px dot. Its text puts the period, the value with k/n, the interval or limits, the baseline and the event on separate lines, and the page tooltip shows them as a small card. A period without a value has a column too. A chart is one Tab stop and the arrow keys walk its periods: the weekly OKR example has 114 columns and 14 Tab stops.
- `scorecard` trend: 132 by 36px, the band follows each period's own limits, and each period says its name, its value with k/n and whether it sits inside its limits. It used to list the values in one line.
- `pace`: the target and the forecast are named at their own height on the right, an empty period is bridged by a dotted line that the key names, the forecast bar is named as the 95% interval of the forecast, and the periods still to come say what the dashed path asks of them.
- `signals`: the key sits once above the grid with a swatch per mark, the limit band runs to both edges of the plot, the judged window covers the judged periods only, and period names sit under their own columns. `scripts/selftest.py` has 21 more cases (403 in all).
- `stats.py pace` keeps empty periods on the time axis. The trend is fitted on the real period numbers, so a gap no longer pulls later points closer or shortens the run to the target date; the pace needed counts the periods from the latest value to the target date. Write `-` for an empty period on the command line.

### Industry-standard names

Where this section differs from the entries above, this section is the current state.

- The four menu groups take reporting names in all six languages: Performance, Diagnosis, Recommendations, Methodology and caveats (ko 성과 현황, 원인 진단, 권고 조치, 방법론과 한계). Section titles follow: Background, Scorecard, Variation signals, Pacing to target, Change log and impact, Metric definitions, Caveats, Data gaps and follow-up tests, References. The decision panel is "Decision and action items". The labels live in `locales/<code>/strings.json` (`sk`); the examples, the skeleton, template comments, checker messages, `selftest.py` and the docs use the same names.
- A terminology pass replaced casual or invented wording in every example body and in the page, chart and role strings of all six languages: cost framing instead of "cheap", "drop off" instead of "leak", "D7 retention" instead of "7-day reuse rate", "MDE" instead of "smallest difference it can catch", noun headings instead of question subtitles. Glossary avoid words left the strings (ko 귀속, fr groupe témoin, ja 帰属 and 転換率, pt-BR Limite prático). Numbers, macros and chart values are unchanged.
- A second, exhaustive pass read every visible string of the example reports (body, headings, badges, tags, chart labels, row names, notes) and every user-visible string in the six `strings.json` files, and replaced the casual phrasings the first pass missed with practitioner terms as noun phrases: "Decision threshold" instead of "What would change the decision", "Observation, Implication, Action" instead of "What we see, So what, Now what", ko 분석 관점 5개 instead of 관점 다섯, 급등 지표 검증 필요 instead of 급등은 먼저 의심. `references/writing.md` section 13 now states the rule for headings, objective titles, badges and tags.

### Checks

- `scripts/check` checks role tags and period tabs. `scripts/selftest.py` covers chips, the bar, periods, and the new charts.
- Step 8 adds an independent review. `scripts/review.py brief` gives a second analyst the verdict, reasons, threshold, key numbers, conditions and data table, but not the traps or the metric readings, so it finds its own alternative explanations. The reviewer follows `references/review.md`: recount, decision rule, up to five alternative explanations, the strongest case for the opposite verdict. `review.py done` passes only when every finding is fixed or rebutted with evidence. The ledger records the report after the review.
- `scripts/ledger.py` keeps one decision ledger for every project that uses the skill (in the per-user data folder of the OS: `%APPDATA%` on Windows, `~/Library/Application Support` on macOS, `$XDG_DATA_HOME` or `~/.local/share` on Linux; one append-only file per project with a name valid on every OS; `$MDR_HOME` or `--home` moves it). The project comes from the report folder's git remote, read from `.git/config`, or from a name given once with `--project`, which sticks to that folder. Each built report is recorded with its verdict, threshold and review date; later reports list decisions past review (`due`, `due --all`), record what really happened, and take that project's A/B success rate from its own outcomes. `projects` shows every project at a glance, `rename` fixes a name, and `import` moves an old per-folder ledger in.
- `stats.py fpr` gives the false positive risk of a significant win from the team's past success rate, or the published range marked assumed (X61). A risk of 20% or more, or a surprising lift, caps an A/B verdict at `warn` until a rerun or holdout. Step 1 now records whether the decision rule was set before the data; a rule set after it counts as assumed.
- `__reportCheck()` also reports headings hidden under the sticky bar after a jump, dead links, bar rows that overflow without scrolling, and items the keyboard cannot reach.
- New principles cover time-series decomposition, same-period baselines, moving averages, and revenue growth accounting (data), contribution margin, sensitivity analysis, payback period, and refund liabilities (strategy), and color systems, mode errors, and faceted filters (UI).

### Read, explain, test: the diagnosis ladder

- A metric card that is `warn`, `bad` or `hold` now carries a three-tier ladder (`div.diag`): the healthy shape of its chart and the call, two or three rival cause hypotheses with evidence for and against, a confidence and the data that tells them apart, and one test of the leading hypothesis with a pre-registered prediction, a rejection criterion and what is learned if it is rejected. Funnel and segment cards may carry one too (P08, P09, P16, P17, X30, P49, D45, T07).
- `fill.py` renders it with the labels of the report language (all six locales), numbers the hypotheses H1 to H3, marks the one under test and links the test to its next action. Evidence folds; the call, the claims and the test stay open. Macros work inside every field, and a rebuild leaves a rendered ladder alone. `fill.py --skeleton` shows a commented example.
- `scripts/check` fails a card that needs a ladder and has none, a ladder without the healthy pattern or the current state, fewer than two hypotheses, a hypothesis without evidence either way, and anything but one test whose hypothesis, date, prediction, rejection criterion and lesson are all there. It warns on a prediction without a number and on a test dated before the report. `selftest.py` breaks each rule and runs a render and a ledger case.
- `ledger.py add` keeps every test with its hypothesis, prediction, rejection criterion and date. `due` lists tests past their date, and `ledger.py hyp <id> --result supported|refuted|unclear` grades one; the next report shows the grade in the same card (`div.dg-prev`).
- Every example report was rewritten with ladders on its cards that are not good: the A/B test, the weekly OKR review (with its funnel, and the step "saved 2 notes" named as the activation event) and the one-year store report in all six languages.

### Sources

- The knowledge files hold 409 principles. Every source is a paper, an official doc or standard, or a free public post, with a URL or DOI, an access date, and short phrases you can find on that page. Books are not used.
- Principles whose only support was a book were moved to a public source when one backed the same claim, and dropped otherwise. Numbers are kept, so some are skipped.
- `scripts/verify_sources.py` checks the URL or DOI form, the access date, and the check phrases. It no longer reads a local database.
- New sources fill earlier gaps: geo experiment design (M45), six-page narrative memos (W65), dual axes (U75), tabular figures (U76) and rage clicks (U77). Other additions cover false positive risk (X61), the cumulative impact of winning experiments (X62), comparing significance across segments (X63), checking that a change shows up in its own metrics (X64), an experiment archive (D46), and six-month retention baselines by business type (V54). Smart Brevity stays a gap because the only public description is a product page.
