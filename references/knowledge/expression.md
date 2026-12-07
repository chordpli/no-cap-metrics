# Expression knowledge

Read this evidence file when writing short text: the one-line verdict, the report title, and the sentence above each chart.
Sources are papers, official documents and standards, and free public articles; no books. Techniques built to drive ads and clicks were left out. A report helps the reader make a decision, so techniques that hide or inflate the answer appear only as counterexamples.
Sentence editing lives in `writing.md`, and screen layout in `ui-ux.md`.

## Contents

| Group | Items |
|---|---|
| 1. What one line should carry | E01–E04 |
| 2. How to write one line | E05–E07 |

## 1. What one line should carry

### E01. Conclusion and number in the title: write what happened, not a label
- Principle: Tan, Lee and Pang ran a wording experiment on Twitter. They compared pairs of tweets posted by the same author with the same URL, which holds topic and author constant. Within these pairs, the more informative wording got more retweets, and greater length (a rough proxy for informativeness) also helped. The study covers tweets only; it does not test titles or headings.
- In the report: The report applies this result to titles; that step is the skill's own extension, not a finding of the study. Report titles and section titles carry the conclusion and a number, not only the metric name ("Sign-ups rose 12% while D7 retention fell 4 pp" instead of "Weekly metrics"). Numbers are written as macros so the checker recomputes them.
- Source: Chenhao Tan, Lillian Lee, Bo Pang, "The effect of wording on message propagation: Topic- and author-controlled natural experiments on Twitter" (2014), https://arxiv.org/pdf/1405.1438 (accessed 2026-12-05) <!-- check: Informativeness helps | length helps -->

### E03. Do not hide the answer: no teaser titles in a report
- Principle: Clickbait headlines give cues that point ahead to the content but hold back the answer, so readers click to fill the gap in what they know (the "curiosity gap"). A report exists to support a decision, so it does not use this technique.
- In the report: No titles that leave a question hanging, such as "Conversion rate: what happened?". The verdict and chart titles state the answer in the first line.
- Source: Abhijnan Chakraborty, Bhargavi Paranjape, Sourya Kakarla, Niloy Ganguly, "Stop Clickbait: Detecting and Preventing Clickbaits in Online News Media" (2016), https://arxiv.org/pdf/1610.09786 (accessed 2026-12-05) <!-- check: Curiosity Gap | fill the knowledge gap -->

### E04. Try it in one line: writing exposes gaps in your thinking
- Principle: Paul Graham argues that writing about a topic usually reveals you understood it less well than you believed. Turning an idea into words checks whether it is precise and whether it is complete.
- In the report: After step 5, draft the verdict as one sentence first. If it will not fit in one sentence, the judgment is not settled yet, so go back to step 5.
- Source: Paul Graham, "Putting Ideas into Words" (2022), https://paulgraham.com/words.html (accessed 2026-12-05) <!-- check: Putting ideas into words is a severe test | know it as well as you thought -->

## 2. How to write one line

### E05. Short titles: shorter titles went with more citations
- Principle: Among the 20,000 most cited papers of each year from 2007 to 2013, papers with shorter titles received more citations. The association is weak: Kendall's tau was -0.07 in 2010 (N = 15,395) and below -0.042 in each year. After adjusting for the journal, the link was weaker and absent for 2011 to 2013. The authors suggest that short titles may be easier to understand, but only as a hypothesis, and the data do not show that a shorter title causes more citations.
- In the report: Keep the one-line verdict within 60 characters and the sentence above a chart within one line. Move qualifiers such as period and unit down to the caption.
- Source: Adrian Letchford, Helen Susannah Moat, Tobias Preis, "The advantage of short paper titles" (2015), DOI 10.1098/rsos.150266, section "2. Results", https://pmc.ncbi.nlm.nih.gov/articles/PMC4555861/ (accessed 2026-12-05) <!-- check: papers with shorter titles receive more citations | easier to understand | top 20 000 most highly cited papers | 15 395 -->

### E06. A common frame with one unusual word: the shape of memorable lines
- Principle: Memorable movie quotes tend to pick less common words while resting on common sentence structures. People in the pilot study felt that memorable quotes use a distinctive turn of phrase and touch on general themes that apply beyond the film.
- In the report: Write the verdict in a familiar frame such as "Stop X and do Y first", and fill the slots with words only this report has (metric names, numbers). Do not create novelty with decorative words.
- Source: Cristian Danescu-Niculescu-Mizil et al., "You had me at hello: How phrasing affects memorability" (2012), https://arxiv.org/pdf/1203.6360 (accessed 2026-12-05) <!-- check: memorable quotes use less common word choices | scaffolding of common syntactic patterns | distinctive turn of phrase | general themes -->
- Quote: "built upon a scaffolding of common syntactic patterns"

### E07. One sentence above the chart: state the finding, not a label
- Principle: In a crowdsourced study of line charts, readers took the feature named in the caption as their takeaway when the chart also made that feature stand out. When the caption named a feature the chart barely showed, readers fell back on what stood out in the chart. A sentence above a chart works when it states the finding the chart itself makes visible.
- In the report: The sentence above a chart states what the chart shows ("WAU grew for 6 weeks, but 91% of that growth came from new users"), not a label like "WAU trend". If the chart does not support the sentence, rewrite the sentence.
- Source: Dae Hyun Kim, Vidya Setlur and Maneesh Agrawala, "Towards Understanding How Readers Integrate Charts and Captions: A Case Study with Line Charts" (2021), CHI 2021, https://par.nsf.gov/servlets/purl/10292826 (accessed 2026-12-06) <!-- check: doubly emphasized high-prominence feature as the takeaway | readers rely on the chart -->

## No original source

- Effect size of headline experiments (click-through differences from A/B tests of title wording): no public controlled experiment on report titles was found. The closest controlled study is the E01 source, and it tests tweet wording, not titles.
