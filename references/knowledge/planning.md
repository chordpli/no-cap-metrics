# Planning knowledge

Planning principles for turning a problem found in the metrics into next actions and an experiment plan.
Read them before writing the verdict line and the "Decision and action items" panel.
Sources are papers, official documents and standards, and free public articles; no books. Statistics and power, resource allocation and channel choice live in the neighboring files (data-driven, strategy, marketing).

## Contents

| Group | Items |
|---|---|
| 1. Defining the problem and the goal | P01–P07 |
| 2. Breaking down causes | P08–P15 |
| 3. Hypotheses and success criteria | P16–P23 |
| 4. Priority and scope | P24–P28 |
| 5. Minimum experiments | P31–P37 |
| 6. Target users and customer interviews | P39–P42 |
| 7. One-page plan and learning cycle | P43–P50 |

## 1. Defining the problem and the goal

### P01. Problem definition: a problem is the gap between the current and the target state
- Principle: Problem solving means finding and closing the gap between the current condition and the target condition. The problem, the target and the cause must rest on verifiable facts, not assumptions or interpretations, and must survive the question "How do you know that?"
- In the report: Before writing the verdict line, put each metric's current value next to its target value and write the gap as the problem statement. If the input has no target, mark it "target not set" and do not call it a problem.
- Quote: "identifying and closing gaps between current and target conditions"
- Source: Lean Enterprise Institute, "Problem Solving" (n.d.), https://www.lean.org/lexicon-terms/problem-solving/ (accessed 2026-12-05) <!-- check: identifying and closing gaps between current and target conditions | based on verifiable facts, not assumptions and interpretations | How do you know that? -->

### P02. Sequential analysis: current situation, cause, countermeasure, execution, confirmation
- Principle: The Toyota-style A3 report puts problem solving on one sheet in order: the current situation, the nature of the issue, the range of possible countermeasures, the best countermeasure, who will do what when, and evidence that the issue has actually been addressed. The left side holds the problem and current state; the right side holds the countermeasures that were reviewed, tested and chosen.
- In the report: Follow this order. The verdict line and funnel answer "current situation", the metric cards answer "nature of the issue and cause", decision and next actions answer "countermeasure and execution", and the review date and metric answer "evidence it was solved".
- Source: Lean Enterprise Institute, "A3 Report" (n.d.), https://www.lean.org/lexicon-terms/a3-report/ (accessed 2026-12-05) <!-- check: It identifies the current situation, the nature of the issue | the means (who will do what when) to put it into practice | the evidence that the issue has actually been addressed -->

### P03. Symptom and root problem: aim at the problem, not the symptom
- Principle: IHI's guide warns that teams often jump to solutions before they understand a problem well enough to know its root cause. A cause found too early may turn out to be one more symptom.
- In the report: Do not write a falling metric straight into the problem box. Check the upstream metric and the traffic mix first, and record the point where the change started.
- Quote: "What we think is the cause, however, is sometimes just another symptom."
- Source: Institute for Healthcare Improvement, "5 Whys: Finding the Root Cause" (n.d.), https://www.ihi.org/library/tools/5-whys-finding-root-cause (accessed 2026-12-05) <!-- check: The key to solving a problem is to first truly understand it | sometimes just another symptom | shifts too quickly from the problem to the solution -->

### P04. Start from the problem, not the solution: rewrite a given solution as a problem
- Principle: Work sometimes arrives with a solution or deliverable already decided. The UK government service manual says to question that solution before research and reframe it as a problem to solve: not "we need a map" but "how do we make it easier to find the nearest centre", and to agree what is outside the problem.
- In the report: Before writing a next action, write the problem it solves in one sentence. If the input already fixes a solution, check separately whether it matches the problem the metrics show and record the result.
- Quote: "interrogate that solution and reframe it as a problem to be solved"
- Source: GOV.UK Service Manual, "How the discovery phase works" (n.d.), https://www.gov.uk/service-manual/agile-delivery/how-the-discovery-phase-works (accessed 2026-12-05) <!-- check: you might be presented with a pre-defined solution | interrogate that solution and reframe it as a problem to be solved | agreeing what is not part of the problem -->

### P05. Specific goals: state how much and by when
- Principle: A goal can be tracked only when it states what to measure (the measure), how far to move it (the target) and by when (the date). Google's re:Work guide cites research that more specific goals can lead to higher performance and says an objective should be written so an observer can tell whether it was achieved.
- In the report: Write the goal of each next action in three fields: metric, target value, deadline. If the given goal lacks a number or deadline, leave the field empty and raise it as a question for the team.
- Source: Minnesota Department of Health, "Tools and Training: Objectives" (n.d.), https://www.health.mn.gov/communities/practice/resources/phqitoolbox/objectives.html (accessed 2026-12-05) <!-- check: A target is the direction we want to move the measure | attach a reasonable date -->
- Source: Google re:Work, "Set goals with OKRs" (n.d.), https://rework.withgoogle.com/intl/en/guides/set-goals-with-okrs (accessed 2026-12-05) <!-- check: more specific goals can result in higher performance | obvious to an observer whether or not an objective has been achieved -->

### P06. SMART goals: specific, measurable and time-bound
- Principle: A SMART objective is specific, measurable, achievable, relevant and time-bound. To be measurable it needs a reference number from which change can be monitored and a level to reach; the deadline should allow enough time to show results without being so far away that it encourages procrastination.
- In the report: Check each next action sentence against these five criteria. Rewrite sentences without a number or deadline, such as "improve conversion", with a metric, target value and deadline.
- Source: Minnesota Department of Health, "Tools and Training: Objectives" (n.d.), https://www.health.mn.gov/communities/practice/resources/phqitoolbox/objectives.html (accessed 2026-12-05) <!-- check: specific, measurable, achievable, relevant, and time-bound | used as a reference point from which change can be monitored | Don't encourage procrastination -->
- Source: CDC, "Developing Objectives and Evaluation Questions" (n.d.), https://www.cdc.gov/tb-programs/php/evaluation/objectives.html (accessed 2026-12-05) <!-- check: Specific, Measurable, Achievable, Relevant, and Time bound (SMART) | track progress -->

### P07. OKR: ambitious objectives, measurable key results
- Principle: In OKRs (objectives and key results), objectives are ambitious and may feel somewhat uncomfortable, and key results are measurable and easy to grade with a number. Google sets around three key results per objective, writes key results as outcomes rather than activities, and wants achievement to be obvious to an observer.
- In the report: When several next actions are bundled, put key results with numbers under one objective line. Check that someone outside the team could tell from the data alone whether each key result was met.
- Quote: "Key results should describe outcomes, not activities."
- Source: Google re:Work, "Set goals with OKRs" (n.d.), https://rework.withgoogle.com/intl/en/guides/set-goals-with-okrs (accessed 2026-12-05) <!-- check: Key results are measurable and should be easy to grade with a number | Determine around three key results per objective | obvious to an observer whether or not an objective has been achieved -->

## 2. Breaking down causes

### P08. Issue trees: find where first, then expand solutions
- Principle: An issue tree breaks a key question into sub-questions that get simpler from left to right, until each branch ends in a question a short piece of analysis can answer. A tree answers either "Why?" (a problem tree) or "How?" (a solution tree). Use the problem tree and data to pick the high-impact parts, then expand only those parts into a solution tree.
- In the report: Split the analysis in two steps. First break the key metric into components and find where the change happened; then expand cause branches for that one location only, in the metric cards.
- Source: UK Government, Implementation Profession, "Implementation Insights: Using Issues Trees" (2015), https://assets.publishing.service.gov.uk/media/5a816cd1e5274a2e8ab53eb1/Issue_Trees.pdf (accessed 2026-12-06) <!-- check: Issue trees help to break down a key issue into its smaller, component parts | simple yes/no questions -->
- Source: Untools, "Issue trees" (n.d.), https://untools.co/issue-trees/ (accessed 2026-12-05) <!-- check: Problem trees – created by answering "Why?" | Solution trees – created by answering "How?" | break down a big problem into smaller, more manageable ones -->

### P09. MECE: split with no gaps and no overlaps
- Principle: MECE (mutually exclusive and collectively exhaustive) is the rule for splitting a question in an issue tree: the sub-questions must not overlap, and together they must cover all of the original question. Start with the broad categories that make up the problem, then focus on the few parts with the most impact, chosen from data rather than from your own hypotheses.
- In the report: When splitting segments, first check that the cells add up to the total and that no user sits in two cells. If the split does not separate causes, change the criterion and split again.
- Source: UK Government, Implementation Profession, "Implementation Insights: Using Issues Trees" (2015), https://assets.publishing.service.gov.uk/media/5a816cd1e5274a2e8ab53eb1/Issue_Trees.pdf (accessed 2026-12-06) <!-- check: make sure your issue tree is MECE | there is no overlap between what they cover | cover 100% of the original question -->
- Source: Untools, "Issue trees" (n.d.), https://untools.co/issue-trees/ (accessed 2026-12-05) <!-- check: Mutually exclusive means there is no overlap | Collectively exhaustive means they cover the whole problem | This is best to base on data, rather than your own hypotheses -->

### P10. Narrow the problem by segment: turn a broad plateau into a concrete gap
- Principle: A change affects users differently depending on their characteristics, so Microsoft's experimentation platform computes the full metric set for each user segment (market, browser, app version, prior activity) to catch effects the total hides. The SOCAR team used the same move on a broad problem: "bookings have plateaued" did not show why users did not book, and splitting by entry path showed that, for the same product, the share of users reaching the payment confirmation screen differed sharply.
- In the report: When the overall metric is flat or falling, split the same conversion rate by entry path, user type or device. Put the segment with the largest gap in the problem statement together with its sample size.
- Source: Microsoft Experimentation Platform: Widad Machmouchi, Somit Gupta, Ruhan Zhang, "Patterns of Trustworthy Experimentation: During-Experiment Stage" (2021), https://www.microsoft.com/en-us/research/articles/patterns-of-trustworthy-experimentation-during-experiment-stage/ (accessed 2026-12-06) <!-- check: Treatments affect users differently depending on their characteristics | we segment the population along the different user characteristics -->
- Source: SOCAR: Lucia, "쏘카 PM의 차량 예약 퍼널 단계 개선기(feat. AB TEST)" (2022), https://tech.socarcorp.kr/product/2022/06/02/reservation-funnel-improvement-with-abtest.html (accessed 2026-12-05) <!-- check: 예약량 지표 정체 | 뾰족하게 | 출발점에 따라서 결과가 다르다고요 | 쏘카존 20% -->

### P13. Fishbone diagram: lay out causes of a result by category
- Principle: A fishbone diagram (also called an Ishikawa diagram) puts the problem statement at the head and sorts possible causes into useful categories. For each category the team asks "Why does this happen?" again and again and adds detailed causes as branches; measurement (key metrics, data collection points) is one of the default categories.
- In the report: When cause candidates branch widely, list broad categories such as product, traffic, price and measurement first, then hang detailed causes under them. Never omit the measurement error branch, and mark which branches are confirmed by data and which are guesses.
- Source: ASQ, "What is a Fishbone Diagram?" (n.d.), https://asq.org/quality-resources/fishbone (accessed 2026-12-05) <!-- check: sorting ideas into useful categories | Continue asking "Why?" | key data capture or collection points -->

### P14. 5 Whys: keep asking why past the surface cause
- Principle: The 5 Whys is the habit of asking "why" repeatedly whenever a problem occurs, to get past the obvious symptoms to the root cause. If you stop at a blown fuse when a machine halts, you replace the fuse and the failure repeats; if you keep asking, you reach the missing strainer that let metal scrap in. The point is to ask until you reach the root cause, not the number five.
- In the report: Do not end the cause explanation after one step; keep asking why from "conversion fell". Mark which steps are answered by data and which are guesses, and make the step where the reasoning ends in a guess the next thing to check.
- Quote: "The specific number five is not the point."
- Source: Lean Enterprise Institute, "5 Whys" (n.d.), https://www.lean.org/lexicon-terms/5-whys/ (accessed 2026-12-05) <!-- check: get beyond the obvious symptoms | no strainer attached | The specific number five is not the point -->

### P15. Quantitative, then qualitative: when the numbers do not show why, meet users
- Principle: Quantitative data answer "how many and how much?" but do not say why users had trouble or what to change, so researchers often add qualitative methods to explain the numbers. The Toss team met users and ran usability tests to find the cause, and learned, against their expectation, that the words "resident registration number" or "date of birth" were not the problem. The SOCAR team also ran usability tests on top of the data, with separate groups for people who had and had not used the service.
- In the report: When the data shows where but the why remains a guess, add a user interview or usability test to the next actions. Write in one line whom to meet and what to check.
- Source: Nielsen Norman Group: Raluca Budiu, "Quantitative vs. Qualitative Usability Testing" (2017), https://www.nngroup.com/articles/quant-vs-qual/ (accessed 2026-12-06) <!-- check: use qual methods to supplement quant data | How many and how much? -->
- Source: Toss, "완성 없는 이야기, 가입 과정 개선" (2023), https://toss.tech/article/signup (accessed 2026-12-05) <!-- check: 사용자를 직접 만나 원인을 찾아봤어요 | UT(Usability Test) | 예상과 다르게 -->
- Source: SOCAR: Lucia, "쏘카 PM의 차량 예약 퍼널 단계 개선기(feat. AB TEST)" (2022), https://tech.socarcorp.kr/product/2022/06/02/reservation-funnel-improvement-with-abtest.html (accessed 2026-12-05) <!-- check: 사용성 테스트 | 그룹을 분리해 진행 -->

## 3. Hypotheses and success criteria

### P16. Hypothetico-deductive method: derive predictions from a hypothesis and test them
- Principle: A hypothesis must yield implications that observation can test, and if a prediction fails, the hypothesis is falsified. Popper used the ability to make such falsifiable predictions as the line between scientific theories and other claims.
- In the report: For each cause hypothesis, write one prediction: "if this is true, the data should show X". Mark whether current data confirms or contradicts it; if it cannot be checked, move it to the experiment list.
- Source: Stephen Thornton (Stanford Encyclopedia of Philosophy), "Karl Popper" (1997, revised 2026), https://plato.stanford.edu/entries/popper/ (accessed 2026-12-05) <!-- check: testable implications which, if false, would have falsified the theory | possible to deduce consequences from it -->

### P17. Falsifiable hypotheses: write them so they can be proven wrong
- Principle: Stating an expected result is not enough; the hypothesis must be open to being proven wrong. Evidence in favour of almost any theory is easy to collect, so only a risky prediction that might have been false counts as confirmation when it holds. A claim that fits every possible result cannot be tested.
- In the report: For each hypothesis, add "we treat it as wrong if the value is X". A hypothesis that cannot get that line does not go in the hypothesis box; mark it as needing to be narrowed.
- Quote: "might conceivably have been false"
- Source: Stephen Thornton (Stanford Encyclopedia of Philosophy), "Karl Popper" (1997, revised 2026), https://plato.stanford.edu/entries/popper/ (accessed 2026-12-05) <!-- check: It is easy, he argues, to obtain evidence in favour of virtually any theory | might conceivably have been false | simply non-testable, irrefutable -->

### P18. Hypothesis template: cause, effect and rationale in one sentence
- Principle: Write an experiment hypothesis as "If [cause], then [effect], because [rationale]". A good hypothesis has three parts: a definition of the problem, a proposed solution and a result, and the problem is confirmed with qualitative and quantitative data rather than assumed. The solution should be clear without screenshots, and the result should name the metric that separates success from failure.
- In the report: Write each experiment in the next actions as one sentence: "doing X moves metric Y by at least Z, because R". If there is more than one change, split the experiment, and add the reason for the target number next to it.
- Quote: "If [CAUSE], then [EFFECT], because [RATIONALE]."
- Source: Optimizely, "Design an effective hypothesis" (n.d.), https://docs.optimizely.com/experimentation-strategy/docs/design-an-effective-hypothesis (accessed 2026-12-05) <!-- check: If [CAUSE], then [EFFECT], because [RATIONALE] | a definition of the problem, a proposed solution, and a result | understand the change without screenshots -->

### P19. Sharp hypotheses: form them after looking at the current screen and the user's context
- Principle: The more an A/B test hypothesis rests on user research and business insight, the more likely the test is to be meaningful, and the hypothesis should tie to one clearly defined goal. One Toss experiment shows the cost of skipping this: it tested "fewer choices raise conversion" and failed because the existing screen already offered fewer choices than the test variant, while a later hypothesis that started from a clear problem kept the experiment on course.
- In the report: Before proposing an experiment, write down the current screen's numbers and why users arrive at that screen. Include the hypothesis only after checking that it does not contradict the current state.
- Source: Nielsen Norman Group: Tim Neusesser, "A/B Testing 101" (2024), https://www.nngroup.com/articles/ab-testing/ (accessed 2026-12-06) <!-- check: the more this hypothesis is based on user research and business insights | directly connected to a clearly defined goal -->
- Source: Toss: Jeon Nuri, "신입 디자이너가 꼭 알아야 할 실험 설계 팁" (2026), https://toss.tech/article/45391 (accessed 2026-12-05) <!-- check: 돌아보니 가설이 모호했더라고요 | 기존안이 선택지가 더 적었던 | 명확한 문제에서 출발한 가설 -->

### P20. Declare the expected result: write the prediction before the experiment
- Principle: A hypothesis is a prediction made before running an experiment, and the criteria for success and failure are set at the same time. Preregistration in research likewise records the plan before a study starts so planned and unplanned analyses can be told apart. The same data cannot be used both to generate a hypothesis and to test it.
- In the report: Add a "value expected before the experiment" line to the experiment plan and ask for it when it is empty. If you receive results of a finished experiment with no prior prediction, mark the reading as post hoc.
- Quote: "A hypothesis is a prediction you create before running an experiment."
- Source: Optimizely, "Design an effective hypothesis" (n.d.), https://docs.optimizely.com/experimentation-strategy/docs/design-an-effective-hypothesis (accessed 2026-12-05) <!-- check: A hypothesis is a prediction you create before running an experiment | define clear criteria for success and failure -->
- Source: Center for Open Science, "Preregistration" (n.d.), https://www.cos.io/initiatives/prereg (accessed 2026-12-05) <!-- check: specifying your research plan in advance of your study | distinguish planned from unplanned work | the same data cannot be used to generate and test -->

### P22. Agree on success criteria up front: settle goals and thresholds before starting
- Principle: Set the hypothesis and the baseline that separates success from failure before running an experiment. Duolingo always forms a hypothesis first to set that baseline, and SOCAR agreed the treatment group's target number and the observation metrics with the business team in advance.
- In the report: Put the target metric, success threshold, observation metrics, duration and traffic share in a table in the experiment plan. Leave fields missing from the input empty and mark them as needing agreement.
- Source: Duolingo: Lavanya Aprameya, "Improving Duolingo, one experiment at a time" (2020), https://blog.duolingo.com/improving-duolingo-one-experiment-at-a-time/ (accessed 2026-12-05) <!-- check: establish a baseline for success or failure | Before running an experiment -->
- Source: SOCAR: Lucia, "쏘카 PM의 차량 예약 퍼널 단계 개선기(feat. AB TEST)" (2022), https://tech.socarcorp.kr/product/2022/06/02/reservation-funnel-improvement-with-abtest.html (accessed 2026-12-05) <!-- check: 실험군은 대조군 대비 22% 이상을 목표로 한다 | 관찰 지표 설정 | 실험 기간 -->

### P23. Fix the experiment length: decide the end point first
- Principle: Significance calculations for an A/B test assume the sample size was fixed in advance. Running "until a significant difference shows" makes the reported significance level meaningless, and the more often you peek and stop, the more false positives you get. So fix the sample size, and with it the end point, in advance and wait for it.
- In the report: For each experiment, state the start date and end date (or target sample size) and the decision to make on the end date (keep, change, stop). If received results come from an experiment stopped early, note in the pitfalls box not to trust the significance as reported.
- Quote: "Decide on a sample size in advance"
- Source: Evan Miller, "How Not To Run an A/B Test" (2010), https://www.evanmiller.org/how-not-to-run-an-ab-test.html (accessed 2026-12-05) <!-- check: the sample size was fixed in advance | Decide on a sample size in advance | The more you peek, the more your significance levels will be off -->

## 4. Priority and scope

### P24. Impact vs. effort matrix: rank on two axes, impact and effort
- Principle: A prioritization matrix places items on two weighted criteria, such as impact on the user and feasibility or effort, and the scale can be as simple as high or low. In the impact vs. effort version, high impact with low effort is top priority, low impact with high effort is low priority, and the other two quadrants need further team discussion.
- In the report: When there are three or more candidate next actions, build a table rating impact (size of effect on the metric) and effort (cost, difficulty) as high, medium or low. Promote one high-impact, low-effort action as the recommendation and fold the rest into alternatives.
- Source: Nielsen Norman Group: Sarah Gibbons, "Using Prioritization Matrices to Inform UX Decisions" (2018), https://www.nngroup.com/articles/prioritization-matrices/ (accessed 2026-12-06) <!-- check: two weighted criteria | impact on the user or feasibility | The scale can be as simple as high or low -->
- Source: Government of Ontario, "Impact vs. effort matrix" (2018, updated 2025), https://www.ontario.ca/page/impact-vs-effort-matrix (accessed 2026-12-05) <!-- check: high impact and low effort (top priority) | low impact and high effort (low priority) | need to be discussed further as a team -->

### P25. Theory of constraints: fix the weakest link first
- Principle: The theory of constraints treats a process as links of one chain and holds that every system has at least one bottleneck that limits its performance. Because output is limited by the throughput at the constraint, improvement starts by finding that weakest link, then getting the most out of it, subordinating the rest of the system to it, raising its capacity, and starting again when the constraint moves.
- In the report: Line up conversion rates by funnel stage and mark the single leakiest stage as the bottleneck. Put next actions on that stage first and defer proposals to grow traffic into stages before the bottleneck.
- Source: Zeynep Tuğçe Şimşit, Noyan Sebla Günay, Özalp Vayvay, "Theory of Constraints: A Literature Review" (2014), Procedia - Social and Behavioral Sciences 150, https://openaccess.marmara.edu.tr/bitstreams/6481b19f-56e3-4f1a-93d4-9b1029e74b4d/download (accessed 2026-12-06) <!-- check: every system has at least one bottleneck | limited by the rate of throughput at the constraint | the weakest link of the chain is the first step -->

### P26. Riskiest assumption first: test what is risky, not what is easy
- Principle: A new plan is a set of untested assumptions, and there are too many to test them all. Rank each by importance (if it is wrong, the plan is unlikely to succeed) and by how much evidence supports it, and test the ones that are both important and unknown first. Ash Maurya adds that choosing them by gut feel, expert opinion or a vote invites bias, and that misjudged risk wastes time and money on the wrong work.
- In the report: For each experiment candidate, mark whether the whole plan collapses if this assumption is wrong. Put experiments that test marked assumptions at the top; do not sort by ease of building.
- Quote: "Good experiments prioritize the riskiest assumptions first."
- Source: Microsoft Learn, "Test assumptions" (n.d.), module "Validate your startup idea with customers", https://learn.microsoft.com/en-gb/training/modules/validate-idea/3-test-assumptions (accessed 2026-12-06) <!-- check: both important and unknown | If it proves to be wrong, then your business is unlikely to succeed -->
- Source: LEANSTACK: Ash Maurya, "How to Systematically Prioritize and Tackle the Riskiest Assumptions in Your Business Model" (2024), https://leanspark.ai/learn/how-to-systematically-prioritize-and-tackle-the-riskiest-assumptions-in-your-business-model/ (accessed 2026-12-05) <!-- check: Good experiments prioritize the riskiest assumptions first | relying on the opinions of even so-called experts is prone to bias | Incorrect prioritization of risk is one of the top contributors to waste -->

### P28. Fast-to-test stages first: pick places you can test quickly and that matter
- Principle: Of three stages with heavy drop-off, the Toss team judged that a shared screen requiring legal review was hard to test and iterate on quickly. So they started with the intro screen, which they could test fast and which could move overall conversion more.
- In the report: When several stages have heavy drop-off, note for each the constraint that slows testing (legal review, shared modules, external dependencies). If impact is similar, recommend the stage with faster iteration as the first experiment.
- Source: Toss: Jeon Nuri, "신입 디자이너가 꼭 알아야 할 실험 설계 팁" (2026), https://toss.tech/article/45391 (accessed 2026-12-05) <!-- check: 리걸/컴플라이언스 검토 | 비교적 빠르게 실험할 수 있었고 | 전체 전환율에 더 큰 영향 -->

## 5. Minimum experiments

### P31. MVP: build only what the hypothesis needs
- Principle: Eric Ries defines the minimum viable product (MVP) as the version of a new product that lets a team collect the most validated learning about customers with the least effort; the aim is learning, not a minimal product for its own sake. A Toss designer wrote that once she told the development team experiment designs would be built to a minimum spec and polished only after validation, the friction with them disappeared.
- In the report: In each experiment proposal, pair "the hypothesis to test" with "the smallest implementation that checks only that hypothesis". Do not make building the full feature the first step.
- Source: Eric Ries, "Minimum Viable Product: a guide" (2009), https://www.startuplessonslearned.com/2009/08/minimum-viable-product-guide.html (accessed 2026-12-06) <!-- check: maximum amount of validated learning about customers with the least effort | not about creating minimal products -->
- Source: Toss, "완성 없는 이야기, 가입 과정 개선" (2023), https://toss.tech/article/signup (accessed 2026-12-05) <!-- check: 가설을 검증할 수 있는 최소한의 제품 | 최소 스펙의 디자인 -->

### P32. Concierge MVP: run it by hand before building it
- Principle: A concierge MVP replaces the parts to be automated with manual work to check first whether users want it. Users know a person is doing it, and it does not need to scale. The goal is to test before you build, recording time spent, reactions, willingness to pay and drop-off points.
- In the report: If a recommended experiment needs development time, first propose checking the same hypothesis by hand (direct outreach, manual processing, an explainer page). Write one line each on what that version can and cannot answer.
- Quote: "The objective is to test before you build."
- Source: Learning Loop, "Concierge MVP Experiment (Concierge Test)" (n.d.), https://learningloop.io/plays/concierge (accessed 2026-12-05) <!-- check: Concierge MVPs rarely scale in the long run | The objective is to test before you build | willingness to pay, and drop-off points -->

### P34. Start from the decision: ask which decision the experiment informs
- Principle: Spotify starts an experiment by asking which decision it is meant to inform and why current information is not enough to make it. A decision does not need perfect information, only enough to feel confident going one way, and this question steers the team to the least resource-intensive method.
- In the report: Before recommending an experiment, write "the decision this result will drive" and "why current data cannot drive it". If current data can drive the decision, recommend deciding without an experiment.
- Source: Spotify: Gabriella Ljunggren, Data Scientist, "Experimentation at Spotify: Three Lessons for Maximizing Impact in Innovation" (2023), https://engineering.atspotify.com/2023/8/experimentation-at-spotify-three-lessons-for-maximizing-impact-in-innovation (accessed 2026-12-05) <!-- check: What decision are we trying to inform? | least resource-intensive | just enough to feel confident -->
- Source: Spotify: Gabriella Ljunggren, Data Scientist, "Experimentation at Spotify: Three Lessons for Maximizing Impact in Innovation" (2023), https://engineering.atspotify.com/2023/8/experimentation-at-spotify-three-lessons-for-maximizing-impact-in-innovation (accessed 2026-12-05) <!-- check: Start with the decision that needs to be made | most critical pieces -->
- Quote: "What decision are we trying to inform?"

### P35. Narrow the experiment: tight audience and change make the signal visible
- Principle: Spotify strictly limited an experiment's scope and target audience and detected an effect that a global experiment would have buried. Testing a complete experience too early makes it easy to conclude wrongly that it has no value because of bugs and usability issues, so isolate individual changes and test them.
- In the report: State one target segment and one changed element in the experiment design. If a proposal bundles several changes, suggest an order for testing them one by one.
- Source: Spotify: Gabriella Ljunggren, Data Scientist, "Experimentation at Spotify: Three Lessons for Maximizing Impact in Innovation" (2023), https://engineering.atspotify.com/2023/8/experimentation-at-spotify-three-lessons-for-maximizing-impact-in-innovation (accessed 2026-12-05) <!-- check: limiting the scope and the target audience | global experiment -->
- Source: Spotify: Gabriella Ljunggren, Data Scientist, "Experimentation at Spotify: Three Lessons for Maximizing Impact in Innovation" (2023), https://engineering.atspotify.com/2023/8/experimentation-at-spotify-three-lessons-for-maximizing-impact-in-innovation (accessed 2026-12-05) <!-- check: isolate individual changes | testing a complete experience too early | false conclusion -->

### P36. Gradual rollout: start small and widen in steps
- Principle: SOCAR started an experiment with 5% of all users, reached a first conclusion, then widened to 10% and 50% while watching for harm to business metrics and to the customer service center. Duolingo also rolls out experiments gradually and monitors their effect on the platform and on learner behavior.
- In the report: State rollout stages in the plan (starting share, next share, condition to move on). For each stage, list the guardrail metrics (metrics the experiment must not harm).
- Source: SOCAR: Lucia, "쏘카 PM의 차량 예약 퍼널 단계 개선기(feat. AB TEST)" (2022), https://tech.socarcorp.kr/product/2022/06/02/reservation-funnel-improvement-with-abtest.html (accessed 2026-12-05) <!-- check: 5%로 시작한 뒤 | 단계별로 늘려가며 | CS 센터 -->
- Source: Duolingo: Lavanya Aprameya, "Improving Duolingo, one experiment at a time" (2020), https://blog.duolingo.com/improving-duolingo-one-experiment-at-a-time/ (accessed 2026-12-05) <!-- check: roll out experiments gradually | carefully monitor -->

### P37. Hypothesis hit rate: plan on most product hypotheses being wrong
- Principle: Teams are poor at judging the value of their own ideas. Microsoft's experimentation team reports that most ideas fail to move the metrics they were designed to improve: only about one third of ideas tested at Microsoft improved their target metric, and the rate is worse in domains that are not well understood.
- In the report: Do not write next actions as settled solutions. Assume they may have no effect and add the fork after the experiment: keep, change or stop.
- Source: Ron Kohavi, Alex Deng, Brian Frasca, Roger Longbotham, Toby Walker, Ya Xu, "Trustworthy Online Controlled Experiments: Five Puzzling Outcomes Explained" (2012), KDD 2012, https://exp-platform.com/Documents/puzzlingOutcomesInControlledExperiments.pdf (accessed 2026-12-06) <!-- check: most ideas fail to move the metrics | only one third of ideas tested at Microsoft improved the -->

## 6. Target users and customer interviews

### P39. JTBD: start from the job the customer is trying to get done
- Principle: Jobs to Be Done (JTBD) theory says people do not simply buy products; they "hire" them to deal with jobs that arise in their lives. Instead of demographics or product attributes, it looks for the circumstance behind the choice and its functional, social and emotional reasons.
- In the report: Rewrite a finding of low feature usage as "what job is the user trying to finish with this feature?". Add to the next actions a step to find users who currently get that job done another way.
- Source: Christensen Institute, "Jobs to Be Done Theory" (n.d.), https://www.christenseninstitute.org/theory/jobs-to-be-done/ (accessed 2026-12-05) <!-- check: people “hire” products or services when “jobs” arise in their lives | functional, social, and emotional | they pull them into their lives to make progress -->

### P40. Problem interviews: leave the solution out and ask only about the problem
- Principle: What people say they will do, and how they rate hypothetical products, predicts their behavior poorly, so ask about real past events: the critical incident technique, for example, has the participant describe the most recent time something happened. Ash Maurya adds that once you describe your idea, people protect your feelings instead of telling facts, so leave the solution out, and treat effort they went to on their own (workarounds) as a sign of a problem worth solving.
- In the report: When recommending interviews as a next action, keep any pitch of our solution out of the question list. Write in advance how many people to meet and which pattern would count as confirming the problem.
- Quote: "What did you do the last time?"
- Source: Nielsen Norman Group: Jakob Nielsen, "First Rule of Usability? Don't Listen to Users" (2001), https://www.nngroup.com/articles/first-rule-of-usability-dont-listen-to-users/ (accessed 2026-12-06) <!-- check: user speculations about future behavior | Do not believe what people say they do -->
- Source: Nielsen Norman Group, "The Critical Incident Technique in UX" (2020), https://www.nngroup.com/articles/critical-incident-technique/ (accessed 2026-12-06) <!-- check: recall and describe a time | describe the most recent time -->
- Source: LEANSTACK, "What to ask · How to Talk to Customers" (n.d.), https://leanspark.ai/playbooks/how-to-talk-to-customers/what-to-ask (accessed 2026-12-05) <!-- check: The moment you describe your idea, the interview is over | invites a polite lie | that effort is the problem worth solving -->

### P41. Order of interviews and surveys: ask why in conversation, how many in surveys
- Principle: Qualitative methods, which observe and listen to users directly, suit questions of why something happens and how to fix it. Quantitative methods such as surveys and analytics suit questions of how many and how much. In quantitative methods the kind of data collected (for example, multiple-choice answers) is fixed in advance.
- In the report: Where the why is unknown, recommend interviews instead of surveys, and lay out the order of checking hypotheses from interviews with a survey or experiment. When a survey was used to explore causes, note in the pitfalls box that its fixed options can only return causes the designers listed.
- Source: Nielsen Norman Group: Christian Rohrer, "When to Use Which User-Experience Research Methods" (2022), https://www.nngroup.com/articles/which-ux-research-methods/ (accessed 2026-12-05) <!-- check: qualitative methods are much better suited for answering questions about why | how many and how much types of questions | the kind of data collected in quantitative methods is predetermined -->

### P42. Avoid leading questions: do not plant the answer you want
- Principle: A leading question builds the hoped-for answer into its own wording, which makes a different view hard to voice. In a usability session participants tend to see the interviewer as the authority and avoid contradicting them, and they often echo the interviewer's words, so the answers come out skewed or untrue.
- In the report: When interview or survey results are used as evidence, check the question wording too. Mark positive answers obtained with leading questions as low confidence and note them in the pitfalls box.
- Source: Nielsen Norman Group: Amy Schade, "Avoid Leading Questions to Get Better Insights from Participants" (2017), https://www.nngroup.com/articles/leading-questions/ (accessed 2026-12-05) <!-- check: interject the answer we want to hear in the question itself | will not want to disagree | Leading questions result in biased or false answers -->

## 7. One-page plan and learning cycle

### P43. Lean Canvas: problem, alternatives and metrics on one page
- Principle: The Lean Canvas, created by Ash Maurya, is a one-page tool for writing down the assumptions behind an idea, block by block, starting with customer, problem and solution. In Maurya's guide, the problem box lists the customer's top one to three problems, the alternatives box records how early adopters currently address them, and the key metrics box holds three to five numbers that show whether the model works, preferring outcome metrics over output metrics.
- In the report: Bundle the decision and next actions in a one-page table. Write one line each for target customer, problem (three or fewer), current alternative, solution and metric to watch, and mark empty cells as items to confirm.
- Source: Microsoft Learn, "Test assumptions" (n.d.), module "Validate your startup idea with customers", https://learn.microsoft.com/en-gb/training/modules/validate-idea/3-test-assumptions (accessed 2026-12-06) <!-- check: the Lean Canvas as a tool for articulating assumptions | customer, problem, and solution -->
- Source: LEANSTACK: Ash Maurya, "What is a Lean Canvas?" (2024), https://leanspark.ai/learn/what-is-lean-canvas (accessed 2026-12-05) <!-- check: 1-page business modeling tool | List the top one to three problems | Document how you think your early adopters currently address these problems | Prefer outcome metrics versus output metrics -->

### P44. Action proposals: attach problem evidence to every proposed solution
- Principle: A single obstacle can have several solutions, and they do not work equally well. Collect solutions from the team but require each proposal to come with problem evidence (an insight), shortlist candidates by how well problem and solution fit, and test them with small, fast experiments. Only a few key actions drive the biggest impact, so focus there.
- In the report: For each recommended action, fill four lines: "suspected cause, the number behind it, what to do, expected result". An action missing any of the four is demoted from recommendation to alternative.
- Source: LEANSTACK: Ash Maurya, "How to Systematically Prioritize and Tackle the Riskiest Assumptions in Your Business Model" (2024), https://leanspark.ai/learn/how-to-systematically-prioritize-and-tackle-the-riskiest-assumptions-in-your-business-model/ (accessed 2026-12-05) <!-- check: requiring solution proposals to be accompanied by problem evidence | shortlisting possible solutions | there are only a few key actions that stand to drive the biggest impact -->

### P45. Owner and deadline: one person and one date per next action
- Principle: Each task has exactly one person who is ultimately accountable. GitLab calls this person the DRI (directly responsible individual), and Atlassian's pre-mortem play says every action agreed at the end should have an owner and a deadline. Assigning an owner and deadline raises the chance the action gets completed.
- In the report: Give the next actions table owner and deadline columns, and write "owner not set" when the name is unknown. If any action lacks an owner or deadline, list it at the bottom as an item to fill in at the meeting.
- Source: GitLab, "Directly Responsible Individuals (DRI)" (n.d.), https://handbook.gitlab.com/handbook/people-group/directly-responsible-individuals/ (accessed 2026-12-05) <!-- check: There should be only one person accountable for each task | often the same as the DRI -->
- Source: Atlassian, "How to Run Pre-Mortem Exercises" (n.d.), https://www.atlassian.com/team-playbook/plays/pre-mortem (accessed 2026-12-05) <!-- check: Ensure each action has an owner and a deadline | increases the chances they will be completed -->

### P46. Success metric and definition of done: write the condition for "finished" into the plan
- Principle: Knowing whether a goal was reached requires measurable milestones, and each milestone needs evidence of completion. The Scrum Guide likewise sets a Definition of Done so everyone shares one standard for when work counts as finished. Work that does not meet it is not counted as done.
- In the report: Write a success metric and a completion criterion separately for each next action. Flag actions without a completion criterion and ask that their end be set by a deadline or a deliverable.
- Quote: "Measurable milestones should include evidence of completion"
- Source: Google re:Work, "Set goals with OKRs" (n.d.), https://rework.withgoogle.com/intl/en/guides/set-goals-with-okrs (accessed 2026-12-05) <!-- check: Measurable milestones should include evidence of completion | available, credible, and easily discoverable -->
- Source: Ken Schwaber, Jeff Sutherland, "The Scrum Guide" (2020), https://scrumguides.org/scrum-guide.html (accessed 2026-12-05) <!-- check: The Definition of Done is a formal description of the state of the Increment | Work cannot be considered part of an Increment unless it meets the Definition of Done -->

### P47. PDCA: repeat plan, do, check, act
- Principle: The PDCA (plan, do, check, act) cycle is a four-step model for testing a change, and continuous improvement means running it again and again. "Do" tests the change at small scale, "check" analyzes the results and records what was learned, and if the change did not work the cycle restarts with a different plan.
- In the report: End the next actions with a "review date" and the metric to look at on that date. When results of a previous plan come in, state the degree of achievement as a number and carry what was learned into the next plan.
- Source: ASQ, "What is the Plan-Do-Check-Act (PDCA) Cycle?" (n.d.), https://asq.org/quality-resources/pdca-cycle (accessed 2026-12-05) <!-- check: Carry out a small-scale study | identify what you’ve learned | repeated again and again -->

### P48. 90-day cycle: at the end, choose one of three next moves
- Principle: A 90-day cycle opens with a cycle plan, runs about five two-week sprints, and closes with a review that picks one of pivot, persevere or pause. Because time is bounded and not every experiment fits, pick the experiments that test the riskiest assumptions first.
- In the report: Put a review point in the next actions and list the three options for that point in advance: pivot, persevere, pause. Add one line per option on which result would lead to choosing it.
- Quote: "Every 90-day cycle ends with a 3P review: Pivot, Persevere, or Pause."
- Source: LEANSTACK: Ash Maurya, "The 90-Day Validation Cycle" (2026), https://leanspark.ai/blog/90-day-validation-cycle/ (accessed 2026-12-05) <!-- check: Every 90-day cycle ends with a 3P review | roughly 5 core sprints | the ones that test your riskiest assumptions first -->

### P49. Stopping an experiment is learning: not shipping a failed hypothesis is a good decision
- Principle: Microsoft's experimentation team writes that extending an experiment that is still significantly negative after a couple of weeks has little value; failing fast and moving on to the next idea is better, and they expect to fail on most ideas. Daangn keeps telling its teams that not shipping when an experiment fails to confirm its hypothesis is a healthy decision, and Toss discards the losing variant and uses what it learned to design the next experiment.
- In the report: When experiment results fall short of the criteria, write the verdict plainly as "stop" and do not frame it as failure. Below it, add one line on what this result taught and one on the lead it gives the next experiment.
- Source: Ron Kohavi, Alex Deng, Brian Frasca, Roger Longbotham, Toby Walker, Ya Xu, "Trustworthy Online Controlled Experiments: Five Puzzling Outcomes Explained" (2012), KDD 2012, https://exp-platform.com/Documents/puzzlingOutcomesInControlledExperiments.pdf (accessed 2026-12-06) <!-- check: Failing fast and moving on to the next idea is better | trying a lot of ideas, failing on most -->
- Source: Daangn, "당근의 실험 문화는 어떻게 자리 잡았을까" (2024), https://about.daangn.com/blog/archive/%EB%8B%B9%EA%B7%BC-%EC%8B%A4%ED%97%98-%EB%AC%B8%ED%99%94-pm-%EB%8D%B0%EC%9D%B4%ED%84%B0/ (accessed 2026-12-05) <!-- check: 배포하지 않은 것이 건강한 의사결정 | 실험한 것 자체가 아까워서 -->
- Source: Toss, "완성 없는 이야기, 가입 과정 개선" (2023), https://toss.tech/article/signup (accessed 2026-12-05) <!-- check: 실험 안은 폐기하게 돼요 | 다음 실험을 설계하는 중요한 근거 -->

### P50. Pre-mortem: before starting, write what could go wrong
- Principle: A pre-mortem is a meeting held before a project starts where the team asks "what could go wrong with this project?" and each person writes answers silently. Similar answers are grouped, the team votes on the biggest threats, and each threat gets at least one action to reduce the risk. If a risk has a figure such as cost or time, record it too.
- In the report: Under each recommended action, add a box for "the most plausible reasons this action could fail" and list two or three risks visible in the data. Attach one metric to watch for each risk.
- Quote: "What could go wrong with this project?"
- Source: Atlassian, "How to Run Pre-Mortem Exercises" (n.d.), https://www.atlassian.com/team-playbook/plays/pre-mortem (accessed 2026-12-05) <!-- check: What could go wrong with this project? | pose the biggest threat to the project | at least one action item to mitigate the risk -->

## No original source

- Original sources for ICE and RICE scores: RICE uses T18 (`methods.md`). No public primary source was found for ICE, so P24 is used instead.
- The template "we believe doing A will move B by C": no public primary source was found, so the P18 template is used instead.
- The terms As-Is and To-Be: no public source defining them as planning terms was found, so the current and target conditions in P01 are used instead.
- A planning frame built on 5W1H: no public source using it as a planning frame was found.
- The term timebox for experiments: no public source was found, so P23 (fix the experiment length) is used instead.
