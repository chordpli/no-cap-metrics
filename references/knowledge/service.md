# Service knowledge

How to define and read the health metrics of online services (app and web products), with baseline numbers.
Sources are papers, official documents and standards, and free public articles; no books. Each item names its source.
Read this when you interpret or benchmark activity, retention, churn, conversion, notification, speed, satisfaction or LTV (customer lifetime value) numbers.

## Contents

| Group | Items |
|---|---|
| 1. Activity and stickiness | V02–V08 |
| 2. Retention and cohorts | V09–V15, V54 |
| 3. Churn definition and prediction | V16–V22 |
| 4. Conversion and signup funnel | V24–V29, V55 |
| 5. Habits, notifications, speed | V30–V37 |
| 6. Satisfaction and service quality | V38–V45 |
| 7. LTV and baselines by business model | V46–V53 |

## 1. Activity and stickiness

### V02. Stickiness: divide DAU by MAU to see how often users come back
- Principle: Stickiness is the ratio of DAU (daily active users) to MAU (monthly active users), read as a measure of engagement. Andrew Chen notes that apps above 20% are usually called good and those at 50% or more world class. He also warns that the ratio undervalues products used now and then but worth a lot each time, such as rides or travel.
- In the report: When DAU and MAU are both given, compute stickiness and put it on the metric card. Compare it first with the same service's earlier periods. Show the 20% and 50% benchmarks only for a product meant for daily use, and label them as common benchmarks, not a standard.
- Source: Andrew Chen, "DAU/MAU is an important metric to measure engagement, but here's where it fails" (n.d.), https://andrewchen.com/dau-mau-is-an-important-metric-but-heres-where-it-fails/ (accessed 2026-12-06) <!-- check: ratio of your daily active users over your monthly active users | Usually apps over 20% are said to be good | Not everything has to be daily use to be valuable -->

### V03. The 30/10/10 ratio: check whether 30% of registered users are monthly users and 10% are daily users
- Principle: A rule of thumb says 30% of registered users (downloads, for mobile apps) use the service monthly, 10% use it daily, and peak concurrent users of a real-time service are 10% of daily users. It held within a few percentage points across social web and apps, games and music services, and companies can push these ratios up with notification emails and mobile notifications.
- In the report: When registered users, MAU and DAU are given, compute both ratios and show them next to the 30% and 10% benchmarks. State in the evidence column that the benchmarks are a rule of thumb from many services, and check whether notification sends rose in the same period.
- Source: Fred Wilson, "30/10/10" (2011), https://avc.com/2011/07/301010/ (accessed 2026-12-05) <!-- check: I call this ratio 30/10/10 | within a few percentage points | Companies can change these metrics in their favor -->

### V04. Usage frequency: look at whether users came back and how often
- Principle: The active user count alone hides depth of engagement, so also look at the distribution of users by the number of days they were active in a month (the Power User Curve, L30). For products used weekly, such as work tools, the curve is plotted on a 7-day window (L7).
- In the report: Split active users by visit count in the period and compute the share of occasional and frequent users separately. If the active count is flat but the frequent group shrank, list it as a caveat.
- Source: Li Jin, Andrew Chen (a16z), "The Power User Curve: The best way to understand your most engaged users" (2018), https://a16z.com/the-power-user-curve-the-best-way-to-understand-your-most-engaged-users/ (accessed 2026-12-05) <!-- check: total number of days they were active in a month | Some products should be analyzed in a 7-day timeframe -->

### V06. Engagement baseline: if the service is not used daily, set the bar on weekly or monthly use
- Principle: Daily-use measures such as DAU/MAU fit products people use every day, such as messaging and social. They do not fit products used rarely but with high value per use, such as travel, and many products are valuable without daily use.
- In the report: Before judging, write down the natural usage cycle of the service (daily, weekly, monthly). Check that the activity window matches that cycle; if it does not, show a recomputed value alongside.
- Quote: "Not everything has to be daily use to be valuable."
- Source: Andrew Chen, "DAU/MAU is an important metric to measure engagement, but here's where it fails" (2018), https://andrewchen.com/dau-mau-is-an-important-metric-but-heres-where-it-fails/ (accessed 2026-12-05) <!-- check: Not everything has to be daily use to be valuable | DAU/MAU isn't the right metric there -->

### V07. Activation metric and the aha moment: one early action predicts later engagement
- Principle: Many companies pin the aha moment (when a user first grasps the product's value) to a single early-action metric; Facebook used reaching 7 friends within 10 days of signup. Such numbers aim to give the team a goal it can remember and chase rather than precision, and they start from a correlation with retention, so causation needs a separate check.
- In the report: If no activation metric is defined, the next action is to split users by their first-week actions and compare later retention. If a gap shows, call it a correlation and add that an experiment that increases the action is needed to test causation.
- Source: Mode: Benn Stancil, "Facebook's “Aha” Moment Was Simpler Than You Think" (2015), https://mode.com/blog/facebook-aha-moment-simpler-than-you-think/ (accessed 2026-12-05) <!-- check: getting to 7 friends in 10 days | the instant a user understands the value of their product | correlation doesn't imply causation -->
- Source: Andrew Chen, "My Quora answer to: How do you find insights like Facebook’s “7 friends in 10 days” to grow your product faster?", https://andrewchen.com/my-quora-answer-to-how-do-you-find-insights-like-facebooks-7-friends-in-10-days-to-grow-your-product-faster/ (accessed 2026-12-05) <!-- check: 10 friends in 12 days | fire engines correlate with house fires -->

### V08. The Sean Ellis survey: check whether 40% or more would be very disappointed without the product
- Principle: The survey asks how users would feel if they could no longer use the product and measures the share who answer "very disappointed". Sean Ellis says a product above 40% has found product/market fit and one below it has not. First Round reports that he set the threshold after benchmarking about a hundred startups, where companies that struggled to grow were almost always under 40%.
- In the report: When survey answers are given, put the "very disappointed" share and the response count on a key number card and compare against the 40% threshold. Mark low confidence when responses are few, and check that the result points the same way as the retention numbers.
- Quote: "how would you feel if you could no longer use the product?"
- Source: Sean Ellis, interview by Venture Hacks, "Sean Ellis interview" (n.d.), https://venturehacks.com/sean-ellis-interview (accessed 2026-12-06) <!-- check: If you’re above 40% of the people saying they’d be very disappointed | if you’re less than that, you haven’t -->
- Source: First Round Review, "How to Measure Product Market Fit: Tips & Metrics to Master", https://review.firstround.com/how-to-measure-product-market-fit/ (accessed 2026-12-05) <!-- check: After benchmarking a hundred startups | the magic number is 40% | very disappointed -->

## 2. Retention and cohorts

### V09. Cohort retention: check whether last month's users are still here this month
- Principle: Cohort analysis follows a group of users who started in the same period (a day, a week, a month) and asks how many still use the product after 1, 3 and 6 months. Andreessen Horowitz uses it to judge how much people love a product before revenue exists, and wants two trends: each cohort's retention levels off, and newer cohorts do better than older ones. A Korean VC adds a reading of low retention: either the pain point was smaller than assumed or the solution does not solve it.
- In the report: Show retention as a table of signup cohorts (users who joined in the same period), and put the gap from the previous cohort in the change column. State whether each cohort's curve levels off. When retention is low, the next action names a check that separates "the problem is small" from "the solution does not work".
- Source: Andreessen Horowitz, "16 More Startup Metrics" (2015), https://a16z.com/16-more-startup-metrics/ (accessed 2026-12-06) <!-- check: Who’s still using your product after 1 month, 3 months, 6 months | gauge how much people really love your product | Newer cohorts performing progressively better than older cohorts -->
- Source: Kakao Ventures, "스타트업 지표, 투자자는 어떻게 볼까? [VC가 들려주는 지표 이야기]" (2025), https://www.kakao.vc/blog/vc-metrics-series-ep1-investor-perspective (accessed 2026-12-05) <!-- check: 코호트 리텐션 | 페인 포인트가 생각보다 크지 않았거나 | 소수라도 계속 방문한다면 -->

### V10. The average retention illusion: the overall average hides a worse recent cohort
- Principle: Andreessen Horowitz repeats cohort analysis for every new cohort and reads newer cohorts doing better than older ones as a sign the product is improving. A blended average hides this: in a Korean VC's example, early customers lift overall retention to 40% while the recent cohort sits at 25%. The VC's first step is to ask whether a recent product overhaul or new feature caused the drop.
- In the report: If only average retention is given, compute or request the recent cohort's value. When the two diverge, write the verdict line on the recent cohort and attach the product change log around the divergence to the evidence column.
- Source: Andreessen Horowitz, "16 More Startup Metrics" (2015), https://a16z.com/16-more-startup-metrics/ (accessed 2026-12-06) <!-- check: Repeat the analysis for every subsequent cohort | Newer cohorts performing progressively better than older cohorts -->
- Source: Kakao Ventures, "서비스 스타트업 핵심 지표 : VC가 보는 진짜 성장 신호는?" (2025), https://www.kakao.vc/blog/service-startup-key-metrics (accessed 2026-12-05) <!-- check: 초기 고객들이 평균을 끌어올리고 | 최근 코호트를 확인해 보니 -->
- Quote: "최근 코호트를 확인해 보니 25%예요"

### V11. Retention curve: read the drop in the first days apart from the slope after it
- Principle: In mobile app data, the average app lost 77% of its DAU within 3 days of install, 90% within 30 days and over 95% within 90 days. So the way to raise the retention curve lies in the first few days of use, above all the first visit.
- In the report: Draw retention as a curve by days since start, not as one point. Write the early drop and the later slope separately, and split the next actions by which part to fix.
- Source: Andrew Chen, "New data shows losing 80% of mobile users is normal, and why the best apps do better", https://andrewchen.com/new-data-shows-why-losing-80-of-your-mobile-users-is-normal-and-that-the-best-apps-do-much-better/ (accessed 2026-12-05) <!-- check: loses 77% of its DAUs within the first 3 days | Within 30 days, it's lost 90% of DAUs | target the first few days of usage -->

### V12. Day-N retention: the share of users still active N days later
- Principle: Day 14 retention is the share of users still active 14 days later. Duolingo measured experiment effects on Day-1, Day-7 and Day-14 retention side by side, and in an experiment that rewarded 7 more days in a row, Day-7 retention showed the largest gain, at 14%.
- In the report: When given a retention number, write next to it which day it refers to and what the denominator is. Check whether a change is relative or in percentage points and state the unit.
- Source: Duolingo: Anton Yu, "Improving the streak: Forming habits one lesson at a time" (2020), https://blog.duolingo.com/improving-the-streak/ (accessed 2026-12-05) <!-- check: Day 14 retention | still active 14 days later | relative changes -->
- Source: Duolingo: Kai Herng Loh, "How Streaks keep Duolingo learners committed to their language goals" (2017), https://making.duolingo.com/how-streaks-keep-duolingo-learners-committed-to-their-language-goals (accessed 2026-12-05) <!-- check: Day-1, Day-7 and Day-14 | greatest improvement at +14% -->

### V13. User state model: split DAU into new, current, reactivated and resurrected users
- Principle: Duolingo splits today's active users into new, current (also active in the past 7 days), reactivated (active in the past month but not the past 7 days) and resurrected (last active more than 30 days ago), and computes DAU as the sum of the four. Users not active today are split into at-risk weekly, at-risk monthly and dormant (inactive 30 days or more), so the seven states do not overlap.
- In the report: When DAU moves, break it into the four states and show in a table which state drove the change. Also give the dormant user count to show how much room there is for resurrection.
- Source: Duolingo: Erin Gustafson, Ph.D., "Meaningful metrics: How data sharpened the focus of product teams" (2023), https://blog.duolingo.com/growth-model-duolingo/ (accessed 2026-12-05) <!-- check: 7 mutually-exclusive user states | Resurrected users | Dormant Users -->
- Source: Duolingo: Erin Gustafson, Ph.D., "Meaningful metrics: How data sharpened the focus of product teams" (2023), https://blog.duolingo.com/growth-model-duolingo/ (accessed 2026-12-05) <!-- check: ResurrectedUsert | AtRiskWAUt -->
- Quote: "Resurrected users: learners active today, who were last active >30 days ago"

### V14. CURR (current user retention rate): once one state dominates DAU, a single average hides the variety inside it
- Principle: In Duolingo's simulations, raising CURR (Current User Retention Rate) had the largest impact on DAU. But CURR has a ceiling below 100%, and once current users made up 90% of DAU, one average could no longer show the variety of users inside it, so CURR became an increasingly imprecise measure.
- In the report: When one group is most of the total, do not judge on a single average; split it again by usage frequency or signup period. When retention is already high, do not set 100% as the target; estimate the remaining room separately.
- Source: Duolingo: Erin Gustafson, Ph.D., "Meaningful metrics: How data sharpened the focus of product teams" (2023), https://blog.duolingo.com/growth-model-duolingo/ (accessed 2026-12-05) <!-- check: ceiling for CURR | 90% of our DAU | increasingly imprecise measure -->
- Source: Duolingo: Erin Gustafson, Ph.D., "Meaningful metrics: How data sharpened the focus of product teams" (2023), https://blog.duolingo.com/growth-model-duolingo/ (accessed 2026-12-05) <!-- check: Current User Retention Rate (CURR) | largest impact on DAU -->

### V15. Compounding retention: small gains add up day after day
- Principle: Retention gains compound. In an example with 100,000 DAU, 80% retention and one in five users bringing a friend each day, raising retention to 81% adds 1,000 DAU on the first day and 1,072 a day after a week.
- In the report: State the effect of a retention fix as cumulative DAU after a few weeks, not only the first-day gain. Put the assumptions used (new user inflow rate, period) in the evidence column.
- Source: Duolingo: Sean Colombo, "How a sense of urgency leads to growth at Duolingo" (2023), https://blog.duolingo.com/growth-principles/ (accessed 2026-12-05) <!-- check: improve retention by 1% | 1,072 DAUs | 108,285 -->
- Source: Duolingo: Sean Colombo, "How a sense of urgency leads to growth at Duolingo" (2023), https://blog.duolingo.com/growth-principles/ (accessed 2026-12-05) <!-- check: compound growth effect | retention metrics -->

### V54. Six-month retention baselines by business type: compare with your own category, not one number
- Principle: Lenny Rachitsky and Casey Winters asked 20 growth practitioners what counts as good and great user retention six months after sign-up. The answers differ by business type: about 25% is good and 45% great for consumer social, 30% and 50% for consumer transactional, 40% and 70% for consumer SaaS, and 60% and 80% for SMB and mid-market SaaS. The authors note that the bar is high on purpose, set by people who built very large businesses, and that lower retention can be fine for a new product or a business with low acquisition cost.
- In the report: When a retention number needs a reference line, use the line for the product's own category and label it as a practitioner survey, not a measured industry average. Prefer the product's own earlier cohorts as the baseline; use this table only when there is no history.
- Source: Lenny Rachitsky, "What is good retention?" (2020), https://www.lennysnewsletter.com/p/what-is-good-retention-issue-29 (accessed 2026-12-07) <!-- check: Consumer social: ~25% is GOOD, ~45% is GREAT | Consumer SaaS: ~40% is GOOD, ~70% is GREAT | Why it may be OK for your retention to be low -->

## 3. Churn definition and prediction

### V16. Churn rate: customers lost in the period divided by customers at the start
- Principle: Churn has several definitions (customer, dollar, net dollar churn). Andreessen Horowitz reads monthly unit churn as customers lost in the month divided by the customer total of the prior month. For revenue it separates gross churn from net churn, because net churn nets upsells against losses and so understates them.
- In the report: When given a churn rate, write the numerator, denominator and period next to it. Check that the denominator is the customer count at the start of the period and that new customers who joined during the period are not mixed in. For revenue churn, state whether it is gross or net.
- Source: Andreessen Horowitz, "16 Startup Metrics" (2015), section 11, https://a16z.com/16-startup-metrics/ (accessed 2026-12-06) <!-- check: Monthly unit churn = lost customers/prior month total | varying definitions for how churn is measured -->

### V18. Churn distortion: new users hide churn
- Principle: In the growth accounting Andrew Chen describes on the a16z podcast, net monthly active users equal new users minus churned users plus resurrected users. If cohorts never level off, the product is a leaky bucket and must keep raising acquisition to hold its growth rate, so heavy new inflow can hide growing churn while the total still rises. Jonathan Hsu of Social Capital turns this into the quick ratio, (new + resurrected) / churned, which must be above 1 for the user base to grow.
- In the report: Even if total users rose, count inflow and churn separately and show them as two lines. When new, resurrected and churned counts are given, compute the quick ratio and compare it to 1.
- Source: Andreessen Horowitz (Andrew Chen, Jeff Jordan), "The Basics of Growth: Engagement & Retention" (podcast transcript, n.d.), https://a16z.com/podcast/a16z-podcast-the-basics-of-growth-engagement-retention/ (accessed 2026-12-06) <!-- check: net monthly active users equals all the new people that you’re acquiring | You have a leaky bucket -->
- Source: Jonathan Hsu, "Diligence at Social Capital Part 1: Accounting for User Growth" (2015), https://medium.com/swlh/diligence-at-social-capital-part-1-accounting-for-user-growth-4a8a449fddfc (accessed 2026-12-05) <!-- check: Quick Ratio = (new + resurrected)/churned | otherwise churn is overwhelming growth -->

### V20. Predicting new-user churn: first-week behavior separates churners
- Principle: In a Yahoo! Answers study, new users' first-week behavior gave a statistically significant signal for telling future churners from users who stay. The most informative signal was the number of answers posted: the more answers a user posted and the more gratitude (best answers, thumbs up) they received, the less likely they were to churn.
- In the report: When churn worsens, split users by the count of key actions in their first week and show the churn gap in a table. Propose the action with the largest gap as the metric to watch in the next actions.
- Source: Gideon Dror, Dan Pelleg, Oleg Rokhlenko et al., "Churn prediction in new users of Yahoo! answers" (2012), p.829, https://archives.iw3c2.org/www2012/proceedings/companion/p829.pdf (accessed 2026-12-05) <!-- check: first week of their activity | statistically significant signal -->
- Source: Gideon Dror, Dan Pelleg, Oleg Rokhlenko et al., "Churn prediction in new users of Yahoo! answers" (2012), https://archives.iw3c2.org/www2012/proceedings/companion/p829.pdf (accessed 2026-12-05) <!-- check: much less likely to churn | the less likely she is to churn -->

### V21. Evaluating churn models: churn is often rare, so use AUC and lift
- Principle: In service industries churn is often a rare event. Churn prediction models are better evaluated with AUC (a measure of classification performance that does not depend on a threshold) and lift (how much better the model picks churners than random selection).
- In the report: When given a churn model's results, do not judge on accuracy alone; write the overall churn rate and the lift beside it. If a model shows high accuracy on data with low churn, list it as a caveat.
- Source: Jonathan Burez, Dirk Van den Poel, "Handling class imbalance in customer churn prediction" (2008), DOI 10.1016/j.eswa.2008.05.027, Ghent University working paper 08/517, https://wps-feb.ugent.be/Papers/wp_08_517.pdf (accessed 2026-12-05) <!-- check: rare event in service industries | AUC and lift prove to be good evaluation metrics -->

### V22. Uplift modeling: target only customers who respond because you contacted them
- Principle: Uplift modeling estimates the conditional average treatment effect: how much contact (treatment) changes the outcome for customers like this one. Because no one is observed both treated and untreated, this effect cannot be learned like an ordinary prediction target, and some customers, called Sleeping Dogs, churn only when contacted. By their response, customers fall into four types: Sure Things (buy without contact), Lost Causes (do not buy even with contact), Persuadables (buy only when contacted) and Do-Not-Disturbs. A campaign should target only Persuadables, found by scoring customers and picking the highest-scoring segment.
- In the report: Measure a churn-prevention campaign by the gap against an uncontacted control group, not by the share of targeted customers who stayed. If there is no control group, do not judge the effect, and put setting up a control group in the next actions.
- Quote: "This customer’s type should be the only target for the marketing campaign."
- Source: Pierre Gutierrez, Jean-Yves Gérardy, "Causal Inference and Uplift Modelling: A Review of the Literature" (2017), PMLR 67, https://proceedings.mlr.press/v67/gutierrez17a/gutierrez17a.pdf (accessed 2026-12-06) <!-- check: uplift modeling amounts to estimating a CATE | A Sleeping Dog is an individual who churns when exposed to the active treatment -->
- Source: scikit-uplift, "Types of customers" (documentation), https://www.uplift-modeling.com/en/latest/user_guide/introduction/clients.html (accessed 2026-12-05) <!-- check: Persuadables will always respond POSITIVE | should be the only target for the marketing campaign | we will never be able to observe exactly which type | selecting a segment by the highest score -->

## 4. Conversion and signup funnel

### V24. New and returning conversion rates: watch each one and the blended rate
- Principle: New customers and returning customers convert at different rates, with returning customers much higher, so watch each one and also the blended rate. Seasonality also moves conversion, and conversion bought with price cuts builds only a temporary relationship.
- In the report: When conversion moves, split it into new and returning and show each group's rate and share. If only the shares changed, list it as a mix shift in the caveats, and also check the same period last year and whether discounts ran.
- Source: Bill Gurley, "The Most Powerful Internet Metric of All" (2000), https://abovethecrowd.com/2000/03/06/the-most-powerful-internet-metric-of-all/ (accessed 2026-12-05) <!-- check: returning customers | blended rate | seasonality affects conversion -->
- Quote: "Watch them both, as well as the blended rate."

### V25. Conversion baseline: the average is 3% to 5%
- Principle: Bill Gurley put average conversion at 3% to 5%, below 2% as poor and 10% or more as excellent. A small lift in conversion cuts marketing cost per transaction a lot, so small gains have large effects.
- In the report: Mark the 2%, 3% to 5% and 10% benchmarks next to the conversion rate. State in the evidence column that these benchmarks are one investor's rule of thumb from 2000 and may not fit other industries or visit intents, and compare against the same service's earlier periods first.
- Source: Bill Gurley, "The Most Powerful Internet Metric of All" (2000), https://abovethecrowd.com/2000/03/06/the-most-powerful-internet-metric-of-all/ (accessed 2026-12-05) <!-- check: 3 percent to 5 percent range | below 2 percent is considered poor | 10 percent and above is awesome -->

### V26. Cart abandonment: the average is about 70%
- Principle: Averaged over 50 studies, the online cart abandonment rate is about 70%. In a survey of reasons, 42% of US online shoppers said they were just browsing, and among the other reasons, extra costs being too high (shipping, tax, fees) was the most common, at 40%.
- In the report: Put the cart abandonment rate next to the 70% benchmark and judge whether it is above. If reason data exists, remove "just browsing" first, then show the shares for extra costs, delivery speed and forced account creation.
- Source: Baymard Institute, "Cart Abandonment Rate: 50 Statistics & Why People Abandon" (2026), https://baymard.com/lists/cart-abandonment-rate (accessed 2026-12-05) <!-- check: average cart abandonment rate of 70.22% | I was just browsing / not ready to buy | Extra costs too high (shipping, tax, fees) -->

### V27. Signup funnel friction: asks without context drive drop-off more than the number of asks
- Principle: Nielsen Norman Group advises that a request for access should say why it is needed and what the user gains, and that requests the user did not trigger need extra context. Toss's signup experiments fit this: cutting the number of required fields barely changed signup conversion, while explaining first why the input was needed raised signup completion, though not by much.
- In the report: When a signup step shows a large drop, the next action is to check whether that screen explains why it asks for the input, not only to count fields. Add that cutting fields and explaining the reason should be tested in separate experiments so each effect is measured on its own.
- Source: Nielsen Norman Group: Maria Rosala, "3 Design Considerations for Effective Mobile-App Permission Requests" (2019), https://www.nngroup.com/articles/permission-requests/ (accessed 2026-12-06) <!-- check: Explain why the app requires access and convey the user benefits | system-initiated requests -->
- Source: Toss, "완성 없는 이야기, 가입 과정 개선" (2023), https://toss.tech/article/signup (accessed 2026-12-05) <!-- check: 가입 전환율은 거의 차이가 없었어요 | 요구 자체가 허들 -->
- Source: Toss, "완성 없는 이야기, 가입 과정 개선" (2023), https://toss.tech/article/signup (accessed 2026-12-05) <!-- check: 맥락 없이 바로 정보를 요구하니 | 가입 완료율이 더 높았어요 -->
- Quote: "요구 자체가 허들이었던 거죠"

### V29. Reducing abandonment versus shifting clicks: clicks move easily, abandonment rarely does
- Principle: In most experiments, clicks shift a lot from one part of a page to another, but the share of users who leave without clicking any link barely moves. More clicks on one feature may be taken from other areas of the page, and a gain found in a small segment must be diluted by the segment's size to read its overall impact.
- In the report: When the click rate of one button or module rises, check whether the page-wide click rate and abandonment rate moved too. If the page total is flat, call it a shift in the verdict line, and convert a segment gain to overall impact by multiplying by the segment's share.
- Source: Ron Kohavi, Alex Deng, Roger Longbotham et al., "Seven rules of thumb for web site experimenters" (2014), DOI 10.1145/2623330.2623341, p.7, https://exp-platform.com/Documents/2014%20experimentersRulesOfThumb.pdf (accessed 2026-12-05) <!-- check: Reducing Abandonment is Hard | never click on any link | rarely moves -->
- Source: Ron Kohavi, Alex Deng, Roger Longbotham et al., "Seven rules of thumb for web site experimenters" (2014), DOI 10.1145/2623330.2623341, p.4, https://exp-platform.com/Documents/2014%20experimentersRulesOfThumb.pdf (accessed 2026-12-05) <!-- check: cannibalizing other areas of the page | diluted by their segment size -->
- Quote: "Rule #5: Reducing Abandonment is Hard, Shifting Clicks is Easy"

### V55. Biggest drop-off by absolute loss, not by percentage
- Principle: To find the funnel step to fix first, compare how many people each step loses, not the percentage it keeps. A step with a low conversion rate but few people in it can matter less than a step that loses many.
- In the report: The funnel names the step with the largest absolute loss as the biggest drop-off and prints how many it lost. Steps whose conversion window is still open are marked.
- Source: Amplitude, "Interpret your funnel analysis" (n.d.), https://amplitude.com/docs/analytics/charts/funnel-analysis/funnel-analysis-interpret (accessed 2026-12-08) <!-- check: The relevant comparison here is the absolute decrease, and not the percentage decrease | The dotted tail marks the days whose conversion windows haven't closed yet -->

## 5. Habits, notifications, speed

### V30. Streaks: consecutive days of use move with next-day return
- Principle: At Duolingo, users who reached a 7-day streak (consecutive days of use) were 2.4 times more likely to use the app the next day than users with no streak. An experiment that lowered the streak condition to one lesson a day raised Day 14 retention by 3.3% and the share of daily users on a streak by 10.5% (relative changes), but fewer users reached their daily goal.
- In the report: If the product has a streak feature, show next-day return rate by streak length in a table. For an experiment that lifted a habit metric, check whether depth metrics such as usage volume fell, and list it as a caveat if so.
- Source: Duolingo: Anton Yu, "Improving the streak: Forming habits one lesson at a time" (2020), https://blog.duolingo.com/improving-the-streak/ (accessed 2026-12-05) <!-- check: streak of 7 | 2.4 times more likely -->
- Source: Duolingo: Anton Yu, "Improving the streak: Forming habits one lesson at a time" (2020), https://blog.duolingo.com/improving-the-streak/ (accessed 2026-12-05) <!-- check: 3.3% increase in Day 14 retention | 10.5% increase | fewer learners were actually reaching their daily goals -->

### V31. Goal-gradient effect: behavior speeds up as the reward gets closer
- Principle: Purchases speed up as the reward gets closer, and even an illusion of progress causes acceleration: customers given a 12-stamp card with 2 stamps already filled finished 10 purchases faster than customers given a plain 10-stamp card. After the first reward, the pace resets to a lower level and then speeds up again toward the next reward.
- In the report: Split usage of reward features such as points or streaks by distance to the reward. Do not read the surge right before a reward and the dip right after as a trend change; list it as a cycle effect in the caveats.
- Source: Ran Kivetz, Oleg Urminsky, Yuhuang Zheng, "The Goal-Gradient Hypothesis Resurrected: Purchase Acceleration, Illusionary Goal Progress, and Customer Retention" (2006), https://business.columbia.edu/sites/default/files-efs/pubfiles/1200/goalgradient.pdf (accessed 2026-12-05) <!-- check: illusion of progress toward the goal | 12-stamp coffee card -->
- Source: Ran Kivetz, Oleg Urminsky, Yuhuang Zheng, "The Goal-Gradient Hypothesis Resurrected: Purchase Acceleration, Illusionary Goal Progress, and Customer Retention" (2006), https://business.columbia.edu/sites/default/files-efs/pubfiles/1200/goalgradient.pdf (accessed 2026-12-05) <!-- check: reset (to a lower level) | reaccelerate toward the second reward goal -->
- Quote: "the illusion of progress toward the goal induces purchase acceleration"

### V32. First-day usage: judge a feature by repeat use and resurrection
- Principle: Kohavi and coauthors describe a novelty effect: when a feature launches, some users try it out of curiosity, and this lift fades quickly if the feature is not useful, so early numbers can differ from the long-term effect. A Toss reward feature showed the pattern: close to a million users on its first day, but users tapped it once or twice and did not come back. The pedometer, which lost the top usage spot to it, brought lapsed users back and kept them using the benefits tab steadily.
- In the report: Judge a new feature by the share of users who used it again, not by first-day users. When deciding whether to close a feature, compute the resurrected users who came back through it and their later retention, alongside its usage rank.
- Source: Ron Kohavi, Alex Deng, Brian Frasca, Roger Longbotham, Toby Walker, Ya Xu, "Trustworthy Online Controlled Experiments: Five Puzzling Outcomes Explained" (2012), KDD, https://exp-platform.com/Documents/puzzlingOutcomesInControlledExperiments.pdf (accessed 2026-12-06) <!-- check: novelty” bias that dies quickly if the feature is not truly useful | the long-term impact could still be positive, insignificant, or negative -->
- Source: Toss, "“토스 참 쪼잔하다”는 유저 말에 1억을 태운 이유" (2025), https://toss.tech/article/undercover-silo-3 (accessed 2026-12-05) <!-- check: 첫날에만 | 한두 번 눌러보고는 -->
- Source: Toss, "“토스 참 쪼잔하다”는 유저 말에 1억을 태운 이유" (2025), https://toss.tech/article/undercover-silo-3 (accessed 2026-12-05) <!-- check: 부활 유저 | 1위 자리를 내주게 됐어요 -->

### V34. Notification fatigue and de-targeting: drop users who ignore notifications several times in a row
- Principle: Message volume has a cost on both sides. In a LinkedIn experiment, members who got every email had 45% more negative responses (unsubscribes, spam reports) than members who got about half, yet the reduced group made 2.6% fewer page views, so LinkedIn treats volume as a trade-off between sessions and complaints. When Toss passed 100 services and push volume surged, the company-wide notification click rate kept falling. Toss built a rule that drops users who ignored N similar notifications in a row from sends for a set period, and tested it for 2 months on a random 6% of users with guardrail metrics (metrics the experiment must not harm) agreed in advance.
- In the report: When notification click rate falls, overlay sends per user on the same chart. When recommending fewer sends, put the guardrail metrics to hold and the observation period in the next actions.
- Source: LinkedIn Engineering, "Less Is More: Optimizing Email Volume, Part 1" (2016), https://engineering.linkedin.com/blog/2016/06/less-is-more--optimizing-email-volume-part-1 (accessed 2026-12-06) <!-- check: We observed 45% more negative responses to emails in the send-all bucket | a naive reduction of email volume can have adverse effects -->
- Source: Toss, "진짜 A/B 테스트: 토스의 푸시 생태계를 데이터로 재설계한 방법" (2025), https://toss.tech/article/data-analyst-ab-test (accessed 2026-12-05) <!-- check: 푸시 반응 역치 | 점진적으로 하락하는 추세 -->
- Source: Toss, "진짜 A/B 테스트: 토스의 푸시 생태계를 데이터로 재설계한 방법" (2025), https://toss.tech/article/data-analyst-ab-test (accessed 2026-12-05) <!-- check: N회 연속 반응하지 않은 사용자 | 디타게팅 룰 -->
- Source: Toss, "진짜 A/B 테스트: 토스의 푸시 생태계를 데이터로 재설계한 방법" (2025), https://toss.tech/article/data-analyst-ab-test (accessed 2026-12-05) <!-- check: 전체 유저 중 6% | 보호 지표 -->

### V35. Notification volume and value: more notifications bring more negative feelings, and reception varies by notification
- Principle: In one field study, participants received 63.5 notifications a day on average, and more notifications went with more negative emotions. Another study found that how disruptive a notification is, and how people respond, depends on factors such as the sender-recipient relationship.
- In the report: Show notification performance by notification type, not as one overall average. For any plan that lifted a metric by sending more, the next action is to watch notification opt-outs and app uninstalls too.
- Source: Martin Pielot, Karen Church, Rodrigo Cardoso de Oliveira, "An in-situ study of mobile phone notifications" (2014), DOI 10.1145/2628363.2628364, https://ic.unicamp.br/~oliveira/doc/MHCI2014_An-in-situ-study-of-mobile-phone-notifications.pdf (accessed 2026-12-05) <!-- check: 63.5 notifications | increase in negative emotions -->
- Source: Abhinav Mehrotra, Veljko Pejović, Jo Vermeulen et al., "My Phone and Me: Understanding People's Receptivity to Mobile Notifications" (2016), https://discovery.ucl.ac.uk/1502364/1/CHI16.pdf (accessed 2026-12-05) <!-- check: cause disruption | sender-recipient relationship -->

### V36. Speed and revenue: 100 milliseconds moves sales
- Principle: At Amazon, a 100 ms slowdown cut sales by 1%, and in Bing experiments every 100 ms speedup raised revenue by 0.6%.
- In the report: When conversion or revenue moved, check whether load time moved in the same period. If load time data exists, write its change on the metric card too.
- Source: Ron Kohavi, Alex Deng, Roger Longbotham et al., "Seven rules of thumb for web site experimenters" (2014), DOI 10.1145/2623330.2623341, p.6, https://exp-platform.com/Documents/2014%20experimentersRulesOfThumb.pdf (accessed 2026-12-05) <!-- check: 100msec slowdown decreased sales by 1% | every 100msec speedup | Every millisecond counts -->
- Quote: "Every millisecond counts."

### V37. Tail latency: look at the 99th percentile, not the mean
- Principle: If one server usually answers in 10 ms but its 99th percentile is 1 second, and a request must gather responses from 100 such servers, 63% of user requests take over 1 second. Latency variability in single components is magnified at the service level.
- In the report: Do not judge response time on the mean alone; show the median and the 99th percentile together. If the mean looks good but users complain, compute the share of requests that hit the slow tail and list it as a caveat.
- Source: Jeffrey Dean, Luiz André Barroso, "The tail at scale" (2013), Communications of the ACM, https://cacm.acm.org/research/the-tail-at-scale/ (accessed 2026-12-05) <!-- check: 63% of user requests | 140ms -->
- Source: Jeffrey Dean, Luiz André Barroso, "The tail at scale" (2013), Communications of the ACM, https://cacm.acm.org/research/the-tail-at-scale/ (accessed 2026-12-05) <!-- check: 99th-percentile latency of one second | magnified at the service level -->

## 6. Satisfaction and service quality

### V38. Short-term and long-term effects: the effect during an experiment is not the effect after launch
- Principle: The short-term effect measured during an experiment does not always predict the long-term effect after users adapt their behavior. When Google reduced mobile ad load, short-term revenue clearly fell, but user experience improved substantially and the long-term revenue impact was neutral.
- In the report: If a change that raised short-term revenue or clicks is the kind that degrades user experience, such as ad load or notification load, say in the verdict line that it is a short-term effect. Put a long-term observation period and the satisfaction metrics to watch in the next actions.
- Source: Henning Hohnhold, Deirdre O'Brien, Diane Tang, "Focusing on the Long-term: It's Good for Users and Business" (2015), DOI 10.1145/2783258.2788583, https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/43887.pdf (accessed 2026-12-05) <!-- check: not always predictive of the long-term effect | short-term effect -->
- Source: Henning Hohnhold, Deirdre O'Brien, Diane Tang, "Focusing on the Long-term: It's Good for Users and Business" (2015), DOI 10.1145/2783258.2788583, https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/43887.pdf (accessed 2026-12-05) <!-- check: long-term revenue impact was shown to be neutral | Reducing the mobile ad load -->
- Quote: "the short-term effect is not always predictive of the long-term effect"

### V39. NPS (Net Promoter Score): the share of promoters minus the share of detractors
- Principle: NPS asks, on a 0 to 10 scale, whether a customer would recommend the company to a friend or colleague, and subtracts the share of detractors (0 to 6) from the share of promoters (9 or 10). Customers who give 7 or 8 are passively satisfied and left out of the calculation, but they may defect to a competitor's offer.
- In the report: When given NPS, show the counts and shares of promoters, passives and detractors with the total response count. Judge the direction against the same service's earlier surveys.
- Source: Bain & Company, "Measuring Your Net Promoter Score", https://www.netpromotersystem.com/about/measuring-your-net-promoter-score/ (accessed 2026-12-05) <!-- check: promoters (those who scored 9 or 10) | detractors (those who scored 0 to 6) | passively satisfied | they may defect -->

### V40. Predictive power of NPS: look at improvement, not the absolute level
- Principle: In a study of seven US sportswear brands over five years, NPS had the most predictive value for near-term sales growth. It is more useful when the focus is on improving NPS than on reaching a high absolute level, and only NPS asked of all potential customers, not just current customers, had predictive power.
- In the report: Show the change in NPS from the last survey prominently in the change column, rather than a single value. State whether the sample is current customers only or includes potential customers, and do not write sentences that use NPS to assert long-range growth.
- Source: Sven Baehre et al., "The use of Net Promoter Score (NPS) to predict sales growth: insights from an empirical investigation" (2021), p.2, https://doi.org/10.1007/s11747-021-00790-2 (accessed 2026-12-05) <!-- check: most predictive value | improving NPS rather than on achieving high absolute levels | all potential customers -->
- Source: Sven Baehre et al., "The use of Net Promoter Score (NPS) to predict sales growth: insights from an empirical investigation" (2021), p.1, https://doi.org/10.1007/s11747-021-00790-2 (accessed 2026-12-05) <!-- check: seven brands | measured over five years -->
- Quote: "NPS has the most predictive value when forecasting sales growth in the near future"

### V45. Dark patterns: they raise signups, but strong ones bring backlash
- Principle: In an experiment that varied the opt-out flow, users shown mild dark patterns (screen designs that trick or push users) were more than twice as likely as the control group to stay signed up, and users shown aggressive dark patterns were almost four times as likely. Aggressive dark patterns drew a powerful backlash from consumers; mild ones did not.
- In the report: If a rise in signup rate or cancellation save rate comes from a screen that makes declining harder, do not call it an improvement; list it as a caveat. Show complaints, refunds and cancellation inquiries for the same period.
- Source: Jamie B. Luguri, Lior Strahilevitz, "Shining a Light on Dark Patterns" (2019 working paper, published in Journal of Legal Analysis 2021), https://oag.ca.gov/sites/all/files/agweb/pdfs/privacy/shining-a-light-on-dark-patterns.pdf (accessed 2026-12-05) <!-- check: more than twice as likely | almost four times as likely | powerful backlash -->
- Source: Jamie B. Luguri, Lior Strahilevitz, "Shining a Light on Dark Patterns" (2019 working paper, published in Journal of Legal Analysis 2021), https://oag.ca.gov/sites/all/files/agweb/pdfs/privacy/shining-a-light-on-dark-patterns.pdf (accessed 2026-12-05) <!-- check: dosage matters | nearly quadrupled -->

## 7. LTV and baselines by business model

### V46. Limits of LTV: the horizon is long and it is an average, so it cannot isolate a service's effect
- Principle: Bill Gurley warns that LTV results are predictions built on many assumptions, such as lifetime taken as the inverse of churn, that may not hold. Andreessen Horowitz prefers measuring 12- and 24-month LTV to predicting customer lifespan. Toss adds two limits: a 3- or 5-year LTV makes the impact of short-term improvements hard to see, and an average over all users cannot show how much value one service added. So Toss measures MTVi, the net incremental financial value a user creates in the year after first using a service.
- In the report: When stating the value of a feature or service, do not use users' average LTV as is. Compute it as the gap against a similar group that did not use it, and write the estimation horizon (months or years) next to the number.
- Source: Bill Gurley, "The Dangerous Seduction of the Lifetime Value (LTV) Formula" (2012), https://abovethecrowd.com/2012/09/04/the-dangerous-seduction-of-the-lifetime-value-ltv-formula/ (accessed 2026-12-06) <!-- check: simply predictions based on many assumptions that may or may not hold | This is the inverse of the churn -->
- Source: Andreessen Horowitz, "16 Startup Metrics" (2015), section 5, https://a16z.com/16-startup-metrics/ (accessed 2026-12-06) <!-- check: we prefer to measure 12 month and 24 month LTV | the conservative way to measure LTV -->
- Source: Toss, "LTV를 넘어 서비스의 가치를 측정하는 새로운 지표, MTVi" (2025), https://toss.tech/article/toss-da-mtvi (accessed 2026-12-05) <!-- check: 기간이 너무 길다 | 구분하지 못한다 -->
- Source: Toss, "LTV를 넘어 서비스의 가치를 측정하는 새로운 지표, MTVi" (2025), https://toss.tech/article/toss-da-mtvi (accessed 2026-12-05) <!-- check: 순증 재무가치 | 증분(Incremental) -->

### V47. Incremental LTV and cannibalization: remove transactions moved over from elsewhere
- Principle: In a two-sided marketplace (one that connects two groups, such as buyers and sellers), one listing's bookings may come at the expense of another listing. Airbnb splits bookings that would not have happened without the listing (incremental value) from those that would have happened anyway (cannibalized value), and subtracts cannibalized value from baseline LTV to get incremental LTV.
- In the report: Do not count a new supplier's or new product's transactions as net new gain. Check whether existing suppliers' or products' transactions fell in the same period, and subtract the share that moved over.
- Source: Airbnb, "How Airbnb Measures Listing Lifetime Value", https://airbnb.tech/ai-ml/how-airbnb-measures-listing-lifetime-value/ (accessed 2026-12-05) <!-- check: incremental value | cannibalized value | at the expense of another listing -->
- Source: Airbnb, "How Airbnb Measures Listing Lifetime Value", https://airbnb.tech/ai-ml/how-airbnb-measures-listing-lifetime-value/ (accessed 2026-12-05) <!-- check: baseline LTV, incremental LTV | marketing-induced incremental LTV -->

### V48. LTV basis: compute on contribution, not revenue, and expose the assumptions
- Principle: Bill Gurley argues that LTV should be computed on marginal cash contribution (the extra cash one customer leaves behind), not revenue, and that all future variable costs of serving the customer must be included for a fair estimate of future contribution. LTV is a prediction built on many assumptions. Airbnb, which counts listing LTV in bookings over the next 365 days, also treats LTV as not static: it changes as estimates get more accurate and the marketplace shifts.
- In the report: When given an LTV number, write next to it whether it is revenue-based or contribution-based and its horizon. If revenue-based, list possible overestimation as a caveat, and lay out the assumptions used (churn rate, average order value, variable costs) in the evidence column.
- Source: Bill Gurley, "The Dangerous Seduction of the Lifetime Value (LTV) Formula" (2012), https://abovethecrowd.com/2012/09/04/the-dangerous-seduction-of-the-lifetime-value-ltv-formula/ (accessed 2026-12-05) <!-- check: marginal cash contribution | future variable costs | predictions based on many assumptions -->
- Source: Airbnb, "How Airbnb Measures Listing Lifetime Value", https://airbnb.tech/ai-ml/how-airbnb-measures-listing-lifetime-value/ (accessed 2026-12-05) <!-- check: LTV is not static | over the next 365 days -->

### V49. LTV to CAC ratio: use 3x as the bar, but check retention first
- Principle: David Skok reports that the best SaaS businesses have an LTV more than 3 times CAC (customer acquisition cost) and recover CAC in 5 to 7 months, and that profitability turns weak when recovery takes more than 12 months. In HubSpot's figures that he cites, the main driver of a better LTV to CAC ratio was cutting monthly revenue churn from 3.5% to 1.5%, so retention moves the ratio. Toss notes that marketing often sets CAC at about one third of LTV, which on a 5-year LTV means recovering the spend over about 1.7 years.
- In the report: When LTV and CAC are given, compute the ratio and compare it with the 3x benchmark, and write the months needed to recover CAC. If the ratio looks good but retention is weak, check whether the LTV horizon is too long.
- Source: David Skok, "SaaS Metrics 2.0: A Guide to Measuring and Improving What Matters" (n.d.), https://www.forentrepreneurs.com/saas-metrics-2/ (accessed 2026-12-06) <!-- check: LTV to CAC ratio that is higher than 3 | recover their CAC in 5-7 months | lowering the MRR Churn rate from 3.5% to 1.5% -->
- Source: Toss, "LTV를 넘어 서비스의 가치를 측정하는 새로운 지표, MTVi" (2025), https://toss.tech/article/toss-da-mtvi (accessed 2026-12-05) <!-- check: LTV의 1/3 수준 | 1.7년 -->

### V50. UGC participation baseline: most visitors only watch
- Principle: In online communities where users create content, usually 90% only read and never contribute, 9% contribute a little, and 1% account for almost all the action (the 90-9-1 rule).
- In the report: Split community metrics into three tiers (readers only, occasional contributors, active creators) and show their shares. Do not call a low creator share low if it sits within this distribution, and also state how concentrated content is among a few users.
- Source: Nielsen Norman Group: Jakob Nielsen, "Participation Inequality: The 90-9-1 Rule for Social Features" (2006), https://www.nngroup.com/articles/participation-inequality/ (accessed 2026-12-05) <!-- check: 90% of users are lurkers who never contribute | 9% of users contribute a little | 1% of users account for almost all the action -->

### V51. Marketplace metrics: watch both sides with match rate and market depth
- Principle: A marketplace (a two-sided service that connects buyers and sellers) exists to match supply with demand, so it measures match rate (the rate at which buyers can find sellers) and market depth (whether there is enough supply for buyers to find what they want).
- In the report: Put demand-side and supply-side cards side by side and name the bottleneck side in the verdict line. Also compute values that link the two sides, such as match rate and supply shown per search.
- Source: Andreessen Horowitz: Jeff Jordan, Li Jin, D'Arcy Coolican, Andrew Chen, "13 Metrics for Marketplace Companies" (2020), https://a16z.com/13-metrics-for-marketplace-companies/ (accessed 2026-12-05) <!-- check: facilitate the matching of supply with demand | the rate at which buyers can find sellers | Is there enough supply? -->

### V52. Price structure in two-sided markets: earn on one side, subsidize the other
- Principle: A two-sided platform prices each side to get both on board, so profit depends on the price structure (how the total price is split between the sides), not only the price level. Platforms often make little or lose money on one side as a loss leader and recover costs from the other.
- In the report: Split revenue metrics of a two-sided service into buyer side and seller side on separate cards. Do not call one side bad because its revenue per user is low or negative; show the combined value too.
- Source: Jean-Charles Rochet, Jean Tirole, "Two-Sided Markets: A Progress Report" (2005), https://www.tse-fr.eu/sites/default/files/medias/doc/by/rochet/rochet_tirole.pdf (accessed 2026-12-05) <!-- check: try to get the two (or multiple) sides | the price structure affects profits | using this side as a loss-leader -->

### V53. Interference in two-sided experiments: a treatment on one side spills over to other participants
- Principle: In two-sided marketplace experiments, treating one participant changes other participants' behavior (interference), which biases treatment effect estimates. Earlier studies reported that this bias can be as large as the treatment effect itself.
- In the report: Do not state an effect size firmly for A/B tests in marketplaces or booking services. Check whether treatment and control competed for the same inventory or the same counterparts; if they did, list possible interference as a caveat.
- Source: Ramesh Johari, Hannah Li, Inessa Liskovich et al., "Experimental Design in Two-Sided Platforms: An Analysis of Bias" (2020), arXiv 2002.05670, https://arxiv.org/pdf/2002.05670 (accessed 2026-12-05) <!-- check: interference | biased estimates of the treatment effect -->
- Source: Ramesh Johari, Hannah Li, Inessa Liskovich et al., "Experimental Design in Two-Sided Platforms: An Analysis of Bias" (2020), arXiv 2002.05670, https://arxiv.org/pdf/2002.05670 (accessed 2026-12-05) <!-- check: as large as the treatment effect itself | Stable Unit Treatment Value Assumption -->

## No original source

- Moved to primary web sources: T10, T12, T13, T14 (`methods.md`)
- A research-based benchmark for stickiness (DAU/MAU): no study was found that measured what percentage is good. The 20% and 50% in V02 are a practitioner's rule of thumb, and the nearest cross-service baseline is V03.
