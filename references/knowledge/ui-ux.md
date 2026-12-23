# UI/UX knowledge

Evidence that `no-cap-metrics` reads when it lays out the report page and interprets UX metrics.
Groups 1 to 5 and 8 to 10 are screen rules that make a one-file HTML report readable at a glance; groups 6 and 7 cover reading UX metrics and usability evidence.
Sources are papers, official documents and standards, and free public articles; no books. Writing style and experiment statistics live in other knowledge files.

## Contents

| Group | Items |
|---|---|
| 1. First screen and information order | U01–U08 |
| 2. Visual hierarchy and emphasis | U09–U16 |
| 3. Grouping, white space and alignment | U17–U24 |
| 4. Color and accessibility | U25–U28, U79 |
| 5. Tables and charts | U29–U36, U76, U78, U80 |
| 6. Reading UX metrics | U37–U44, U77 |
| 7. Qualitative evidence and bias | U45–U51 |
| 8. Honest charts | U53–U60, U75 |
| 9. Color system | U62–U72 |
| 10. Filtering and state | U73–U74 |

## 1. First screen and information order

### U01. Inverted pyramid: put the most important thing first, then descend
- Principle: Lead with the most important information and follow it with the rest in decreasing order of importance. Readers who stop after the opening still leave with the point, and because importance falls toward the end, the text is easy to trim.
- In the report: The verdict line, the three number cards and the decision box sit on the first screen. The funnel (step-by-step conversion flow), metric cards and evidence list follow below in order of importance. Calculations and raw data go into sections that expand on request.
- Source: Amy Schade, Nielsen Norman Group, "Inverted Pyramid: Writing for Comprehension" (2018), https://www.nngroup.com/articles/inverted-pyramid/ (accessed 2026-12-05) <!-- check: Start content with the most important piece of information | the article can easily be trimmed -->
- Quote: "Start content with the most important piece of information"

### U02. Scanning: readers scan before they read
- Principle: In Nielsen's web reading studies, 79% of test users always scanned a new page and only 16% read word by word. Headings, large type, bold text, bulleted lists and captions help scanning.
- In the report: Each section gets a heading that states its content, and each paragraph holds one idea. Key words and figures are bold so a reader who only scans still catches the verdict and the numbers.
- Source: Jakob Nielsen, Nielsen Norman Group, "How Users Read on the Web" (1997), https://www.nngroup.com/articles/how-users-read-on-the-web/ (accessed 2026-12-05) <!-- check: 79 percent of our test users always scanned | only 16 percent read word-by-word -->
- Source: John Morkes, Jakob Nielsen, Nielsen Norman Group, "Concise, SCANNABLE, and Objective: How to Write for the Web" (1997), https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/ (accessed 2026-12-05) <!-- check: Elements that enhance scanning include | 15 participants -->

### U03. F-pattern: the eye starts at the top left
- Principle: People scanning web text often read across the top first, move down a little and read across again, then run down the left edge, tracing an F shape. Important content therefore belongs in the first two paragraphs and at the top left.
- In the report: The verdict line sits at the top left of the page, with the number cards in one row right below it. All section headings align to the left edge so the downward scan catches them.
- Source: Kara Pernice, Nielsen Norman Group, "F-Shaped Pattern of Reading on the Web: Misunderstood, But Still Relevant (Even on Mobile)" (2017), https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/ (accessed 2026-12-05) <!-- check: Users first read in a horizontal movement | Include the most important points in the first two paragraphs -->

### U04. Dashboard: gather the key figures on one screen
- Principle: A dashboard collects several visualizations on one page so people can see the state at a glance and act on it. Pie charts and gauges encode quantity as area and angle, which is hard to read quickly and accurately, and 3D charts distort shapes so values are harder to read. Charts that compare by length, such as bar charts, are reliable.
- In the report: The verdict line, number cards and decision box fit on one screen without scrolling. Line and bar charts replace gauges, pie charts and 3D bars, and a table is used where numbers and text matter more than shape.
- Source: Page Laubheimer, Nielsen Norman Group, "Dashboards: Making Charts and Graphs Easier to Understand" (2017), https://www.nngroup.com/articles/dashboards-preattentive/ (accessed 2026-12-05) <!-- check: presented in a single-page view that imparts at-a-glance information | Bar charts are a reliable means of representing quantitative data | 3D bar charts are also more difficult to properly interpret -->
- Quote: "presented in a single-page view that imparts at-a-glance information"

### U05. Overview first, details on demand: show the whole, then let readers drill in
- Principle: Shneiderman summarized the order for working with visualizations as the Visual Information Seeking Mantra: overview first, zoom and filter, then details on demand.
- In the report: The funnel section opens with a figure that shows all steps in one row. The per-step table and per-segment (user group) values sit below it in an expandable section.
- Source: Ben Shneiderman, "The Eyes Have It: A Task by Data Type Taxonomy for Information Visualizations" (1996), https://www.cs.umd.edu/~ben/papers/Shneiderman1996eyes.pdf (accessed 2026-12-05) <!-- check: Visual Information Seeking Mantra | overview first, zoom and filter, then details on demand -->
- Quote: "overview first, zoom and filter, then details on demand"

### U06. Progressive disclosure: show only what is needed at first
- Principle: Show a few of the most important options at first and reveal the specialized ones only when the user asks. Most users can finish their work without dealing with the added complexity, so the interface is easier to learn and less error-prone.
- In the report: Formulas, raw data tables, queries and notes on excluded data are folded into `<details>`, leaving only the numbers used for the verdict on the default view. Each folded section's summary says what is inside.
- Source: Jakob Nielsen, Nielsen Norman Group, "Progressive Disclosure" (2006), https://www.nngroup.com/articles/progressive-disclosure/ (accessed 2026-12-05) <!-- check: Initially, show users only a few of the most important options | easier to learn and less error-prone -->

### U07. Hick's law: more choices slow the decision
- Principle: The more numerous and complex the choices, the longer a decision takes. Nielsen Norman Group adds that other design techniques can keep a long list usable, and Laws of UX advises highlighting the recommended option so users are not overwhelmed.
- In the report: The decision box shows one recommendation prominently, with alternatives smaller below it or folded away. The next-action list also puts the one thing to do now first. The role chips show "All" and the four main roles first; the other five open in the same row when the reader clicks the "5 more roles" chip.
- Source: Nielsen Norman Group: Katie Sherwin, "Hick's Law: Designing Long Menu Lists" (video, 2018), https://www.nngroup.com/videos/hicks-law-long-menus/ (accessed 2026-12-06) <!-- check: the more choices you present to your users, the longer it takes them to reach a decision | combining Hick’s Law with other design techniques -->
- Source: Jon Yablonski, Laws of UX, "Hick's Law" (n.d.), https://lawsofux.com/hicks-law/ (accessed 2026-12-05) <!-- check: increases with the number and complexity of choices | highlighting recommended options -->
- Quote: "Minimize choices when response times are critical to decrease decision time."

### U08. Serial position effect: the first and last items are remembered best
- Principle: Items near the start and end of a list get the most attention. Nielsen Norman Group reports that in surveys the options near the beginning and end are chosen most often, because of the primacy and recency effects. Laws of UX turns this into layout advice: put key items at the start or end and the least important ones in the middle.
- In the report: Next actions, interpretation pitfalls and metric cards are listed from the largest effect on the verdict down. The most important item is never buried in the middle of a list.
- Source: Nielsen Norman Group: Tanner Kohler, "10 Survey Challenges and How to Avoid Them" (2023), https://www.nngroup.com/articles/10-survey-challenges/ (accessed 2026-12-06) <!-- check: The options near the beginning and end of a list tend to be the most likely to be chosen | primacy and recency effects -->
- Source: Jon Yablonski, Laws of UX, "Serial Position Effect" (n.d.), https://lawsofux.com/serial-position-effect/ (accessed 2026-12-05) <!-- check: best remember the first and last items in a series | Placing the least important items in the middle -->

## 2. Visual hierarchy and emphasis

### U09. Visual hierarchy: make things stand out only as much as they matter
- Principle: A clear visual hierarchy guides the eye to the most important elements on the page. Hierarchy is built with color and contrast, size and grouping; if everything is contrasted, nothing stands out.
- In the report: Screen elements fall into three tiers. Tier 1 is the verdict line and the values on the number cards; tier 2 is section headings and changes; tier 3 is labels, sample sizes and sources. Tiers differ in weight and color intensity, not only in size.
- Source: Kelley Gordon, Nielsen Norman Group, "Visual Hierarchy in UX: Definition" (2021), https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ (accessed 2026-12-05) <!-- check: guides the eye to the most important elements on the page | If everything is contrasted, then nothing stands out -->

### U10. Emphasize by de-emphasizing: soften the surroundings so the key item stands out
- Principle: Visual hierarchy guides the eye to the most important elements, and Nielsen Norman Group names color and contrast, scale and grouping as its tools: color makes some elements advance and others recede. Refactoring UI applies this to text: do not rely on font size alone, push less important text back with a lighter color, and keep text colors to two or three (dark for primary, grey for secondary, lighter grey for tertiary).
- In the report: If a number card's value gets lost, lighten the label, unit, border and background before enlarging the value. Not every number is made bold and red.
- Source: Nielsen Norman Group: Kelley Gordon, "Visual Hierarchy in UX: Definition" (2021), https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ (accessed 2026-12-06) <!-- check: guides the eye to the most important elements on the page | variations in color and contrast, scale, and grouping | appear to advance and others to recede -->
- Source: Adam Wathan, Steve Schoger, Refactoring UI (Medium), "7 Practical Tips for Cheating at Design" (2018), https://medium.com/refactoring-ui/7-practical-tips-for-cheating-at-design-40c736799886 (accessed 2026-12-05) <!-- check: relying too much on font size to control your hierarchy | A grey for secondary content -->

### U11. Von Restorff effect: the one that differs is remembered
- Principle: When several similar items are present, the one that differs from the rest is most likely to be remembered. In a free-recall study, a word from a different category among category members was remembered better, and tended to be recalled first. Laws of UX advises restraint in emphasis so emphasized items do not compete.
- In the report: Of the three number cards, only the one that decided the verdict gets a different color or border. The other cards keep the same look.
- Source: Anat Elhalal, Eddy J. Davelaar, Marius Usher, "The role of the frontal cortex in memory: an investigation of the Von Restorff effect" (2014), Frontiers in Human Neuroscience, https://pmc.ncbi.nlm.nih.gov/articles/PMC4073090/ (accessed 2026-12-06) <!-- check: better memory for semantic isolates | The isolate item tends to be recalled first -->
- Source: Jon Yablonski, Laws of UX, "Von Restorff Effect" (n.d.), https://lawsofux.com/von-restorff-effect/ (accessed 2026-12-05) <!-- check: differs from the rest is most likely to be remembered | Use restraint when placing emphasis -->
- Quote: "the one that differs from the rest is most likely to be remembered"

### U12. Highlighting: bring a few marks forward and push the rest back
- Principle: Highlighting changes a property such as the color or stroke of some data marks so they stand out. It works in two directions: amplify the marks to highlight, or deamplify the rest so they recede. Reserve saturated colors for the most important data points and annotations and leave the rest grey.
- In the report: In charts, only the bars or lines used for the verdict get color and outline; the rest drop to grey. Emphasis in body text is bold only, and if bold shows up in every paragraph, keep it only where it bears directly on the verdict.
- Source: data.europa.eu academy, "Visual annotations: highlights" (2023), https://data.europa.eu/apps/data-visualisation-guide/visual-annotations-highlights (accessed 2026-12-05) <!-- check: deamplify visual properties to dehighlight data marks | stroke of visual elements -->
- Source: data.europa.eu academy, "Colour: guidelines" (2023), https://data.europa.eu/apps/data-visualisation-guide/colour-guidelines (accessed 2026-12-05) <!-- check: reserve them only for the most important data points and annotations | If everything has a colour, nothing stands out -->

### U13. Preattentive attributes: visual properties seen before you look for them
- Principle: Preattentive attributes such as length, area, angle, 2D position and color are perceived quickly, without fully engaging attention. Among lines of equal length, one longer line pops out without a search. Color and shape are weak at conveying quantity but can separate categories.
- In the report: In the metric table, only cells outside the threshold change color and weight so the eye goes there first. Series are separated with both color and shape (redundant encoding) so they stay distinct if one cue is missed.
- Source: Page Laubheimer, Nielsen Norman Group, "Dashboards: Making Charts and Graphs Easier to Understand" (2017), https://www.nngroup.com/articles/dashboards-preattentive/ (accessed 2026-12-05) <!-- check: without fully engaging their attention | color and shape are preattentive cues -->
- Quote: "people perceive very quickly, without fully engaging their attention"

### U14. Remove clutter: elements not used for the decision are noise
- Principle: Cut chartjunk, the elements that pull attention away from the data. With data labels in place, axes and grid lines can go. In tables, heavy grid lines make scanning harder, and faint lines are enough to separate the header from the data rows.
- In the report: Decorative icons, background patterns and repeated unit labels that play no part in the verdict are removed. Tables keep only faint horizontal rules.
- Source: Kate Moran, Nielsen Norman Group, "Clutter-Free: One of the 3 Cs for Better Charts" (2022), https://www.nngroup.com/articles/clutter-charts/ (accessed 2026-12-05) <!-- check: Cut out the chartjunk | simply use data labels -->
- Source: data.europa.eu academy, "Table design: clutter" (2023), https://data.europa.eu/apps/data-visualisation-guide/table-design-clutter (accessed 2026-12-05) <!-- check: grids can make scanning tables harder | Faint grid lines can help distinguish -->

### U15. Values over labels: the data leads and the label supports
- Principle: A clean screen needs less clutter. Nielsen Norman Group, following Tufte, calls any element that is not needed chartjunk, and shows that once data labels give the values, the axis and grid lines become redundant and can go. SSW gives the same rule for labels: remove or de-emphasize them whenever the meaning is clear without them.
- In the report: On number cards, the value is the largest element and the metric name sits above it, small and light. Instead of `Conversion: 3.2%`, the description is attached to the value as one unit, as in `Checkout conversion 3.2%`.
- Source: Nielsen Norman Group: Kate Moran, "Clutter-Free: One of the 3 Cs for Better Charts" (2022), https://www.nngroup.com/articles/clutter-charts/ (accessed 2026-12-06) <!-- check: since the data labels render them redundant | any visual element that isn’t really necessary -->
- Source: SSW, "Do you avoid unnecessary labels?" (n.d.), https://www.ssw.com.au/rules/avoid-labels (accessed 2026-12-05) <!-- check: removal or de-emphasis of labels whenever possible | minimizing clutter -->

### U16. Squint test: squint and see what remains
- Principle: Squinting at a screen or blurring it slightly reveals what is emphasized and what reads as grouped. Even without legible text, you can check that the intended element stands out most and that nothing unexpected does.
- In the report: On the finished page, assume the text is unreadable and check what size, weight and color alone bring forward. If anything other than the verdict line and number cards pops out first, tone that element down.
- Source: Kelley Gordon, Nielsen Norman Group, "Visual Hierarchy in UX: Definition" (2021), https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ (accessed 2026-12-05) <!-- check: squint or apply a slight blur to the design | uncovers the underlying hierarchy -->

## 3. Grouping, white space and alignment

### U17. Proximity: things placed close together read as one group
- Principle: Elements near each other are perceived as related, and elements far apart read as separate groups. Using white space to join or separate elements is the key to conveying meaningful groups.
- In the report: Inside a number card, the value, change, sample size and confidence sit together as one block, and the gap between cards is wider. Chart notes and annotations sit directly below the chart.
- Source: Aurora Harley, Nielsen Norman Group, "Proximity Principle in Visual Design" (2020), https://www.nngroup.com/articles/gestalt-proximity/ (accessed 2026-12-05) <!-- check: Design elements near each other are perceived as related | whitespace to either unite or separate elements -->

### U18. Similarity: things that look alike read as the same kind
- Principle: Elements that share visual traits such as color, shape or size are perceived as related. Clear visual rules for each element type, applied consistently, make the interface easy to understand.
- In the report: All metric cards use the same template (same positions and font sizes for value, change and sample size). Each color has one meaning and keeps it across the whole page.
- Source: Aurora Harley, Nielsen Norman Group, "Similarity Principle in Visual Design" (2020), https://www.nngroup.com/articles/gestalt-similarity/ (accessed 2026-12-05) <!-- check: sharing the same color, shape, or size | Clear, consistently applied visual rules -->

### U19. Common region and connectedness: what shares a container is one group
- Principle: Elements inside the same boundary are perceived as related, and this cue is strong enough to override other grouping principles such as proximity and similarity. Elements joined by a line or arrow also look more related than unconnected ones.
- In the report: A metric's value, chart and interpretation go in one card, and different metrics never share a card. Ordered items such as funnel steps are joined with a line.
- Source: Aurora Harley, Nielsen Norman Group, "The Principle of Common Region: Containers Create Groupings" (2020), https://www.nngroup.com/articles/common-region/ (accessed 2026-12-05) <!-- check: elements within the same boundary are perceived as related | can overpower other grouping principles such as proximity or similarity -->
- Source: Jon Yablonski, Laws of UX, "Law of Uniform Connectedness" (n.d.), https://lawsofux.com/law-of-uniform-connectedness/ (accessed 2026-12-05) <!-- check: Elements that are visually connected are perceived as more related | tangible connecting reference -->

### U20. Group with spacing: use white space before lines
- Principle: Create groups with white space alone where possible. Many borders make a design busy and cluttered; to separate elements, try a box shadow, a different background color or extra spacing first.
- In the report: Spacing between cards is wider than the padding inside a card, and spacing between sections is wider than spacing between cards. Before drawing a line between sections or cards, try spacing and a light background color.
- Source: Aurora Harley, Nielsen Norman Group, "The Principle of Common Region: Containers Create Groupings" (2020), https://www.nngroup.com/articles/common-region/ (accessed 2026-12-05) <!-- check: using whitespace alone to create clear groupings | busy, cluttered designs -->
- Source: Adam Wathan, Steve Schoger, Refactoring UI (Medium), "7 Practical Tips for Cheating at Design" (2018), https://medium.com/refactoring-ui/7-practical-tips-for-cheating-at-design-40c736799886 (accessed 2026-12-05) <!-- check: Use fewer borders | Add extra spacing -->

### U21. Alignment: left-align text
- Principle: Left-aligned text is almost always the easiest to read. Centering long blocks of text makes each line start at a different place, which adds reading effort.
- In the report: The left edges of the verdict line, section headings and cards line up on one vertical. Body text and text inside cards are left-aligned, and long text is never centered.
- Source: WebAIM, "Text/Typographical Layout" (n.d.), https://webaim.org/techniques/textlayout/ (accessed 2026-12-05) <!-- check: Left-aligned text is almost always the easiest to read | Long blocks of centered text -->

### U22. Right-align numbers: digits must line up to compare
- Principle: Numbers are easiest to compare when right-aligned, and text is easiest to scan when left-aligned. Within a column, use the same rounding and number of significant digits so the numbers line up.
- In the report: Numeric table columns are right-aligned with the same number of decimals within each column. Text columns stay left-aligned.
- Source: data.europa.eu academy, "Table design: scannability" (2023), https://data.europa.eu/apps/data-visualisation-guide/table-design-scannability (accessed 2026-12-05) <!-- check: Comparing numbers is easiest when they are aligned to the right | same rounding and amount of significant digits -->
- Quote: "columns containing numbers should be aligned right"

### U23. Headed sections: give every section a visible heading
- Principle: Headings, large type, bold text, lists and captions help scanning. Overusing bordered boxes to separate sections clutters the screen; when white space alone shows the groups, the result is less busy.
- In the report: The funnel, metric cards, interpretation pitfalls and evidence list each get a heading larger and bolder than body text. If a section cannot get a fitting heading, the grouping is wrong, so regroup it.
- Source: John Morkes, Jakob Nielsen, Nielsen Norman Group, "Concise, SCANNABLE, and Objective: How to Write for the Web" (1997), https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/ (accessed 2026-12-05) <!-- check: Elements that enhance scanning include headings | bulleted lists -->
- Source: Aurora Harley, Nielsen Norman Group, "The Principle of Common Region: Containers Create Groupings" (2020), https://www.nngroup.com/articles/common-region/ (accessed 2026-12-05) <!-- check: Caution: Overuse Creates Clutter | using whitespace alone to create clear groupings -->

### U24. Chunking: group content, but do not treat it as a count limit
- Principle: Presenting content in small chunks makes scanning easier and improves comprehension and memory. Miller's 1956 paper found that immediate memory is limited by the number of chunks rather than the amount of information, and that recoding items into larger chunks lets the same span hold more. Miller's law (working memory holds about 7±2 items) should not be used to justify unnecessary design limits, and memory capacity varies by person and context.
- In the report: When there are many metrics, they are split into meaningful groups, such as funnel steps, each with a group heading. Reference material such as the evidence table stays in one table rather than being cut at seven rows.
- Source: Kate Moran, Nielsen Norman Group, "How Chunking Helps Content Processing" (2016), https://www.nngroup.com/articles/chunking/ (accessed 2026-12-05) <!-- check: Presenting content in chunks makes scanning easier | improve their ability to comprehend and remember it -->
- Source: Jon Yablonski, Laws of UX, "Miller's Law" (n.d.), https://lawsofux.com/millers-law/ (accessed 2026-12-05) <!-- check: to justify unnecessary design limitations | short-term memory capacity will vary per individual -->
- Source: George A. Miller, "The Magical Number Seven, Plus or Minus Two: Some Limits on our Capacity for Processing Information" (1956), DOI 10.1037/h0043158, http://psychclassics.yorku.ca/Miller/ (accessed 2026-12-07) <!-- check: Immediate memory is limited by the number of items | the memory span is a fixed number of chunks -->

## 4. Color and accessibility

### U25. Use color sparingly: only as much as can be taken in at a glance
- Principle: Keep non-data, non-text elements grey and reserve bright, saturated colors for the most important data and annotations. If everything has a color, nothing stands out. For an interface that is not complex, the advice is to limit color to about two primary and two secondary colors.
- In the report: Background and text are neutral, and meaningful colors are limited to roughly good, bad, caution and highlight. Saturated colors appear only on the verdict line and the number that decided it.
- Source: data.europa.eu academy, "Colour: guidelines" (2023), https://data.europa.eu/apps/data-visualisation-guide/colour-guidelines (accessed 2026-12-05) <!-- check: Make grey our best friend | reserve them only for the most important data points and annotations -->
- Source: Kelley Gordon, Nielsen Norman Group, "Visual Hierarchy in UX: Definition" (2021), https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ (accessed 2026-12-05) <!-- check: limit your color use to 2 primary and 2 secondary colors | less-saturated colors can be used for items of lesser importance -->

### U26. Never rely on color alone: color only reinforces what is already said
- Principle: Do not use color as the only visual means of conveying information, indicating an action or distinguishing an element. Adding another cue with the same meaning, such as shape or text (double encoding), keeps the content readable for people who cannot tell colors apart, on monochrome displays and in black-and-white print.
- In the report: Changes on number cards carry `+` and `-` signs and up or down arrows along with color. Chart series differ in lightness more than in hue, and each series name is written next to its line.
- Source: W3C, "Understanding Success Criterion 1.4.1: Use of Color" (n.d.), https://www.w3.org/WAI/WCAG21/Understanding/use-of-color.html (accessed 2026-12-05) <!-- check: Color is not used as the only visual means of conveying information | Use information in addition to color, such as shape or text -->
- Source: data.europa.eu academy, "Double encoding" (2023), https://data.europa.eu/apps/data-visualisation-guide/double-encoding (accessed 2026-12-05) <!-- check: Not relying on colour alone as a channel | survive printing in black and white -->
- Quote: "Use information in addition to color, such as shape or text"

### U27. Contrast: at least 4.5:1 between text and background
- Principle: WCAG (Web Content Accessibility Guidelines) requires a contrast ratio of at least 4.5:1 between text and background, relaxed to 3:1 for large text (18 point and up, or 14 point bold). Good contrast helps people with visual impairments and also helps in low light and on older screens.
- In the report: Not only body text but also small grey text such as labels, sample sizes and sources gets at least 4.5:1 against the background. Text on colored card backgrounds has its contrast recalculated.
- Source: Stripe, "Designing accessible color systems" (2019), https://stripe.com/blog/accessible-color-systems (accessed 2026-12-05) <!-- check: Color contrast is an important aspect of accessibility | low-light environments or older screens -->
- Source: W3C, "Understanding Success Criterion 1.4.3: Contrast (Minimum)" (n.d.), https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html (accessed 2026-12-05) <!-- check: has a contrast ratio of at least 4.5:1 | 18 point text or 14 point bold text -->

### U28. Color vision deficiency: stay readable in greyscale
- Principle: When choosing colors, consider color vision deficiency and low vision. Checking that a chart still makes sense in greyscale exposes places that depend on color alone, and it also helps users who print in black and white.
- In the report: Pass and fail, rise and fall are distinguished by text labels or icon shapes as well as color. Check that the verdict and statuses still read when the page is switched to greyscale.
- Source: Government Analysis Function (UK), "Data visualisation: colours" (2026), https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-colours-in-charts/ (accessed 2026-12-05) <!-- check: Consider low vision and colour blindness | check your charts can be understood in greyscale -->
- Source: W3C, "Understanding Success Criterion 1.4.1: Use of Color" (n.d.), https://www.w3.org/WAI/WCAG21/Understanding/use-of-color.html (accessed 2026-12-05) <!-- check: Not everyone sees colors or sees them the same way | such as shape or text -->

### U79. Highlight only what needs attention: traffic lights fail when everything is colored
- Principle: When every item carries a color, nothing stands out, and red against green is lost on many color-blind readers. Keep colors subdued and neutral and use one accent only for the items that need action, always with a shape or a word.
- In the report: The scorecard has no status dots. Red appears only on the bad side (below the floor, or a signal in the bad direction) and always with a glyph and a word.
- Source: Stephen Few, "Common Pitfalls in Dashboard Design" (2006), https://www.perceptualedge.com/articles/Whitepapers/Common_Pitfalls.pdf (accessed 2026-12-08) <!-- check: When everything is visually prominent, nothing stands out | It is best to keep colors subdued and neutral -->

## 5. Tables and charts

### U29. Data-ink ratio: show all the data with less ink
- Principle: Tufte introduced the data-ink ratio (ink used to draw data divided by total ink) and argued that non-data ink should be removed, within reason. Axes and grid lines can be noise depending on context, and they can go when data labels show the values.
- In the report: Non-data ink such as heavy grid lines, background patterns and 3D effects goes first. When a bar chart drops its axis, each bar carries its value so the length can still be read.
- Source: data.europa.eu academy, "Chart junk and data ink: origins" (2023), https://data.europa.eu/apps/data-visualisation-guide/chart-junk-and-data-ink-origins (accessed 2026-12-05) <!-- check: The data ink ratio is the proportion of the ink | should be removed, within reason -->
- Source: Kate Moran, Nielsen Norman Group, "Clutter-Free: One of the 3 Cs for Better Charts" (2022), https://www.nngroup.com/articles/clutter-charts/ (accessed 2026-12-05) <!-- check: Edward Tufte, the Data-Ink Ratio, and Chartjunk | simply use data labels -->

### U30. Direct labeling: name the data next to it instead of in a legend
- Principle: A separate color legend makes readers look back and forth between chart and legend, which hampers reading, and it fails for people with color vision deficiency and in black-and-white print. Writing names directly next to the data (direct labeling) removes the problem, though labels overlap when elements are dense.
- In the report: Line charts carry the series name and last value at the end of each line, and the legend box goes. When points are too dense for labels, only the values used in the verdict get labels.
- Source: data.europa.eu academy, "Direct labelling" (2023), https://data.europa.eu/apps/data-visualisation-guide/direct-labelling (accessed 2026-12-05) <!-- check: look back and forth between the chart and the legend | without creating overlapping text -->

### U31. Compare like with like: compare the same units
- Principle: Compare things at the same level. Placing regional values next to a national average lets the average hide the spread among regions, and the conclusion can flip compared with a region-to-region comparison.
- In the report: A number card always shows the prior-period value or the target next to the value. Before comparing two periods, check that period length, aggregation unit and denominator definition match, and recalculate if they do not.
- Source: data.europa.eu academy, "Comparing apples to oranges" (2023), https://data.europa.eu/apps/data-visualisation-guide/comparing-apples-to-oranges (accessed 2026-12-05) <!-- check: this chart is comparing apples to oranges | The country averages are hiding a wide range -->

### U32. Small multiples: place small charts with the same frame side by side
- Principle: A chart cluttered with many lines can be split into small multiples (several small charts drawn on the same frame, also called panel charts) so each line can be seen on its own. All panels need the same y-axis scale to avoid misreading, and the text tends to get small.
- In the report: Trends by segment or channel are laid out as several small charts on one screen rather than behind tabs. Axis ranges and sizes are the same in every panel.
- Source: Government Analysis Function (UK), "Data visualisation: charts" (n.d.), https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/ (accessed 2026-12-05) <!-- check: These allow a user to see all the lines individually | essential for all the y-axes to have the same scale -->

### U33. Sparklines: a tiny trend line next to the number
- Principle: A sparkline is a tiny chart that fits in a single cell, used to show trends in a series of values, such as seasonal rises and falls or cycles, and to mark maximum and minimum values. It works best placed near its data.
- In the report: Number cards and the metric table carry a sparkline of the recent trend next to the value. The exact value is written as a number beside it.
- Source: Microsoft, "Use sparklines to show data trends" (n.d.), https://support.microsoft.com/en-us/office/use-sparklines-to-show-data-trends-1474e169-008c-4783-926b-5c60e620f5ca (accessed 2026-12-05) <!-- check: A sparkline is a tiny chart in a worksheet cell | position a sparkline near its data -->
- Quote: "A sparkline is a tiny chart in a worksheet cell"

### U34. Keep the numbers: write values on the chart
- Principle: Rather than making readers read values off grid lines, put the values as labels at the end of the bars. Readers get the actual values at once, and with labels the grid lines can be left out.
- In the report: Each chart writes the values used in the verdict (current, comparison, difference) as numbers at the bar ends or in a chart annotation. Charts with value labels drop their grid lines.
- Source: data.europa.eu academy, "Grids versus data labels in bar charts" (2023), https://data.europa.eu/apps/data-visualisation-guide/grids-versus-data-labels-in-bar-charts (accessed 2026-12-05) <!-- check: put the data values as labels at the end of the bars | the grid lines can be left out -->

### U35. Rates from small samples: with a small denominator, report counts
- Principle: Reading a rate means looking at its denominator too. With a small denominator, one rare event swings the rate a lot, so small groups produce extreme values more easily.
- In the report: Every rate shows its numerator and denominator, as in `12/40 users`. Cells with small denominators lead with the count, and the number card shows low confidence.
- Source: data.europa.eu academy, "Small sample size effect" (2023), https://data.europa.eu/apps/data-visualisation-guide/small-sample-size-effect (accessed 2026-12-05) <!-- check: you also need to consider the denominator | Rare events, or the lack of them, can swing numbers -->

### U36. Chart titles: readers look at titles and captions most
- Principle: Measurements of where people looked and clicked on data visualizations found that text elements such as titles and captions got the most attention. Titles tend to be the best remembered of a visualization's text and content. UK government guidance accordingly recommends that the title state the chart's key message.
- In the report: A chart title states the chart's conclusion rather than just the metric name (for example: "Drop-off is largest at the payment step"). Axis names and period move to a small caption under the title.
- Source: Zoya Bylinskii et al., "Learning Visual Importance for Graphic Designs and Data Visualizations" (2017), DOI 10.1145/3126594.3126653, p.6, https://arxiv.org/pdf/1708.02660 (accessed 2026-12-05) <!-- check: titles and captions, were the most looked at | titles tend to be best remembered by human observers -->
- Source: Zoya Bylinskii et al., "Learning Visual Importance for Graphic Designs and Data Visualizations" (2017), DOI 10.1145/3126594.3126653, p.5, https://arxiv.org/pdf/1708.02660 (accessed 2026-12-05) <!-- check: received a lot of attention | points on graphs -->
- Source: Government Analysis Function (UK), "Data visualisation: charts" (n.d.), https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/ (accessed 2026-12-05) <!-- check: The headline title should communicate the headline message of the chart | a formal statistical subtitle -->

### U76. Tabular figures: give every digit the same width so columns line up
- Principle: Fonts offer two kinds of figures. Proportional figures give each digit its own width and look better in running text; tabular figures give every digit the same width, so 124.17 is as long as 680.90 and the digits line up in a column. In CSS, `font-variant-numeric: tabular-nums` turns them on. Data visualization should use lining, tabular figures.
- In the report: Tables, metric cards and axis labels set numbers with `tabular-nums` in addition to right alignment (U22). Body text keeps the default figures.
- Source: MDN Web Docs, "font-variant-numeric" (2026), https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric (accessed 2026-12-07) <!-- check: numbers are all of the same size | easily aligned like in tables -->
- Source: Lisa Charlotte Muth, Datawrapper, "Which fonts to use for your charts and tables" (2022), https://www.datawrapper.de/blog/fonts-for-data-visualization (accessed 2026-12-07) <!-- check: Use a font with lining and tabular numbers | Tabular figures are, as the name implies, great for tables -->

### U78. Bullet graph: one bar against qualitative bands and a target, instead of a gauge or a light
- Principle: A bullet graph shows a measure as a short dark bar over two to five bands of one hue (poor, satisfactory, good), with the target as a tick and optionally a past value. It fits a key result in a table row, and for lower-is-better measures the band order is reversed. When the target lies in the future, a projection of where the period will end says whether it is on track.
- In the report: The scorecard's against-target column is a bullet graph: bands below the floor, between floor and target, and above the target; a tall tick for the target and a short grey tick for the previous period. It replaces the colored status dot.
- Source: Stephen Few, "Bullet Graph Design Specification" (2013), https://www.perceptualedge.com/articles/misc/Bullet_Graph_Design_Spec.pdf (accessed 2026-12-08) <!-- check: a projection of where you'll be at the end of the period | ideally to three -->

### U80. Sparklines with a normal band and the latest value marked
- Principle: A sparkline is a word-sized line read next to its number. Show the normal range as a grey band, tie the latest value to the number with one accent, keep the color modest, and give enough points for a shape; three points are better as numbers.
- In the report: Scorecard trends and long key-number sparks draw up to 12 periods as a line with the natural-limit band in grey and the latest point as a dot.
- Source: Edward Tufte, "Sparkline theory and practice" (n.d.), https://www.edwardtufte.com/notebook/sparkline-theory-and-practice-edward-tufte/ (accessed 2026-12-08) <!-- check: We don't want to turn sparklines into vulgar stoplight charts | A sparkline is a small intense, simple, word-sized graphic with typographic resolution -->

## 6. Reading UX metrics

### U37. HEART: five categories of user experience metrics
- Principle: HEART stands for Happiness, Engagement, Adoption, Retention and Task success, and is cited as a useful framework for an experiment's overall evaluation criterion. On browsing pages, though, the absence of a click alone does not tell you whether the experience was bad or good.
- In the report: Map the metrics received onto the five HEART categories and list empty categories in the interpretation pitfalls section. If there are only click counts or page views, state that there is no evidence for task success or retention.
- Source: Somit Gupta, Ronny Kohavi, Diane Tang et al., "Top Challenges from the first Practical Online Controlled Experiments Summit" (2019), p.4, https://exp-platform.com/Documents/2019-FirstPracticalOnlineControlledExperimentsSummit_SIGKDDExplorations.pdf (accessed 2026-12-05) <!-- check: Happiness, Engagement, Adoption, Retention, and Task success | PULSE | it is not clear if lack of a click -->

### U38. Usability criteria: measure learnability, efficiency, errors and satisfaction separately
- Principle: Usability can be broken into five components: learnability, efficiency, memorability, errors and satisfaction. The same time-on-task measure can assess efficiency, or learnability or memorability, depending on when and how it is measured.
- In the report: If only speed metrics were received, state that there is no data on error rate and subjective satisfaction. For a change that improved speed, check that error rate did not worsen at the same time, and state whether the time on task comes from first-time or experienced users.
- Source: Raluca Budiu (Nielsen Norman Group), "Usability 101: Introduction to Usability" (2026), https://www.nngroup.com/articles/usability-101-introduction-to-usability/ (accessed 2026-12-05) <!-- check: learnability, efficiency, memorability, errors, and satisfaction | time on task can be used to assess efficiency -->

### U39. Task completion rate: look first at how many finished
- Principle: The basic usability metrics are success rate (whether users can perform the task at all), time on task, error rate and subjective satisfaction. Success rate is the percentage of users who completed the task, and it is easy to collect and very telling.
- In the report: When task metrics exist, completion rate comes first, with time and errors beside it. State whether time on task covers only those who finished or everyone.
- Source: Jakob Nielsen (Nielsen Norman Group), "Usability Metrics" (2001), https://www.nngroup.com/articles/usability-metrics/ (accessed 2026-12-05) <!-- check: success rate (whether users can perform the task at all) | the error rate, and users' subjective satisfaction -->
- Source: Jakob Nielsen, Raluca Budiu (Nielsen Norman Group), "Success Rate: The Simplest Usability Metric" (2001), https://www.nngroup.com/articles/success-rate-the-simplest-usability-metric/ (accessed 2026-12-05) <!-- check: the percentage of users who were able to complete a task | success rates are easy to collect -->

### U40. Usage metrics: they move with outside events too
- Principle: The HEART paper notes that adoption and retention metrics on established products tend to stabilize over time, except for seasonal changes or external events. Usage counts react to outside events as well: during the September 2008 stock market crash, Google Finance saw page views and seven-day active users surge together, but those metrics could not tell whether new users arrived or existing users visited more often.
- In the report: Check for outside events during the period the metric moved (ad campaigns, competitor promotions, outages, press coverage, season) and list them in the interpretation pitfalls section. The verdict rests on two or more metrics pointing the same way plus a segment split showing who grew, not on one metric.
- Source: Kerry Rodden, Hilary Hutchinson, Xin Fu (Google), "Measuring the User Experience on a Large Scale: User-Centered Metrics for Web Applications" (2010), https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/36299.pdf (accessed 2026-12-05) <!-- check: seasonal changes or external events | Google Finance had a surge in both page views | Without knowing who was making more visits -->
- Quote: "seasonal changes or external events"

### U41. Conversion rate: read step conversion and overall conversion together
- Principle: A funnel shows how well users succeed or fail at each step of a task. In Google Analytics' closed funnel, a user who misses a step falls out and is not counted in later steps, so step conversion and cumulative conversion from the first step are different numbers. In SOCAR's booking funnel experiment, an earlier step's conversion fell 6 percentage points and a later step's rose 21.8 percentage points, yet end-to-end booking conversion showed no meaningful difference.
- In the report: The funnel shows step conversion and cumulative conversion from the first step on two rows. When one step rises and its neighbor falls, check overall conversion to see whether the point where uninterested users drop out has just moved.
- Source: Google, "[GA4] Funnel exploration" (Analytics Help, n.d.), https://support.google.com/analytics/answer/9327974?hl=en (accessed 2026-12-06) <!-- check: how well they are succeeding or failing at each step | If the user misses a step, they fall out of the funnel -->
- Source: SOCAR (Lucia), "쏘카 PM의 차량 예약 퍼널 단계 개선기(feat. AB TEST)" (2022), https://tech.socarcorp.kr/product/2022/06/02/reservation-funnel-improvement-with-abtest.html (accessed 2026-12-05) <!-- check: 페이지에 도달한 방문 전환율 | +21.8% p | 관심 있는 사용자만 남아 -->

### U42. Drop-off points: where users leave and why they leave are different questions
- Principle: Analytics tools give each page an exit rate (share of sessions that ended on that page) and a bounce rate (share that left after viewing only that page), and why users leave has to be studied separately. Treat a high bounce rate as a red flag that something may be wrong, not as a number to chase with design changes.
- In the report: Name the funnel step with the largest drop-off and break it down by traffic source and landing page. Do not conclude a cause from the drop-off number alone; list as a check whether the screen delivers what it promised.
- Source: Aurora Harley (Nielsen Norman Group), "Bounces vs Exits in Web Analytics" (2020), https://www.nngroup.com/videos/bounces-vs-exits-analytics/ (accessed 2026-12-05) <!-- check: It's important to study why users leave websites | exit rate and bounce rate -->
- Source: Aurora Harley (Nielsen Norman Group), "Optimize for Return Visits, not Bounce Rate" (2016), https://www.nngroup.com/articles/return-visits-not-bounce/ (accessed 2026-12-05) <!-- check: Use bounce rate as a red flag | segmenting by traffic channel or referral source | leave the site after visiting only that -->

### U43. Ambiguous metrics: the same number can mean opposite things
- Principle: More page views for a feature can mean the feature is popular, or that a confusing interface leaves users lost and wandering. For time on task, number of interactions and page views, whether more or less is better depends on the user's task.
- In the report: Before putting dwell time, page views or clicks on a number card, write both readings side by side. Pair them with a metric whose direction is clear, such as task completion or return visits, to decide which reading holds.
- Source: Kerry Rodden, Hilary Hutchinson, Xin Fu (Google), "Measuring the User Experience on a Large Scale: User-Centered Metrics for Web Applications" (2010), https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/36299.pdf (accessed 2026-12-05) <!-- check: ambiguous interpretation | because the feature is genuinely popular | confusing interface leads users to get lost -->
- Source: Kara Pernice (Nielsen Norman Group), "How to Interpret User Time Spent and Page Views" (2021), https://www.nngroup.com/videos/interpret-time-spent-page-views/ (accessed 2026-12-05) <!-- check: whether more or less is better | must be evaluated relative to users' tasks -->
- Quote: "ambiguous interpretation"

### U44. Segment mix shift: when the users change, the same screen scores differently
- Principle: When the mix of users changes, an overall rate can move against every group inside it (Simpson's paradox). Kohavi and Longbotham report an experiment where the treatment looked 4% worse overall while it beat the control on almost every day, because the treatment's traffic share changed across days. Toss traced a lower signup completion rate to its main signup group shifting from people in their 20s and 30s to seniors; seniors using large text had a particularly low conversion rate.
- In the report: When an overall metric falls, first check whether the mix by age group, device or traffic source changed between periods before blaming the screen. Show a per-segment table and state the share explained by mix change alone.
- Source: Ron Kohavi, Roger Longbotham, "Unexpected Results in Online Controlled Experiments" (2010), SIGKDD Explorations, section 9, https://exp-platform.com/Documents/2010-12%20ExPUnexpectedSIGKDD.pdf (accessed 2026-12-06) <!-- check: This is a good example of Simpson’s paradox | Beware the potential impact of Simpson’s paradox -->
- Source: Toss, "완성 없는 이야기, 가입 과정 개선" (2023), https://toss.tech/article/signup (accessed 2026-12-05) <!-- check: 가입 완료율 | 시니어 유저들이 주 가입층이 되니 | 큰 텍스트를 쓰는 시니어 사용자의 전환율이 특히 낮다 | 정보 입력 과정이 문제는 아니었다 -->

### U77. Rage clicks and dead clicks: frustration signals that point to where, not why
- Principle: Microsoft Clarity flags a rage click when a user clicks several times in a small area in rapid succession, and a dead click when a click produces no visible response. Both are signs of frustration, often where users expect something to be interactive, but they show where it happened, not the cause.
- In the report: When session-replay counts such as rage clicks are given, report them as a share of sessions on that page, name the element, and pair them with a check of the screen or recordings before naming a cause. Do not treat a fall in rage clicks alone as proof that a task got easier.
- Source: Microsoft Learn, "Semantic metrics" (Microsoft Clarity documentation) (2025), https://learn.microsoft.com/en-us/clarity/insights/semantic-metrics (accessed 2026-12-07) <!-- check: clicks multiple times in a clustered area in rapid succession | strong indicators of user frustration | gets no feedback in a reasonable amount of time -->

## 7. Qualitative evidence and bias

### U45. Roles of quantitative and qualitative research: numbers answer how much, qualitative answers why
- Principle: Quantitative research answers how many and how much; qualitative research answers why. A finding that only 40% of participants completed a task does not say why it was hard or how to fix it, so qualitative methods often need to supplement quantitative data.
- In the report: The verdict line states only what the numbers show. Causes are marked as hypotheses and go in the decision box with a way to check them (interviews, usability tests). Interview or support-ticket content, when available, sits next to the numbers as evidence.
- Source: Raluca Budiu (Nielsen Norman Group), "Quantitative vs. Qualitative Usability Testing" (2017), https://www.nngroup.com/articles/quant-vs-qual/ (accessed 2026-12-05) <!-- check: How many and how much? | Often researchers will need to use qual methods to supplement quant data -->
- Quote: "How many and how much?"

### U46. Outcome numbers and thinking aloud: what users got stuck on matters more than how long it took
- Principle: Outcome metrics such as completion rate summarize what happened but not why it was hard. A think-aloud test has participants keep talking through their thoughts while doing a task, revealing their misconceptions about the design and why they guess wrong.
- In the report: If only completion rate and time were received, note that the data does not show at which step users got stuck or why, and request step logs, screen recordings or a think-aloud test as the next action. When step-level data exists, highlight the step where users got stuck before presenting the outcome numbers.
- Source: Jakob Nielsen (Nielsen Norman Group), "Thinking Aloud: The #1 Usability Tool" (2012), https://www.nngroup.com/articles/thinking-aloud-the-1-usability-tool/ (accessed 2026-12-05) <!-- check: continuously thinking out loud | you hear their misconceptions | why users guess wrong -->
- Source: Raluca Budiu (Nielsen Norman Group), "Quantitative vs. Qualitative Usability Testing" (2017), https://www.nngroup.com/articles/quant-vs-qual/ (accessed 2026-12-05) <!-- check: Knowing that only 40% of the participants are able to complete a task | use qual methods to supplement quant data -->
- Quote: "continuously thinking out loud"

### U47. Say versus do: trust behavior over stated intent
- Principle: Watch what users do, not what they say. Self-reported claims are unreliable, and so are users' guesses about their own future behavior.
- In the report: When survey answers (would use it, satisfied) and behavior logs disagree, the behavior logs ground the verdict and the survey becomes supporting evidence. Check separately whether the option with the higher preference score also scores higher on outcome metrics.
- Source: Jakob Nielsen (Nielsen Norman Group), "First Rule of Usability? Don't Listen to Users" (2001), https://www.nngroup.com/articles/first-rule-of-usability-dont-listen-to-users/ (accessed 2026-12-05) <!-- check: pay attention to what users do, not what they say | Self-reported claims are unreliable | user speculations about future behavior -->
- Quote: "pay attention to what users do, not what they say"

### U48. Hawthorne effect: being watched changes behavior
- Principle: People often change their behavior when they know they are being observed (the Hawthorne effect, or observer bias). Building trust with participants and designing natural tasks reduces it.
- In the report: Completion rates and times from usability tests or observation studies are never mixed in one table with figures from production logs. Numbers from observation studies carry the study method and participant count.
- Source: Mayya Azarova (Nielsen Norman Group), "The Hawthorne Effect or Observer Bias in User Research" (2023), https://www.nngroup.com/articles/hawthorne-effect-observer-bias-user-research/ (accessed 2026-12-05) <!-- check: modify their behavior if they know they are being observed | designing natural tasks -->
- Quote: "people behave differently when they know they are observed"

### U49. Framing: the same number reads differently in a different frame
- Principle: Stating the same result as a success rate or a failure rate changes judgments. In an NN/g experiment, practitioners who saw the failure frame (4 of 20 could not find it) were 31% more likely to believe a redesign was needed than those who saw the success frame (16 of 20 found it). Flipping a success rate into a failure rate and rereading it is a way to check whether the frame is steering you.
- In the report: Key numbers are not stated in one frame only; both frames appear together, as in 92% completed and 8% dropped. Recheck that the verdict line's wording (plunge, improvement) matches the size of the numbers.
- Source: Kathryn Whitenton (Nielsen Norman Group), "Decision Frames: How Cognitive Biases Affect UX Practitioners" (2017), https://www.nngroup.com/articles/decision-framing-cognitive-bias-ux-pros/ (accessed 2026-12-05) <!-- check: stated as a success rate or a failure rate | 31% more likely to believe the design needed to be redesigned | flip a data point from a success rate to a failure rate -->

### U50. Five whys: do not stop at the first cause
- Principle: After finding a cause, keep asking why that happened to follow the cause-and-effect chain deeper. Five is not a fixed count, and the final answer need not be a single cause, so the chain can branch like a tree.
- In the report: When writing why a metric fell, do not stop at the first explanation (users did not see the button); ask one or two more levels about that explanation's cause. Do not narrow cause candidates to one; list several with their level of evidence.
- Source: Atlassian, "5 Whys" (n.d.), https://www.atlassian.com/incident-management/postmortem/5-whys (accessed 2026-12-05) <!-- check: Then ask why that happened | take a deeper analysis of your cause-and-effect chain | answer to your final why has to be a single cause -->
- Quote: "Then ask why that happened."

### U51. Friction: remove friction whose reason is not visible first
- Principle: Nielsen Norman Group advises that a request should explain why access is needed and what the user gains, and that requests the user did not trigger need extra context. In Toss's signup experiments, cutting the number of required fields left signup conversion almost unchanged, while adding an explanation of why the information was needed raised signup completion.
- In the report: Before labeling a high-drop-off step as friction, note what that step gives the user (identity verification, payment safety). Proposals to cut steps include, as an alternative, an option that explains why the information is requested.
- Source: Nielsen Norman Group: Maria Rosala, "3 Design Considerations for Effective Mobile-App Permission Requests" (2019), https://www.nngroup.com/articles/permission-requests/ (accessed 2026-12-06) <!-- check: Explain why the app requires access and convey the user benefits | system-initiated requests -->
- Source: Toss, "완성 없는 이야기, 가입 과정 개선" (2023), https://toss.tech/article/signup (accessed 2026-12-05) <!-- check: 요구 자체가 허들이었던 거죠 | 가입 전환율은 거의 차이가 없었어요 | 맥락 없이 바로 정보를 요구하니 | 가입 완료율이 올라갔어요 -->

## 8. Honest charts

### U53. Zero baseline: bars start at 0
- Principle: Readers judge bar charts by the ratio of bar lengths, so starting the numeric axis anywhere but 0 distorts the ratios. When values always sit in a range that never nears 0, as is common for line charts, zero is not of interest and the axis may be cut.
- In the report: Bar charts and funnel bars always start at 0. To show a small difference more clearly, switch from bars to dots (a Cleveland dot plot) or a range chart instead of cutting the axis.
- Source: UK Government Analysis Function, "Data visualisation: charts" (n.d.), https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/ (accessed 2026-12-05) <!-- check: Do not break the numerical axis on bar charts | consider an alternative chart, such as a Cleveland dot plot | then zero is not of interest -->
- Quote: "Do not break the numerical axis on bar charts"

### U54. Even time axes: uneven spacing creates patterns that are not there
- Principle: Treating dates as text instead of dates draws unevenly spaced periods at equal intervals and breaks the time axis. The chart then shows bends or dips that are not in the data.
- In the report: The x-axis of a trend chart follows actual time intervals and starts at the first period in the data received. If only some periods are drawn or the spacing is uneven, the caption names the omitted periods and the reason.
- Source: data.europa.eu (European Union), "Data Visualisation Guide: Pitfalls in dataviz: breaking scales" (2023), https://data.europa.eu/apps/data-visualisation-guide/breaking-scales (accessed 2026-12-05) <!-- check: time scales can be broken accidentally | the time intervals are not equidistant | result of the non-linearity of the time scale -->
- Quote: "time scales can be broken accidentally"

### U55. Chart essentials: title, period and source come first
- Principle: Every chart needs at least one title, ideally a headline title stating the point together with a statistical subtitle. The subtitle says what was measured, the geography and the time period, and each chart names its specific data source.
- In the report: Each chart's caption gives the unit (users, %, currency), the period and the denominator's unit (users, devices), and its data source links to the data line in the metric definitions section.
- Source: UK Government Analysis Function, "Data visualisation: charts" (n.d.), https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/ (accessed 2026-12-05) <!-- check: All charts need at least one title | the geography the data relates to and the time period shown | give the specific data source for each chart -->
- Quote: "All charts need at least one title"

### U56. Annotations and headline titles: put the chart's point in a short sentence on it
- Principle: The headline title should state the message the chart is meant to convey. Add annotations inside the chart when they help tell the story.
- In the report: One sentence above the chart states its conclusion, and threshold lines or notable bars carry a short note with the value and its meaning (for example: "below the 10% floor").
- Source: UK Government Analysis Function, "Data visualisation: charts" (n.d.), https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/ (accessed 2026-12-05) <!-- check: Use annotations if they will help to tell the story | The headline title should communicate the headline message -->
- Quote: "Use annotations if they will help to tell the story"

### U57. Uncertainty is inherent in statistics: show estimates with a range
- Principle: Uncertainty is always part of statistics, but the word is often misread as meaning the statistics are unusable. When presenting an estimate, show the range of possible outcomes with it.
- In the report: Every rate shows its 95% interval both as numbers and on the chart. Hiding the interval leads readers to treat a single point as a settled value.
- Source: UK Government Analysis Function, "Communicating quality, uncertainty and change" (n.d.), https://analysisfunction.civilservice.gov.uk/policy-store/communicating-quality-uncertainty-and-change/ (accessed 2026-12-05) <!-- check: Uncertainty is an inherent aspect of statistics | implying that the statistics are unusable | try to convey a range of possible outcomes -->
- Quote: "Uncertainty is an inherent aspect of statistics"

### U58. Do not judge differences by interval overlap
- Principle: The less two means' error bars overlap, the smaller the P value and the stronger the evidence for a difference, but how much overlap marks significance depends on whether the bars are standard errors or 95% confidence intervals and on sample size. So before reading the figure, check what the bars are.
- In the report: Values from small samples are drawn as points with intervals rather than bars, and the caption says what the interval is. To judge a difference between two values, do not compare their separate intervals; compute the interval of the difference and compare it with 0.
- Source: Geoff Cumming, Fiona Fidler, David L. Vaux, "Error bars in experimental biology" (2007, DOI 10.1083/jcb.200611141), https://pmc.ncbi.nlm.nih.gov/articles/PMC2064100/ (accessed 2026-12-05) <!-- check: The smaller the overlap of bars | noting whether the figure shows SE bars or 95% CIs -->
- Quote: "The smaller the overlap of bars"

### U59. Normalize before comparing: rates over absolute counts
- Principle: When groups differ in size, a ranking by absolute counts tends to mirror the ranking by size. When a figure grows with population, compare per capita values (divided by population) to make the comparison meaningful.
- In the report: When channels or periods differ in size, show rates (conversion rate, revenue per user) side by side instead of counts, with counts beside them as denominators.
- Source: data.europa.eu (European Union), "Data Visualisation Guide: Normalising data" (2023), https://data.europa.eu/apps/data-visualisation-guide/normalising-data (accessed 2026-12-05) <!-- check: population should be factored in | calculating the per capita numbers -->
- Quote: "population should be factored in"

### U60. Skewed distributions pull the mean: read the mean and median together
- Principle: In a distribution with a long tail on one side, the mean is pulled toward the tail and departs from the median. With a heavy right tail the mean exceeds the median, and in such distributions it is unclear which value is typical.
- In the report: When using a mean, such as revenue per user or average usage time, also check the maximum and median, and if a few heavy users pulled the mean, say so on the card.
- Source: NIST/SEMATECH, "e-Handbook of Statistical Methods: Measures of Location" (n.d.), https://www.itl.nist.gov/div898/handbook/eda/section3/eda351.htm (accessed 2026-12-05) <!-- check: The mean will be pulled in the direction of the skewness | the mean will be greater than the median -->
- Quote: "The mean will be pulled in the direction of the skewness"

### U75. Dual axes: two scales on one chart invite comparisons that are not there
- Principle: Two lines on one chart invite readers to compare them, but with two y-axes the crossing points and the apparent growth rates depend only on how each axis was scaled. Readers who do not study both axes draw wrong conclusions such as "A overtook B". Alternatives are two charts side by side, an indexed chart that shows each series as change from the same start, direct labels, or a connected scatterplot.
- In the report: The report does not draw dual-axis charts. Two metrics with different units go into two small charts with the same time axis (U32); two metrics in the same unit but different sizes go into an indexed chart starting at 100.
- Source: Frank Donnarumma, ONS Digital, "Dueling with axis: the problems with dual axis charts" (2019), https://digitalblog.ons.gov.uk/2019/07/03/dueling-with-axis-the-problems-with-dual-axis-charts/ (accessed 2026-12-07) <!-- check: inviting the user to make comparisons | separate the chart into two -->
- Source: Lisa Charlotte Muth, Datawrapper, "Why not to use two axes, and what to use instead" (2018, updated 2026), https://www.datawrapper.de/blog/dualaxis (accessed 2026-12-07) <!-- check: make it hard for most people to intuitively make right statements about two data series | Side-by-side charts | Indexed charts -->

## 9. Color system

### U62. Same step, same weight: match colors in a perceptually uniform color space
- Principle: In color spaces such as HSL, yellow looks light and blue looks dark at the same lightness value. Matching lightness in a perceptually uniform space such as OKLCH or CIELAB keeps any one color from standing out at each step.
- In the report: Series colors and status colors sit on one OKLCH lightness step with similar chroma. This fixes both the first series (blue) standing out and yellow looking faint.
- Source: Stripe, "Designing accessible color systems" (2019), https://stripe.com/blog/accessible-color-systems (accessed 2026-12-05) <!-- check: Consistent visual weight | no single color appears to take priority | the way HSL calculates lightness is flawed | yellow appears lighter than blue -->
- Source: Toss, "달리는 기차 바퀴 칠하기: 7년만의 컬러 시스템 업데이트" (2025), https://toss.tech/article/tds-color-system-update (accessed 2026-12-05) <!-- check: OKLCH를 기준으로 명도를 통일하면 | 균일한 색대비 -->
- Quote: "Consistent visual weight"

### U63. Guarantee contrast by steps: do not measure each color separately
- Principle: Organizing colors into lightness steps makes contrast a function of the step difference. Stripe designed its palette so that colors five levels apart give enough contrast for small text, and four levels apart for icons and large text.
- In the report: Chart marks get 3:1 against their surface and text gets 4.5:1, both from one step table; when changing a color, only the hue changes within that step.
- Source: Stripe, "Designing accessible color systems" (2019), https://stripe.com/blog/accessible-color-systems (accessed 2026-12-05) <!-- check: at least five levels apart | four levels apart for icons and large text -->
- Source: Toss, "달리는 기차 바퀴 칠하기: 7년만의 컬러 시스템 업데이트" (2025), https://toss.tech/article/tds-color-system-update (accessed 2026-12-05) <!-- check: 컬러끼리 명도가 다 달랐다 | 얼룩덜룩해 보이는 문제 -->

### U64. The dark yellow problem: give yellow its own lightness
- Principle: Matching lightness numerically makes yellow muddy, so it no longer looks yellow. A very colorful dark yellow is an impossible color, so yellow alone gets a different lightness progression, corrected by eye.
- In the report: Yellow colors (`--s4`, `--warn`) sit one step lighter than the others but never drop below 3:1 on a white surface.
- Source: Toss, "달리는 기차 바퀴 칠하기: 7년만의 컬러 시스템 업데이트" (2025), https://toss.tech/article/tds-color-system-update (accessed 2026-12-05) <!-- check: 어두운 노란색 문제 | 노란색만 조금 다른 명도 진행 -->
- Source: Stripe, "Designing accessible color systems" (2019), https://stripe.com/blog/accessible-color-systems (accessed 2026-12-05) <!-- check: impossible colors | very colorful dark yellow -->
- Quote: "어두운 노란색 문제"

### U65. Pick dark-mode colors separately and give them more contrast
- Principle: Dark mode does not just invert light mode. Google's Material Design asks dark themes to avoid saturated colors and to desaturate primary colors so they still pass WCAG AA contrast on dark surfaces. Toss found that at the same lightness difference, elements on a dark background are less visible than on white, so it gave dark mode its own lightness scale with stronger contrast.
- In the report: In dark mode, series colors sit one step lighter (L 0.66) and status colors lighter still. Both modes are checked separately with the validator.
- Source: Google, Material Design 2, "Dark theme" (n.d.), https://m2.material.io/design/color/dark-theme.html (accessed 2026-12-06) <!-- check: A dark theme should avoid using saturated colors | Primary colors are desaturated so they pass -->
- Source: Toss, "달리는 기차 바퀴 칠하기: 7년만의 컬러 시스템 업데이트" (2025), https://toss.tech/article/tds-color-system-update (accessed 2026-12-05) <!-- check: 후자의 시인성이 더 떨어지는 현상 | APCA | 다크모드만의 명도 기준 | 명도대비를 더 강하게 -->

### U66. One place for the accent color: the default is neutral
- Principle: If everything is colored, nothing stands out. Reserve bright, saturated colors for the most important data and annotations and leave the rest grey. YouTube likewise limits red to specific places and keeps default states monochrome.
- In the report: Background, text, axes and prior-period bars are neutral. The largest area of status color is the single left stripe on the verdict, and status and series colors share the same chroma (around C 0.14) so they do not compete.
- Source: Google, "YouTube's New Red: A Colorful Rebrand" (2025), https://design.google/library/youtube-new-red-color (accessed 2026-12-05) <!-- check: default states in monochromatic tones | its power is diluted -->
- Source: data.europa.eu (European Union), "Data Visualisation Guide: Colour: guidelines" (2023), https://data.europa.eu/apps/data-visualisation-guide/colour-guidelines (accessed 2026-12-05) <!-- check: If everything has a colour, nothing stands out | Make grey our best friend -->
- Quote: "its power is diluted"

### U67. Lightness difference is what shows: watch yellow on white
- Principle: Text is legible against its background only when their relative luminance differs enough. The WCAG contrast criterion requires a luminance contrast independent of color perception, so different hues of similar luminance are hard to see.
- In the report: In light mode, the caution color (`--warn`) and yellow series are dark enough for at least 3:1 against white; bright yellow is used only in dark mode.
- Source: W3C WAI, "Understanding SC 1.4.3: Contrast (Minimum)" (WCAG 2.2), https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html (accessed 2026-12-05) <!-- check: relative luminance of text and its background | contrast that is independent of color perception -->
- Quote: "contrast that is independent of color perception"

### U68. Do not place saturated colors side by side: lower saturation and brightness
- Principle: Two highly saturated colors of similar brightness placed next to each other make the edges seem to blur and vibrate, which strains the eyes. Tone them down by lowering saturation or brightness, and fill large areas with reduced-saturation, reduced-brightness colors rather than pure ones.
- In the report: `stack` segments have a 2px gap, and series chroma is lowered to around C 0.14 so neighboring segments do not bleed into each other.
- Source: Eric Chung (LogRocket Blog), "Clashing colors in UI/UX design: When and how to use them effectively" (2024), https://blog.logrocket.com/ux-design/clashing-colors-ux-design/ (accessed 2026-12-05) <!-- check: similar brightness levels are placed next to or on top of each other | the edges appear to blur together | adjusting their saturation or brightness levels -->
- Source: data.europa.eu (European Union), "Data Visualisation Guide: Colour harmonies" (2023), https://data.europa.eu/apps/data-visualisation-guide/colour-harmonies (accessed 2026-12-05) <!-- check: not use “pure”, or fully saturated colours | Reduce the saturation and the brightness -->
- Quote: "the edges appear to blur together"

### U70. Fewer colors show more
- Principle: Google Maps cut more than 700 colors down to 25 major and minor tones. Contrast between elements became clearer, accessibility work became easier, and the map could show more detail.
- In the report: Report fragments use no colors outside the ten the template defines (five series, four status, one grey). When there are more than five segments, the extra ones are grouped as "Other".
- Source: Google, "Reimagining Google Maps with a New Color Palette" (2020), https://design.google/library/exploring-color-google-maps (accessed 2026-12-05) <!-- check: 700+ colors down to 25 | more accessible | if we radically simplify | we can work on accessibility -->
- Quote: "700+ colors down to 25 major and minor tones"

### U71. Do not use red at full strength: pure red is loud
- Principle: YouTube changed its red because pure RGB red was perceived as too loud on screen and rendered orange on certain screens. It used darker reds on small elements to meet 4.5:1.
- In the report: Bad (`--bad`) is a darker, less saturated red. Urgency comes from the verdict wording and order, not from the intensity of red.
- Source: Google, "YouTube's New Red: A Colorful Rebrand" (2025), https://design.google/library/youtube-new-red-color (accessed 2026-12-05) <!-- check: perceived to be too loud | rendered orange on certain screens | slightly darker shades of red | minimum contrast ratio requirement of 4.5:1 -->
- Quote: "perceived to be too loud"

### U72. Red-green color vision deficiency confuses red and green: separate by lightness and shape too
- Principle: The most common types of color vision deficiency make red and green hard to tell apart. So color is never the only way to distinguish information; another cue such as shape or text goes with it.
- In the report: Good and bad differ in lightness (good L 0.62, bad L 0.52), with green shifted toward blue. The two colors stay at least ΔE 8 apart in a red-green deficiency simulation, and badges carry shape (circle, triangle, square, diamond) and a text label as well.
- Source: National Eye Institute (NIH), "Types of Color Vision Deficiency" (n.d.), https://www.nei.nih.gov/learn-about-eye-health/eye-conditions-and-diseases/color-blindness/types-color-vision-deficiency (accessed 2026-12-05) <!-- check: makes it hard to tell the difference between red and green | Deuteranomaly is the most common type -->
- Source: W3C WAI, "Understanding SC 1.4.1: Use of Color" (WCAG 2.2), https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html (accessed 2026-12-05) <!-- check: Color is not the only way of distinguishing information | such as shape or text -->
- Quote: "makes it hard to tell the difference between red and green"

## 10. Filtering and state

### U73. Mode errors: when the same page looks different by state, always show the current state
- Principle: A mode means the system interprets the same input differently depending on its active state, so the same input gives different results. Mode errors happen when users do not know which mode is active, and the cause is a system that does not clearly show its status.
- In the report: Filtering blocks with role chips makes the same report look different. While any chip is on, a status bar that stays visible on scroll shows what the filter is and how many blocks are hidden, and offers a button back to all. Shared links and the printed header carry the same sentence.
- Source: Page Laubheimer (Nielsen Norman Group), "Modes in User Interfaces: When They Help and When They Hurt Users" (2019), https://www.nngroup.com/articles/modes/ (accessed 2026-12-05) <!-- check: Same input, different results | not aware of the currently active mode | doesn’t clearly indicate its status -->
- Quote: "Same input, different results."

### U74. Faceted filters: pick values per category and narrow by combination
- Principle: Filters and faceted navigation both help users narrow large sets of content. Faceted navigation is made of several filters that together describe the content along multiple dimensions, which makes it more flexible than one or two filter types.
- In the report: The role chips are one facet. Selecting several roles within the facet shows blocks that match any of them (a union), and the status bar says so. "All" is never on together with other chips: it turns off when a role is selected and back on when all roles are cleared.
- Source: Kathryn Whitenton (Nielsen Norman Group), "Filters vs. Facets: Definitions" (2014), https://www.nngroup.com/articles/filters-vs-facets/ (accessed 2026-12-05) <!-- check: Faceted navigation is composed of multiple filters | help users narrow large sets of content -->
- Quote: "Faceted navigation is composed of multiple filters"

## No original source

- Moved to primary web sources: T20, T21 (`methods.md`)
- The term "drop-off point": no public source defining the term was found. U42 relies on the exit-rate explanation.
