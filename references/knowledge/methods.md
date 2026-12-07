# Calculation methods and metric frameworks

Measurement frameworks and calculation items, each backed by a source.
Open this file when you set an interval, a sample size, a metric structure, a retention definition or a confidence word.
Sources are papers, official documents and standards, and free public articles; no books. Each source line gives the reference, URL and access date only, and the principle lines are summaries.

## Contents

| Group | Items |
|---|---|
| 1. Intervals and zero events | T01–T03 |
| 2. Sample size and power | T04–T05 |
| 3. Metric structure | T06–T08 |
| 4. Retention and growth accounting | T10–T14 |
| 5. Measurement frameworks and confidence | T15–T21 |

## 1. Intervals and zero events

### T01. Rule of three: with zero events, the 95% upper bound is 3/n
- Principle: The rule of three estimates the upper limit of the 95% confidence interval for a true rate as 3/n when none of n subjects had the event (for n above 30). Do not read zero events as "zero risk"; keep this upper bound in mind.
- In the report: A metric with zero events does not stop at 0%; write the upper bound with `{{rule3 n}}`. State "rule of three, one-sided 95% upper bound" in the measurement conditions.
- Source: Eypasch, E., Lefering, R., Kum, C. K., Troidl, H., "Probability of adverse events that have not yet occurred: a statistical reminder" (1995), BMJ 311(7005), 619-620, DOI 10.1136/bmj.311.7005.619, https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668/ (accessed 2026-12-05) <!-- check: maximum risk = 3/n | complication rates of zero | upper limit of the 95% confidence interval -->

### T02. Wilson interval: a rate interval found by inverting the test for a proportion
- Principle: The Wilson score interval gets both ends of the interval by inverting the hypothesis test for a proportion. Wilson introduced it in 1927, and Brown, Cai and DasGupta (2001) and Agresti and Coull (1998) recommend it.
- In the report: Write the 95% interval of a single rate with `{{ci k/n}}` and `{{rci k/n unit}}`; these macros use the Wilson interval. Cite this reference in one line in the evidence section.
- Source: NIST/SEMATECH, "e-Handbook of Statistical Methods 7.2.4.1: Confidence intervals", https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm (accessed 2026-12-05) <!-- check: introduced by Wilson (1927) | recommended by Brown, Cai and DasGupta (2001) | based on inverting the hypothesis test -->

### T03. Newcombe interval: judge a difference of two rates by the interval of the difference, not by overlapping intervals
- Principle: The Newcombe interval is an interval for the difference between two independent proportions. It is built from the Wilson score limits of each proportion; Newcombe (1998) compared eleven methods and recommended this modified Wilson score method.
- In the report: Write a period-over-period or A/B difference with `{{dci a/n>b/m}}`. Judge by where this interval falls relative to 0 and the practical threshold, not by whether the per-group intervals overlap.
- Source: NCSS, "Confidence Intervals for the Difference Between Two Proportions (PASS documentation)", https://www.ncss.com/wp-content/themes/ncss/pdf/Procedures/PASS/Confidence_Intervals_for_the_Difference_Between_Two_Proportions.pdf (accessed 2026-12-05) <!-- check: conducted a comparative evaluation of eleven confidence interval methods | He recommended that the modified Wilson score method be used | Score as Modified by Newcombe -->

## 2. Sample size and power

### T04. Sample size for two rates: get the per-group count from the baseline rate and the change to detect
- Principle: Whether two proportions are equal can be tested with a z test under the normal approximation. The required sample depends on the variance of the metric and the change you want to detect; at 5% significance and 80% power, n per group is about 16σ² / Δ² (for a rate, σ² = p(1 − p)).
- In the report: When the report recommends an experiment, compute the per-group count and the run time with `stats.py size` first and put them in the done criteria of the next action. State next to each number whether it is per group or total.
- Source: NIST/SEMATECH, "e-Handbook of Statistical Methods 7.3.3: How can we determine whether two processes produce the same proportion of defectives?", https://itl.nist.gov/div898/handbook/prc/section3/prc33.htm (accessed 2026-12-05) <!-- check: Normal Approximation to Binomial | The hypothesis of equal proportions can be tested using -->
- Source: Kohavi, R., Longbotham, R., Sommerfield, D., Henne, R. M., "Controlled experiments on the web: survey and practical guide" (2009), DOI 10.1007/s10618-008-0114-1, https://ai.stanford.edu/~ronnyk/2009controlledExperimentsOnTheWebSurvey.pdf (accessed 2026-12-05) <!-- check: the desired confidence level is 95% and the desired power is 80% | the amount of change you want to detect -->

### T05. Power and sensitivity: a sample is sized for a chosen amount of change
- Principle: Statistical power is the probability that the test finds a difference statistically significant when a real difference exists, and it is commonly set around 80-95%. The sample size formula is driven by the sensitivity, "the amount of change you want to detect", so a given sample corresponds to a given detectable amount of change.
- In the report: When the interval of the difference includes 0, use `stats.py mde` to compute the change the current sample was able to detect (the script calls it MDE) and write "this sample was sized to detect changes of X pp or more". The verdict is "hold" or "extend the experiment".
- Source: Kohavi, R., Longbotham, R., Sommerfield, D., Henne, R. M., "Controlled experiments on the web: survey and practical guide" (2009), DOI 10.1007/s10618-008-0114-1, https://ai.stanford.edu/~ronnyk/2009controlledExperimentsOnTheWebSurvey.pdf (accessed 2026-12-05) <!-- check: the power is the probability of determining that the difference is statistically significant | Commonly desired to be around 80–95% -->

## 3. Metric structure

### T06. North Star Metric: pick one metric that captures the value customers get
- Principle: A North Star Metric is the single metric that best captures the value customers get from the product. A good one aligns with customer value, represents the product strategy and is a leading indicator of success.
- In the report: State in the measurement conditions whether the "one metric to watch first" used for the verdict is the North Star Metric or a stage-specific metric (OMTM). If the team has no North Star Metric, record it as a gap.
- Source: Amplitude, "Every Product Needs a North Star Metric: Here’s How to Find Yours" (2024), https://amplitude.com/blog/product-north-star-metric (accessed 2026-12-05) <!-- check: based on a single metric | best captures the value customers derive from your product | is a leading indicator of success -->

### T07. Input metrics: the metrics a team can directly influence drive the North Star
- Principle: A good North Star Metric is by design not immediately actionable, so teams need to agree on a set of North Star Inputs they can actually move for the framework to work.
- In the report: When labeling each metric's role, separate outputs (goals) from inputs (driver metrics). Aim the next action at an input metric and state the expected effect on the output metric.
- Source: Amplitude: John Cutler, "Defining Your North Star Inputs & Flywheels (webinar page)", https://amplitude.com/resources/north-star-inputs-flywheels (accessed 2026-12-05) <!-- check: a good North Star Metric is not immediately actionable | align on a set of key North Star Inputs -->

### T08. Metric tree: split a top metric into products and sums to see which branch moved
- Principle: A metric tree is a decision framework that maps the relationships between metrics and shows the flow from inputs to outputs. Following how a change in a lower metric reaches the metric above it lets you check the effect of a decision.
- In the report: When a goal metric moves, first split it into branches (visitors, conversion rate, return rate) and state which branch moved. If branch numbers are missing, record it as a gap.
- Source: Mixpanel, "Metric Tree (documentation)", https://docs.mixpanel.com/docs/metric_tree (accessed 2026-12-05) <!-- check: represent relationships between metrics | show the flow between inputs and outputs -->

## 4. Retention and growth accounting

### T10. Retention curve: a cohort curve that flattens instead of falling to 0 is a PMF signal for that group
- Principle: A retention curve plots the share of a cohort that returns to the product or a core feature over time. A curve that flattens shows that some share of users found value and keeps coming back, and the higher it flattens, the healthier the product. Brian Balfour reads such flattening as a sign of product-market fit (PMF) for some market or audience.
- In the report: Draw retention metrics as per-cohort curves and use whether the curve flattens, and at what level, as evidence for the verdict. With only two or three cohorts, do not assert flattening; mark it "suspected".
- Source: Sequoia Capital, "What Is Retention?" (n.d.), https://articles.sequoiacap.com/retention (accessed 2026-12-06) <!-- check: Flattening curves | The higher the level at which -->
- Source: Rachitsky, L., "How to know if you've got product-market fit (Lenny's Newsletter, quoting Brian Balfour)" (2020), https://www.lennysnewsletter.com/p/how-to-know-if-youve-got-productmarket (accessed 2026-12-05) <!-- check: create a retention curve | If it flattens off at some point | for some market or audience -->

### T11. PMF survey: check whether "very disappointed" answers pass 40%
- Principle: Sean Ellis defines product-market fit as at least 40% of active users saying they would be "very disappointed" if they could no longer use the product. His rule of thumb comes from comparing about a hundred startups: companies with that share under 40% tended to struggle to grow, and companies above it tended to have strong traction.
- In the report: Use it only as a secondary signal next to behavioral metrics (retention). State the number of respondents and who they are (active users or not), and write the 40% as `{{ref benchmark 40%}}`.
- Source: Sean Ellis, "When Should a Startup Start Charging?" (2009), https://www.startup-marketing.com/when-should-a-startup-start-charging/ (accessed 2026-12-06) <!-- check: at least 40% of your active users saying they would be | very disappointed -->
- Source: First Round Review, "How to Measure Product Market Fit: Tips & Metrics to Master", https://review.firstround.com/how-to-measure-product-market-fit/ (accessed 2026-12-05) <!-- check: very disappointed | the magic number is 40% | After benchmarking a hundred startups -->

### T12. Retention definitions: tell apart N-day, on-or-after and bracket retention
- Principle: N-day retention (Return On) is the share that came back on exactly that day after the starting event, and unbounded retention (Return On or After) is the share that came back on that day or any day after. Bracket retention (Return On (Custom)) is measured separately for each bracket you define.
- In the report: For a value like D7 retention, state in the measurement conditions which definition it uses, the starting event (signup, first use) and the return event. Do not compare two retention figures with different definitions in one table.
- Source: Amplitude, "Interpret your retention analysis (documentation)", https://amplitude.com/docs/analytics/charts/retention-analysis/retention-analysis-interpret (accessed 2026-12-05) <!-- check: Return On or After | only on a specific day after they performed your starting event | create custom brackets -->

### T13. Growth accounting and quick ratio: split active users into new, retained, resurrected and churned
- Principle: Growth accounting splits a month's active users into new, retained and resurrected, and last month's active users into retained and churned. The quick ratio is (new + resurrected) / churned, and it must be above 1 for the user base to grow.
- In the report: Before a verdict that active users grew, show new, resurrected and churned separately. If most of the growth is new users, read the active metric as an acquisition metric, and compare the quick ratio with 1.
- Source: Hsu, J., "Diligence at Social Capital Part 1: Accounting for User Growth (The Startup, Medium)" (2015), https://medium.com/swlh/diligence-at-social-capital-part-1-accounting-for-user-growth-4a8a449fddfc (accessed 2026-12-05) <!-- check: Quick Ratio = (new + resurrected)/churned | otherwise churn is overwhelming growth | mutually exclusive and completely exhaustive -->

### T14. DAU/MAU and L28: look at the distribution of active days in a month, not one number
- Principle: DAU/MAU (stickiness) fits products meant for daily use, so it undervalues products used now and then (travel, shopping). The power user curve (L28, L30) is a histogram of users by the number of days they were active in a month, and it shows the spread that one number hides.
- In the report: State the product's natural usage cycle first; if the cycle is weekly or longer, use WAU or the L28 distribution instead of DAU/MAU. If DAU/MAU is used, state whether both terms cover the same period.
- Source: Chen, A., "DAU/MAU is an important metric to measure engagement, but here's where it fails", https://andrewchen.com/dau-mau-is-an-important-metric-but-heres-where-it-fails/ (accessed 2026-12-05) <!-- check: Not everything has to be daily use to be valuable | DAU/MAU isn't the right metric there | business travel -->
- Source: Jin, L., Chen, A., "The Power User Curve: The best way to understand your most engaged users (a16z)" (2018), https://a16z.com/the-power-user-curve-the-best-way-to-understand-your-most-engaged-users/ (accessed 2026-12-05) <!-- check: total number of days they were active in a month | also commonly called the activity histogram -->

## 5. Measurement frameworks and confidence

### T15. HEART: choose user experience metrics in the order goals, signals, metrics
- Principle: HEART has five categories: Happiness, Engagement, Adoption, Retention and Task success. Set the goals of the product or feature first, find the signals that would show success, then turn them into metrics (Goals, Signals, Metrics).
- In the report: When looking for empty categories in step 3, place the metrics in the five HEART slots. Happiness and Task success are often empty; record empty slots in the "Gaps and next experiments" section.
- Source: Rodden, K., Hutchinson, H., Fu, X., "Measuring the user experience on a large scale: user-centered metrics for web applications" (2010), CHI 2010, DOI 10.1145/1753326.1753687, https://research.google.com/pubs/archive/36299.pdf (accessed 2026-12-05) <!-- check: Happiness, Engagement, Adoption, Retention, and Task success | GOALS – SIGNALS – METRICS | identifying signals that indicate success -->

### T17. Confidence words: state confidence from evidence and agreement, and likelihood as numbers, separately
- Principle: The IPCC guidance rates confidence by the type, amount, quality and consistency of evidence and the degree of agreement, using five qualifiers: very low, low, medium, high and very high. When a probability can be given, likelihood terms carry numeric ranges (very likely 90-100%, likely 66-100%, about as likely as not 33-66%).
- In the report: Rate the confidence of interpretation traps (confirmed, suspected, possible) by the type of evidence, and attach a numeric meaning to words like "likely". Do not put a confidence level and a probability in the same sentence.
- Source: Mastrandrea, M. D. et al., "Guidance Note for Lead Authors of the IPCC Fifth Assessment Report on Consistent Treatment of Uncertainties" (2010), IPCC, https://www.ipcc.ch/site/assets/uploads/2018/05/uncertainty-guidance-note.pdf (accessed 2026-12-05) <!-- check: A level of confidence is expressed using five qualifiers | Very likely 90-100% probability | About as likely as not 33 to 66% probability -->

### T18. RICE: order the next experiments by reach, impact, confidence and effort
- Principle: RICE scores ideas on four factors: reach, impact, confidence and effort. Confidence is a separate factor to curb enthusiasm for exciting ideas that lack evidence.
- In the report: When there are several next actions or experiments, order them with RICE and mark reach and impact values as "assumption" when they are estimates. Use the score only for ordering, not as evidence for the verdict.
- Source: McBride, S., "RICE: Simple prioritization for product managers (Intercom)" (2018), https://www.intercom.com/blog/rice-simple-prioritization-for-product-managers/ (accessed 2026-12-05) <!-- check: reach, impact, confidence and effort | To curb enthusiasm for exciting but ill-defined ideas -->

### T20. SUS: a ten-item survey that scores usability from 0 to 100
- Principle: The SUS (System Usability Scale) is a ten-item survey created by John Brooke in 1986. Odd-numbered items ask about positive aspects and even-numbered items about negative ones; the item scores are summed and multiplied by 2.5 to give a score out of 100. The average for websites was about 68.
- In the report: When the Happiness slot is empty, the next action can propose a SUS survey. A SUS score is not a percentage, so do not add %.
- Source: Bentley University User Experience Center, "What Every Client Should Know About SUS Scores", https://www.bentley.edu/centers/user-experience-center/what-every-client-should-know-about-sus-scores (accessed 2026-12-05) <!-- check: originally created in 1986 by John Brooke | The odd-numbered questions ask about the positive aspects | to make the scale out of 100 | a score of 68 -->

### T21. NPS: the share scoring 9-10 minus the share scoring 0-6 on a 0-10 recommendation question
- Principle: The NPS (Net Promoter Score) asks how likely someone is to recommend the company to a friend or colleague on a 0-10 scale. It is the share of promoters (9 or 10) minus the share of detractors (0 to 6). Scores of 7 or 8 are passives, satisfied for now.
- In the report: NPS is a difference of two shares, so it moves a lot when responses are few. Report the number of responses and the counts of promoters and detractors, and do not use NPS alone as evidence of growth.
- Source: Bain & Company, "Measuring Your Net Promoter Score", https://www.netpromotersystem.com/about/measuring-your-net-promoter-score/ (accessed 2026-12-05) <!-- check: score the answers on a zero-to-ten scale | promoters (those who scored 9 or 10) | detractors (those who scored 0 to 6) | passively satisfied -->
