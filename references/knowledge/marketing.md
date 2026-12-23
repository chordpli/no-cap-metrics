# Marketing knowledge

Principles for reading acquisition, channel and campaign metrics and for making marketing decisions.
Each item holds only what was checked in the original text of a paper, an official document or a free public article, and each has its source. Sources are papers, official documents and standards, and free public articles; no books.
Read this before interpreting ad performance or traffic data and before writing a verdict sentence.

## Contents

| Group | Items |
|---|---|
| 1. Target customers and messages | M04 |
| 2. Funnels and conversion | M05–M10 |
| 3. Acquisition cost and lifetime value | M11–M16 |
| 4. Channels and ad operations | M17–M24 |
| 5. Word of mouth and virality | M25–M28 |
| 6. Attribution and incrementality | M30–M37 |
| 7. Mix models, brand awareness and dashboards | M38–M46 |

## 1. Target customers and messages

### M04. Curse of knowledge: once you know something, it is hard to imagine not knowing it
- Principle: Once people know something, they find it hard to remember a time when they did not (the curse of knowledge). This may make it harder for experts to communicate with people who do not know their jargon.
- In the report: Spell out metric names and abbreviations in one line the first time they appear. If a message performs poorly, first check whether it contains internal or industry jargon.
- Quote: "remember that at one point they did not have the knowledge"
- Source: Tzipora Rakedzon, Elad Segev, Noam Chapnik, Roy Yosef, Ayelet Baram-Tsabari, "Automatic jargon identifier for scientists engaging with the public and science communication educators" (2017), DOI 10.1371/journal.pone.0181742, https://doi.org/10.1371/journal.pone.0181742 (accessed 2026-12-05) <!-- check: curse of knowledge | did not have the knowledge in question -->

## 2. Funnels and conversion

### M05. Marketing funnel: show how users pass or drop at each step
- Principle: A funnel shows the steps users take to complete a task. Drawing it step by step shows how well users succeed or fail at each step, and that information helps you fix inefficient or abandoned journeys.
- In the report: Draw the funnel with the count at each step and the step-to-step conversion rate together. Mark the step with the lowest step-to-step rate as the first place to look and aim the next action at it; this choice is the report's rule, not a claim of the source.
- Source: Google, "[GA4] Funnel exploration", https://support.google.com/analytics/answer/9327974 (accessed 2026-12-05) <!-- check: Funnel exploration | succeeding or failing at each step -->

### M07. Conversion matrix: there is no single conversion rate
- Principle: One site-wide conversion rate is a misleading number, so look at conversion rates separately by landing page, traffic source and campaign. Prospecting campaigns tend to have lower baseline conversion rates (the rate you would see without the ad) than remarketing campaigns, which target people who have already engaged.
- In the report: Before reporting the overall conversion rate, build a table of conversion rates by landing page, traffic source and campaign. Keep the overall rate only as the total row and base the verdict on the per-path numbers.
- Source: Bill Gurley, "Conversion: The Most Important Internet Metric of All (Revisited)" (2013), https://abovethecrowd.com/2013/10/02/conversion-the-most-important-internet-metric-of-all-revisited/ (accessed 2026-12-05) <!-- check: conversion matrix | each and every source of traffic | misleading term -->
- Source: Brett R. Gordon, Robert Moakler, Florian Zettelmeyer, "Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement" (2022), https://arxiv.org/pdf/2201.07055 (accessed 2026-12-05) <!-- check: prospecting campaigns | baseline conversion rates | remarketing campaigns -->

### M08. Mix shift: a change in composition can move the total
- Principle: A change in an aggregate number may come from a change in composition (a mix shift, such as more commercial queries) rather than from the metric itself changing. The authors call these cases Simpson's paradoxes and say aggregate numbers can often mislead.
- In the report: When overall click-through or conversion rate moves, split it by segment (channel, campaign) and show the per-segment values and the change in segment shares separately. If per-segment and overall conclusions disagree, record a possible mix shift in the caveats box.
- Source: Diane Tang, Ashish Agarwal, Deirdre O'Brien et al., "Overlapping experiment infrastructure: more, better, faster experimentation" (2010), https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/36500.pdf (accessed 2026-12-05) <!-- check: mix shift | aggregate numbers can often be misleading | Simpson -->
- Quote: "aggregate numbers can often be misleading"

### M09. Conversion first: check conversion efficiency before buying more traffic
- Principle: Customer acquisition is like buying fuel and conversion optimization is like the engine's fuel efficiency, so check efficiency before adding traffic. The conversion rate directly sets how much you can afford to spend on advertising.
- In the report: Before recommending a bigger ad budget, show the current conversion rate and its benchmark. If the rate is below the benchmark, make the next action conversion improvement rather than more spend.
- Source: Bill Gurley, "Conversion: The Most Important Internet Metric of All (Revisited)" (2013), https://abovethecrowd.com/2013/10/02/conversion-the-most-important-internet-metric-of-all-revisited/ (accessed 2026-12-05) <!-- check: fuel efficiency | how much you can affordably spend on advertising -->

### M10. Long funnel: users pass several touchpoints before converting
- Principle: Users click several ads and take several paths before converting, yet credit often goes entirely to the last ad clicked. Attribution assigns credit to the touchpoints along a user's path.
- In the report: Do not attach a conversion only to the last visit; count the first traffic source too. If first-touch data is missing, state that limit in the evidence area.
- Source: Google, "[GA4] Get started with attribution", https://support.google.com/analytics/answer/10596866 (accessed 2026-12-05) <!-- check: given to the last ad customers clicked | touchpoints along a user's path -->

## 3. Acquisition cost and lifetime value

### M11. CAC (customer acquisition cost): all acquisition costs on a per-customer basis
- Principle: CAC is the full cost of acquiring users, stated per user. Leaving out costs such as referral fees, credits or discounts is a common mistake.
- In the report: On the CAC card, list the cost items in the numerator, the customer definition in the denominator and the period. Show cost per response or per inquiry under a different name from CAC.
- Source: Andreessen Horowitz, "16 Startup Metrics" (2015), https://a16z.com/16-startup-metrics/ (accessed 2026-12-05) <!-- check: full cost of acquiring users | stated on a per user basis | referral fees, credits, or discounts -->

### M13. CLV (customer lifetime value): an estimate of future profit at present value
- Principle: CLV is the present value of the future net profit a customer will generate over the relationship. It is a forward-looking estimate, and it should discount contribution (revenue minus the variable cost of serving the customer), not revenue.
- In the report: Next to a CLV number, state whether it is revenue- or profit-based, the period and the discount rate assumption. Mark its confidence as an estimate and show it next to CAC.
- Source: Andreessen Horowitz, "16 Startup Metrics" (2015), https://a16z.com/16-startup-metrics/ (accessed 2026-12-05) <!-- check: present value of the future net profit | full cost of acquiring users -->
- Source: Bill Gurley, "The Dangerous Seduction of the Lifetime Value (LTV) Formula" (2012), https://abovethecrowd.com/2012/09/04/the-dangerous-seduction-of-the-lifetime-value-ltv-formula/ (accessed 2026-12-05) <!-- check: marginal cash contribution | discounted future cash flows -->

### M14. CAC payback: how many months to earn back acquisition cost
- Principle: CAC payback is the number of months it takes to recover the acquisition cost spent on one customer. In one SaaS investor's model, profitability weakened when payback went beyond 12 months.
- In the report: Compute payback in months and place it next to the CAC card. Compare payback by channel and campaign side by side and list the longest ones first for review.
- Source: David Skok, "SaaS Metrics 2.0: A Guide to Measuring and Improving What Matters", https://www.forentrepreneurs.com/saas-metrics-2/ (accessed 2026-12-05) <!-- check: Months to recover CAC | beyond 12 months -->

### M15. Paid CAC and blended CAC: leave organic customers out of the calculation
- Principle: Marketers often take a shortcut and divide spend by all customers instead of by customers acquired with that spend. Organic customers, who would have come regardless of spend, do not belong in this calculation.
- In the report: Show CAC on two lines, paid customers and all customers. If the input does not separate paid from organic customers, lower the confidence of the CAC card and say why.
- Source: Bill Gurley, "The Dangerous Seduction of the Lifetime Value (LTV) Formula" (2012), https://abovethecrowd.com/2012/09/04/the-dangerous-seduction-of-the-lifetime-value-ltv-formula/ (accessed 2026-12-05) <!-- check: divide spend by total customers | organic customers | regardless of spend -->

### M16. Customer value by acquisition path: how you got a customer changes their value
- Principle: Customers acquired in different ways have different value. Organic customers tend to convert better and churn less than purchased customers.
- In the report: Do not compare only new-customer counts and CAC; add repeat purchase or churn by acquisition path to the same table. Track customers won with discounts or rewards as a separate group.
- Source: Bill Gurley, "The Dangerous Seduction of the Lifetime Value (LTV) Formula" (2012), https://abovethecrowd.com/2012/09/04/the-dangerous-seduction-of-the-lifetime-value-ltv-formula/ (accessed 2026-12-05) <!-- check: Purchased Customers Underperform Organic | lower churn -->

## 4. Channels and ad operations

### M17. POE (paid, owned, earned media): split media three ways
- Principle: Media splits into paid media you buy (such as ads), owned media you publish on channels you control, and earned media you gain organically from outside. The brand cannot control earned media outcomes.
- In the report: Group traffic and conversion tables into paid, owned and earned, and show shares and trends. If money was spent to grow earned media (content production, PR), record it instead of treating its cost as 0.
- Source: Sprout Social (Ronnie Gomez), "Paid, owned and earned media: What they are and where social fits into the mix" (2022), https://sproutsocial.com/insights/paid-owned-and-earned-media/ (accessed 2026-12-05) <!-- check: external promotion that your brand earns organically | channels you control | Paid media examples -->

### M18. UTM tags: traffic sources are visible only when links carry them
- Principle: UTM parameters are added to a URL to record the source (utm_source), medium (utm_medium) and campaign (utm_campaign), so you can identify which path a visit came through. Even within one campaign, tags can separate email traffic from in-app traffic.
- In the report: Before building per-channel tables, compute and state the share of traffic with no source. If campaign links lack tags, lower the confidence of per-channel verdicts.
- Source: Google, "[GA4] Collect campaign data with custom URLs", https://support.google.com/analytics/answer/10917952 (accessed 2026-12-05) <!-- check: utm_source | utm_medium | to identify traffic -->

### M20. ROAS (return on ad spend): hitting the target does not show that profit remains
- Principle: Google Ads reports conversion value per cost as conversion value divided by cost and describes it as an estimate of return on investment. Its Target ROAS bidding uses the conversion values you report to aim for an average return on ad spend (ROAS) equal to your target.
- In the report: Next to ROAS, compute a break-even ROAS that reflects margin. If the conversion value is revenue and no margin data is given, do not call the result profitable from ROAS alone; list the missing input in the next action. This margin check is the report's rule; the sources do not state it.
- Source: Google, "Conversion value per cost: Definition", https://support.google.com/google-ads/answer/13405059 (accessed 2026-12-05) <!-- check: Conversion value per cost = Conv. value / cost | estimates your return on investment -->
- Source: Google, "About Target ROAS bidding", https://support.google.com/google-ads/answer/6268637?hl=en (accessed 2026-12-06) <!-- check: return on ad spend (ROAS) equal to your target | maximize your conversion value -->

### M21. Ad fatigue: the more the same ad is seen, the higher the CPA
- Principle: Fatigue builds as the same audience sees the same creative (ad image and copy) again and again, and it usually shows as a falling click-through rate and a rising cost per action (CPA).
- In the report: Plot CPA and click-through rate per creative by week of delivery and mark creatives whose CPA keeps rising. If account-wide efficiency dropped, first check how long it has been since the creatives were changed.
- Source: Meta, "Creative Fatigue (Marketing API documentation)", https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/creative-fatigue?locale=en_US (accessed 2026-12-06) <!-- check: rises as an audience sees the same creative repeatedly | falling click-through rate and a rising cost per action -->

### M22. Learning phase: automatically optimized ads need a number of results to learn
- Principle: An automatically optimized ad set enters the learning phase when it is created or significantly edited. On Meta, it usually needs about 50 results within a week of the last significant edit to exit this phase.
- In the report: Put the campaign start date and settings-change dates in the table, and group numbers from inside the learning phase separately. Do not recommend stopping or scaling based only on learning-phase numbers.
- Source: Meta, "Meta 광고 관리자의 광고 세트 머신 러닝 단계 정보", https://www.facebook.com/business/help/112167992830700 (accessed 2026-12-05) <!-- check: 머신 러닝 단계 | 약 50건의 결과 -->

### M23. Post-promotion dip: sales may fall after a promotion by what was bought early
- Principle: A promotion leads some consumers to buy earlier or buy more, which would predict a sales dip after the promotion. Both sources add that such dips are rarely found in consumer or store-level sales data. The dip shows up more clearly in shipments, when retailers stock up during the deal and then work off that inventory over the following weeks.
- In the report: For a discount or promotion campaign, compute the net gain over the promotion period plus a period of equal length after it. If only promotion-period numbers exist, note in the verdict that a post-promotion dip was not checked, and do not assume one exists either.
- Source: Harald J. van Heerde, Peter S.H. Leeflang, Dick R. Wittink, "The estimation of pre- and postpromotion dips with store-level scanner data" (1999), https://research.rug.nl/en/publications/the-estimation-of-pre-and-postpromotion-dips-with-store-level-sca-2/ (accessed 2026-12-05) <!-- check: accelerate their purchases | buy earlier -->
- Source: John M. McCann, "The Post Promotion Dip: Does it Exist?" (1995), https://people.duke.edu/~mccann/cpg/thedip.htm (accessed 2026-12-05) <!-- check: post-promotion dip | buying for inventory -->

### M24. Conversion lag: conversions from yesterday's spend have not all arrived yet
- Principle: In one ride-hailing case there are time gaps from install to first trip, so yesterday's spend may have produced clicks or installs but not yet signups or first trips. In one commerce company's recommendation experiments, click-through rate trends held after 1-2 days, but conversion took at least several days because users needed time to buy, so conversion goals were watched for 7-14 days.
- In the report: Mark the conversion rate, CPA and ROAS of the last few days as not fully counted and leave them out of the verdict evidence. State the observation window for click metrics and conversion metrics separately.
- Source: Uber, "Designing Euclid to Make Uber Engineering Marketing Savvy" (2016), https://www.uber.com/blog/euclid-marketing-engineering/ (accessed 2026-12-05) <!-- check: time gaps | not drive signups or first trips yet -->
- Source: 오늘의집 (Bucketplace), "오늘의집 검색/디스플레이 광고 내재화 프로젝트 #1" (2025), https://www.bucketplace.com/post/2025-12-12-%EA%B2%80%EC%83%89/%EB%94%94%EC%8A%A4%ED%94%8C%EB%A0%88%EC%9D%B4-%EA%B4%91%EA%B3%A0-%EB%82%B4%EC%9E%AC%ED%99%94-%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8/ (accessed 2026-12-05) <!-- check: 1~2일 | 7~14일 | 전환율(CVR) -->

## 5. Word of mouth and virality

### M25. Viral coefficient: each new batch of users must be bigger than the last
- Principle: The viral coefficient is the ratio of new users invited by a batch to the size of that batch. Invites alone spread the product only if each new batch exceeds the previous one (a coefficient above 1), and the calculation is complete only when retention is considered separately.
- In the report: If invite or share data exists, compute the viral coefficient and show churn next to it. If the coefficient is below 1, do not call it a growth engine; describe it as an effect that lowers CAC.
- Source: Andrew Chen, "Facebook viral marketing: When and why do apps 'jump the shark'", https://andrewchen.com/facebook-viral-marketing-when-and-why-do-apps-jump-the-shark/ (accessed 2026-12-05) <!-- check: needs to exceed the previous batch | viral coefficient -->

### M26. Rewarded invites: count reward costs as acquisition cost
- Principle: Users brought in with rewards such as referral fees, credits or discounts also carry an acquisition cost. Leaving these costs out of CAC is a common mistake, and a blended CAC that also divides by organic customers does not tell you whether paid acquisition pays off.
- In the report: Split invite traffic into rewarded invites and organic sharing, and compare the conversion rate and later value of each. Include reward costs in the CAC calculation.
- Source: Andreessen Horowitz, "16 Startup Metrics" (2015), https://a16z.com/16-startup-metrics/ (accessed 2026-12-05) <!-- check: referral fees, credits, or discounts | blended CAC -->

### M27. Recommendation saturation: recommendations do not spread far and saturate quickly
- Principle: Most recommendation chains do not grow large and often end at the first purchase. The chance of buying rises with the first few recommendations received but saturates quickly, and as recommendations between the same two people pile up, the chance that one is acted on falls.
- In the report: Show referral program results with conversion rates broken down by the number of recommendations received. Do not convert growth in recommendation counts directly into growth in purchases.
- Source: Jure Leskovec, Lada A. Adamic, Bernardo A. Huberman, "The dynamics of viral marketing" (2007), https://arxiv.org/pdf/physics/0509039 (accessed 2026-12-05) <!-- check: saturation point is quickly reached | most recommendation chains do not grow very large | heeded decreases -->
- Quote: "most recommendation chains do not grow very large"

### M28. Advertising and word of mouth: ad spend buys little word of mouth
- Principle: A study of 538 brands over 6.5 years found small advertising elasticities of total word of mouth (percent change in word of mouth per percent change in ad spend): 0.019 for TV and 0.014 for internet. Becoming a Super Bowl advertiser raised total word of mouth somewhat for a month, and the online word-of-mouth effect was larger but lasted only 3 days.
- In the report: Check a claim that mentions or shares rose after a campaign by showing the pre-campaign trend and how many days the rise lasted. When adding word-of-mouth gains to ad performance, require the supporting numbers.
- Source: Mitchell J. Lovett, Renana Peres, Linli Xu, "Can your advertising really buy earned impressions? The effect of brand advertising on word of mouth" (2019), p.1-2, https://doi.org/10.1007/s11129-019-09211-9 (accessed 2026-12-05) <!-- check: 0.019 for TV | Super Bowl | synthetic control approach -->
- Quote: "the average implied advertising elasticity on total WOM is small"

## 6. Attribution and incrementality

### M30. Lift: the gain over the conversion rate you would have seen without the ad
- Principle: Lift compares the conversion rate caused by the ad with the rate that would have occurred without ad exposure. Because it normalizes by the baseline conversion rate, experiments are easier to compare; across one study's experiments the average lift was 52% and the median was 9%.
- In the report: Report campaign effect as lift over the baseline conversion rate along with the gain in conversions. When summarizing several campaigns, give the mean and the median, and put the median first if they differ a lot.
- Source: Brett R. Gordon, Robert Moakler, Florian Zettelmeyer, "Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement" (2022), https://arxiv.org/pdf/2201.07055 (accessed 2026-12-05) <!-- check: average lift is 52% | median lift is 9% | baseline conversion rate -->
- Quote: "The average lift is 52%, while the median lift is 9%."

### M31. Randomized experiments versus observational methods: observational estimates did not recover the experiment results
- Principle: Across 663 treatment-control pairs from 563 Facebook experiments, two methods that estimate ad effects from observational data did not recover the results of the randomized controlled trials (RCTs). When the median RCT lifts for upper, mid and lower funnel outcomes were 29%, 18% and 5%, even the better method estimated 83%, 58% and 24%.
- In the report: Mark each ad effect number with its measurement method (randomized experiment, observational comparison, ad platform report). In the confidence box, note that effects from observational comparisons or platform reports may be overstated.
- Source: Brett R. Gordon, Robert Moakler, Florian Zettelmeyer, "Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement" (2022), https://arxiv.org/pdf/2201.07055 (accessed 2026-12-05) <!-- check: neither method performs well | median RCT lifts | 663 -->
- Quote: "Although DML performs better than SPSM, neither method performs well"

### M32. Exposure selection bias: do not compare people who saw the ad with people who did not
- Principle: Among users who meet the targeting criteria, who actually gets exposed to an ad is not random. So comparing exposed and unexposed users gives a biased estimate, and comparing only the people who opened an email against a control group (a comparison group that received no treatment) creates the same selection bias.
- In the report: Do not call the conversion gap between exposed and unexposed groups an ad effect. First check whether a randomized control group exists; if not, label the gap a correlation.
- Source: Brett R. Gordon, Robert Moakler, Florian Zettelmeyer, "Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement" (2022), https://arxiv.org/pdf/2201.07055 (accessed 2026-12-05) <!-- check: endogeneity of ad exposure | exposed and unexposed users -->
- Source: Uber, "Using Causal Inference to Improve the Uber User Experience" (2019), https://www.uber.com/blog/causal-inference-at-uber/ (accessed 2026-12-05) <!-- check: selection bias | opened the email -->
- Quote: "Comparing outcomes between exposed and unexposed users is likely to produce a biased estimate"

### M34. Multi-touch attribution: do not give the last click all the credit
- Principle: If a user saw a social ad, then clicked a search ad and signed up, giving all the credit to the search ad is not fair. Multi-touch attribution looks at the whole conversion journey and splits credit for each conversion across channels in suitable proportions.
- In the report: In the header of the channel performance table, state which attribution rule was used (last click, first click, multi-touch). Under last click, note in the caveats box that upper-funnel channels may be undercounted.
- Source: Uber, "Designing Euclid to Make Uber Engineering Marketing Savvy" (2016), https://www.uber.com/blog/euclid-marketing-engineering/ (accessed 2026-12-05) <!-- check: Multi-touch attribution | not fair to give all the credit to the search ad -->

### M35. Search spillover: the effect of generic keywords spills over to branded search
- Principle: Ads on generic keywords raise brand awareness and increase later branded searches, but the effect does not run the other way. In data from a lodging chain, the cost per booking of generic keywords was $51.82 on a stand-alone basis and $11.90 once spillover was included.
- In the report: Do not recommend turning off generic keywords by comparing their CPA directly with branded keywords. Check whether branded search volume moved when generic keyword spend changed.
- Source: Oliver J. Rutz, Randolph E. Bucklin, "From Generic to Branded: A Model of Spillover in Paid Search Advertising" (2008), https://www.anderson.ucla.edu/documents/areas/fac/marketing/bucklin_branded.pdf (accessed 2026-12-05) <!-- check: spillover is asymmetric | stand-alone metrics | generic keywords have higher apparent costs -->
- Source: Oliver J. Rutz, Randolph E. Bucklin, "From Generic to Branded: A Model of Spillover in Paid Search Advertising" (2008), https://www.anderson.ucla.edu/documents/areas/fac/marketing/bucklin_branded.pdf (accessed 2026-12-05) <!-- check: $11.90 | $51.82 -->
- Quote: "generic search may create a spillover effect on subsequent branded search"

### M36. Paid search shutdown tests: traffic may barely drop when ads are turned off
- Principle: When eBay shut off all its paid search ads on Bing during a dispute, traffic barely fell. A follow-up field experiment that randomly paused branded search ads found the same result.
- In the report: Mark conversions from branded search ads as possibly traffic that would have come anyway. To check incrementality (the share caused by the ad), propose turning ads off for some periods or regions as the next action.
- Source: Avi Goldfarb, Catherine E. Tucker, Yanwen Wang, "Conducting Research in Marketing with Quasi-Experiments" (2022), p.4, https://doi.org/10.1177/00222429221082977 (accessed 2026-12-05) <!-- check: Ebay shut all the paid search advertising on Bing | branded paid search advertising -->

### M37. Retargeting: showing the product someone viewed is not always better
- Principle: In a field experiment at an online travel firm, specific retargeting ads showing the product a visitor had viewed were on average less effective than generic brand ads. Specific ads worked better only once consumers had well-defined preferences and were actively browsing the category.
- In the report: Compare retargeting results by creative type (generic brand, viewed product) and by the visitor's purchase stage. Do not count all retargeting conversions as ad effect; check whether a control group exists.
- Source: Anja Lambrecht, Catherine Tucker, "When Does Retargeting Work? Timing Information Specificity" (2011), https://ide.mit.edu/wp-content/uploads/2016/04/2011.12_Lambrecht_Tucker_When-Does-Retargeting-Work_311.pdf (accessed 2026-12-05) <!-- check: field experiment | well-defined product preferences | generic brand ads -->
- Source: Anja Lambrecht, Catherine Tucker, "When Does Retargeting Work? Timing Information Specificity" (2011), https://ide.mit.edu/wp-content/uploads/2016/04/2011.12_Lambrecht_Tucker_When-Does-Retargeting-Work_311.pdf (accessed 2026-12-05) <!-- check: very limited circumstances | review site -->
- Quote: "increased ad specificity is on average less effective than generic information"

## 7. Mix models, brand awareness and dashboards

### M38. MMM (marketing mix modeling): each question needs its own measurement method
- Principle: MMM is an econometric model that uses aggregated data to measure the incremental effect of marketing and non-marketing activities on a KPI. MMM does not fit every question; an incrementality study or attribution may fit better, so collect the questions first and match a measurement method to each.
- In the report: When stating the evidence for a verdict, say which method was used: MMM, an incrementality experiment or attribution. If the method does not match the question, say the evidence is weak.
- Source: Meta, "An Analyst's Guide to MMM", https://facebookexperimental.github.io/Robyn/docs/analysts-guide-to-MMM/ (accessed 2026-12-05) <!-- check: incrementality study | right measurement solution -->
- Source: Meta, "An Analyst's Guide to MMM", https://facebookexperimental.github.io/Robyn/docs/analysts-guide-to-MMM/ (accessed 2026-12-05) <!-- check: multi-touch attribution | aggregated data | signal loss -->
- Quote: "the right measurement solution can then be mapped to each question"

### M39. Adstock and saturation: ad effects carry over and show diminishing returns
- Principle: Adstock is the idea that an ad's effect shows up with a lag after exposure and then decays. Saturation is the idea that each extra unit of exposure still raises the response, but by a declining amount.
- In the report: Do not judge by matching spend and results only within the same week; note that carryover effects may exist. Do not use forecasts that assume current efficiency holds when the budget grows.
- Source: Meta, "An Analyst's Guide to MMM", https://facebookexperimental.github.io/Robyn/docs/analysts-guide-to-MMM/ (accessed 2026-12-05) <!-- check: Adstock | lag and decay | carryover effect -->
- Source: Meta, "An Analyst's Guide to MMM", https://facebookexperimental.github.io/Robyn/docs/analysts-guide-to-MMM/ (accessed 2026-12-05) <!-- check: Saturation | declining rate -->

### M40. Calibration: align model estimates with incrementality experiments
- Principle: Calibrating an MMM against person-level conversion lift experiments or region-level incrementality experiments (such as GeoLift) as ground truth is likely to improve its accuracy. Match the experiments to the model's metric, period and granularity, and do not use experiment results with low confidence.
- In the report: Mark whether channel effects from a model or ad platform report were confirmed by a holdout experiment (one that withholds ads from a control group). Label unconfirmed channel effects as model estimates and propose an experiment as the next action.
- Source: Meta, "An Analyst's Guide to MMM", https://facebookexperimental.github.io/Robyn/docs/analysts-guide-to-MMM/ (accessed 2026-12-05) <!-- check: Meta GeoLift | ground truth | Conversion Lift -->
- Source: Meta, "An Analyst's Guide to MMM", https://facebookexperimental.github.io/Robyn/docs/analysts-guide-to-MMM/ (accessed 2026-12-05) <!-- check: hold-out | point-estimate -->

### M41. Geo experiments: few regions mean low power
- Principle: Geo experiments, which turn ads on and off by region, often have limited statistical power because only a small number of regions are available.
- In the report: When given results from turning ads on and off by region, report the number of regions and the confidence interval. If there are few regions, hold the verdict even if a difference shows, and make a longer period or more regions the next action.
- Source: Ali Goli, Jason Huang, David Reiley, Nickolai M. Riabov, "Measuring Consumer Sensitivity to Audio Advertising: A Long-Run Field Experiment on Pandora Internet Radio" (2024), https://arxiv.org/pdf/2412.05516 (accessed 2026-12-05) <!-- check: geo-testing | limited statistical power | smaller number of geographic areas -->

### M42. Brand recognition and recall: first check whether a prompt was given
- Principle: Aided awareness is the share who say they know a brand when it is shown to them (recognition), and unaided awareness is the share who name it without prompting (recall). Measure both; unaided awareness is the stronger signal.
- In the report: When given awareness numbers, first check and record whether they are recognition or recall and whether a prompt was given. For an online service, look at recall first.
- Source: SurveyMonkey, "Aided vs. unaided brand awareness: What's the difference?", https://www.surveymonkey.com/mp/unaided-vs-aided-brand-awareness-survey-questions/ (accessed 2026-12-05) <!-- check: when prompted (brand recognition) | without prompting (brand recall) -->

### M45. Geo experiment design: pair similar regions on pretest data, then check power before launch
- Principle: A geo experiment has two periods: a pretest period, when all regions run the same campaigns, and a test period, when ad spend changes in the treatment regions only. Because there are few regions and their sizes differ a lot, the design is built from pretest data: pair regions that look alike, assign one of each pair to treatment at random, and run a power analysis for the smallest return on ad spend worth detecting within the budget. Simulating pseudo pretest and test periods of the planned length on past data shows how wide the confidence interval will be. Use separate parts of the pretest data for pairing and for the power check, or the power is overestimated.
- In the report: When the user plans to turn ads on or off by region, list the design steps before any launch: the number of regions and pairs, the pretest and test period lengths, the budget, and the smallest effect the design can detect. If no power check was done, put it first in the next actions. When reading results, report the number of pairs next to the interval (see M41).
- Source: Aiyou Chen, Marco Longfils, Nicolas Remy (Google), "Trimmed Match Design for Randomized Paired Geo Experiments" (2021), https://arxiv.org/pdf/2105.07060 (accessed 2026-12-07) <!-- check: the number of geos is often small | to construct an optimal | it can lead to overestimating the power -->
- Source: Jon Vaver and Jim Koehler (Google), "Measuring Ad Effectiveness Using Geo Experiments" (2011), https://services.google.com/fh/files/blogs/geo_experiments_final_version.pdf (accessed 2026-12-07) <!-- check: two distinct time periods: pretest and test | pseudo pretest and test periods -->

### M46. Every KPI needs a target set in advance, with its basis
- Principle: A KPI without a target cannot say good or bad. Targets are numerical values decided in advance as indicators of success or failure, based on past performance, similar efforts or the people accountable; if none exists, set a provisional one and revise it after the first data.
- In the report: Scorecard rows carry target_basis; a target without one is shown as a provisional target, and the goal row of the metric definitions says whether the target was set before the data.
- Source: Avinash Kaushik, "Digital Marketing and Measurement Model" (2010), https://www.kaushik.net/avinash/digital-marketing-and-measurement-model/ (accessed 2026-12-08) <!-- check: pre-determined as indicators of success or failure | a metric that helps you understand how you are doing against your objectives -->

## No original source

- Moved to a primary web source: none (T16 was dropped because no public source was found).
- Ramp-up steps for the ad learning phase: M22 holds only the platform's official criteria; no public primary source on the order of budget increases was found.
- A case of a changed ad campaign structure: no public case was found. M08 holds a statement from the search experiment context, and M07 is the next closest.
