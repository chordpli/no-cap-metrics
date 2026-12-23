# Design of the template

For people who change the template, the palette or the page scripts. Writing a report does not need this file: the template already applies everything here, and `scripts/check` fails a body that breaks it.
Section numbers are shared with `references/visual.md`, which holds sections 1 to 6, 9, 15 and 16, so one number means one section in both files. The chart catalogue (once section 12) is `references/charts.md`.

| Section | When |
|---|---|
| 7. Color | Before changing a color or adding a series |
| 8. Narrow screens, print, languages and fonts | Before changing a breakpoint, a font or print rules |
| 10. Spacing | Before changing the space between units |
| 11. Term tooltips | Before changing the glossary tooltips |
| 13. Reader's bar and role chips | Before changing the contents row, the rail or the chips |
| 14. Layout and design rationale | First, always: the reason for each choice, so a change is judged against it |

## 7. Color

- A report has one light page. There is no dark mode and no display switch; `scripts/check` fails a report that adds either, because every color below is checked against the white surface only.
- The page is nearly achromatic: ink, cool greys and rules. One blue (`--s1`) is the only color that carries data in most charts.
- Use series colors only on marks (bars, dots). Text uses only text colors (`--ink`, `--ink-2`).
- Draw a single series in blue. Earlier periods for comparison and axes are gray (`--mute`, `--axis`).
- Only `stack`, `stage_mix` and `slope` add category colors, and the order (`s1` to `s5`) does not change: blue, mauve, violet, then two cool greys for the rest. A fourth and fifth category are "the rest" by design; if they matter as much as the first three, split the chart.
- Status colors (`--good`, `--warn`, `--bad`, `--hold`) are reserved for states: badges, the left stripe of the verdict, menu chips, the guardrail warning line, and words on the bad side (a special cause of concern, a cut call, a row below its floor). Do not swap them with series colors.
- A badge is filled only where a reader has to act: `warn` and `bad`, and the verdict badge. `good` and `hold` badges are an outline with the colored shape and the word (U79).
- Do not put colors outside the template's set into the body fragment (U70).

### Where the palette comes from

The palette is taken from Design Seeds "Color Heaven" (https://www.design-seeds.com/2024/05/color-heaven.html). Its six source colors are 9AABD2, 527099, 3A4663, 6A5D8A, B492BA and E6D8E1.
The source colors are soft and low in chroma. As they are, they fall below the chroma floor of the dataviz palette validator and come too close to each other for readers with color vision deficiency. So only lightness and chroma were adjusted, and each hue stays near its source:

| Token | Source | Final | Change |
|---|---|---|---|
| `--s1` blue | 527099 | 476aa8 | More chroma, a little darker |
| `--s2` mauve | B492BA | b67db8 | More chroma, a little darker |
| `--s3` violet | 6A5D8A | 64519c | More chroma |
| `--ink`, `--chip-on` | 3A4663 | 232a3d, 3a4663 | Ink is darker for body text; pressed chips keep the source |
| `--inset` | E6D8E1 | f1eef3 | Lighter, so the decision panel stays a quiet fill |

The three hues pass `validate_palette.js --mode light` from the dataviz skill (lightness band, chroma floor, separation under protanopia and deuteranopia, normal-vision floor, contrast). The two greys for the rest are cool greys taken from the ink, not from the source.
The largest painted status color is the left stripe of the verdict, and only that (U66).

| Token | Value | Contrast on white |
|---|---|---|
| `--s1` blue | `#476aa8` | 5.39:1 |
| `--s2` mauve | `#b67db8` | 3.17:1 |
| `--s3` violet | `#64519c` | 6.56:1 |
| `--s4` dark cool grey (the rest) | `#4a5168` | 7.87:1 |
| `--s5` light cool grey (the rest) | `#8a91a5` | 3.15:1 |
| `--ink`, `--ink-2` | `#232a3d`, `#5a6278` | 14.29:1, 6.08:1 |
| `--mute`, `--axis`, `--hold` | `#7f89a3` | 3.49:1 |
| `--good` | `#269e5f` | 3.42:1 |
| `--warn` | `#bb7e05` | 3.44:1 |
| `--bad` (rose) | `#b43c6c` | 5.52:1 |
| `--focus`, `--chip-on` | `#476aa8`, `#3a4663` | 5.39:1, 9.39:1 |
| `--inset`, `--line`, `--rule` | `#f1eef3`, `#e6e3ea`, `#c3c1cc` | Fills and rules, not text |

Contrast is the WCAG ratio against the white surface. Separation is OKLab ΔE ×100 between neighbors in the fixed order, the measure the dataviz validator uses, for normal vision and under simulated deuteranopia and protanopia (Machado et al. 2009). The page and its units share one surface color (section 14), and the decision panel is `--inset`.

| What | Standard | Result |
|---|---|---|
| Text on background | 4.5:1 or more (U27) | `--ink-2` 6.08:1 on white, 5.29:1 on `--inset` |
| Category colors on surface | 3:1 or more | 3.17:1 to 7.87:1; the light grey `--s5` is 3.15:1 |
| Neighboring hues (`s1` to `s3`), red-green color vision deficiency | ΔE 8 or more | 10.1 or more |
| Neighboring hues (`s1` to `s3`), normal color vision | ΔE 15 or more | 18.0 or more |
| Violet and the dark grey (`s3`, `s4`) | ΔE 8 or more under deficiency | 8.3 or more; 9.7 in normal vision |
| Status colors on surface | 3:1 or more | 3.42:1 or more |

Blue and violet, which are not neighbors, come close for red-green deficient readers (ΔE about 4), and mauve comes close to the light grey. Violet and the dark grey sit close in hue as well; they stay apart mainly by lightness. That is why the order is fixed, every slice is labeled next to its mark, and no chart relies on telling the first and third color apart at a distance.

- `--good` and `--bad` are 8.2 apart under deuteranopia, above the 8 of U72. The rose `--bad` is never read by color alone: the badge shape (filled square or outline) and the word separate the two (U26, U28, U71).
- `--good` and `--warn`, and `--good` and `--hold`, are close in color alone; the badge shape and the word separate them (U26, U28).
- `--s2` mauve and the rose `--bad` share a warm pink side. Status colors are not used as categories and category colors are not used in badges, so the two never mean the same thing in one place.
- The 2px gap between `stack` slices keeps neighboring colors from bleeding, so do not remove it (U68).

## 8. Narrow screens, print

The template handles these. When writing the body fragment, only follow the points below.

- Do not add `style` that sets width or font size. Below 860px, the key numbers and the decision panel stack in one column. A metric row stacks when its list is narrower than 700px. `scripts/check` fails text set smaller than 12px.
- Wrap wide tables in `<div class="table-wrap">`. Instead of cells getting narrower, the table stays wide and scrolls sideways only inside it.
- Put `class="num"` on numeric table cells. They do not wrap. Rate notation inside tables (made by macros) does not break in the middle either.
- Do not name colors in text. Not "the red bar" but "the bar for the last week". Printers and grayscale copies lose the hues.

Text in table cells does not break inside words. Only words longer than the cell break, so they do not overflow.

When printed, it keeps the light page with slightly darker secondary text and rules, and drops the buttons and the reader's bar; the role status line stays if a filter is on. Units, table rows and figures are not split across pages, and a heading stays with what follows it. The status stripe moves inside the verdict, the decision panel gets a rule (printers often drop backgrounds), and on a portrait page the scorecard prints in its stacked form.

### Languages and fonts

- The template sets `<html lang>` from the report language.
- No font is downloaded or embedded: a report is one file that loads nothing, and an embedded Korean face would add megabytes. The stack names Pretendard first, so a reader who has it installed sees it, and everyone else gets the system font next in line.
- Three weights only: 400 for text, 500 for small emphasis inside notes, 600 for everything bold (the verdict line, numbers, titles, small names). Size and position carry the hierarchy, not a fourth weight.
- Font stack per language:
  - ko: Pretendard, then Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR
  - ja: Pretendard JP, then Hiragino Sans, Yu Gothic UI, Meiryo, Noto Sans JP
  - zh: PingFang SC, Microsoft YaHei, Noto Sans SC
  - Latin scripts (en, fr, de and others): Pretendard, then the system-ui stack
- Line breaking: ko uses `word-break: keep-all`. ja and zh use `line-break: strict` and break between characters. de and fr use `hyphens: auto`.
- Sentences: a new sentence does not begin with a word or two at the end of a line. `fill.py` wraps every sentence of a paragraph, list item, definition, table cell or caption that holds two or more in `span.snt`, splitting only at the top level of the element (an inline element stays inside one sentence). Sentence ends follow the language: ko `요.` `다.` `까?` and the like before a space, ja and zh `。！？`, Latin scripts `. ! ?` before a space and a capital, skipping abbreviations (e.g., vs., z. B., p. ex.), single letters, decimals and ordinals. The page script then measures each sentence: one that starts on the line where the one before it ends and runs onto the next line starts a new line instead, and one that fits in the space left stays. It measures again when the width changes or a hidden block opens. Copy keeps the spaces between sentences, print and pages without scripts wrap as usual, and `scripts/check` fails a `span.snt` inside another.
- The 810px first-screen rule (section 1) is measured per language.
- Text length limits per language are in `check.limits` of `locales/<code>/strings.json`.

## 10. Spacing

Units are separated by a hairline and white space, not by boxes (section 14). Use only the seven spacing tokens.

| Token | Value | Where |
|---|---|---|
| `--space-1` | 4px | Between a small name and its headline, between links in the contents row |
| `--space-2` | 8px | Between badge and verdict line, around the rows of the reader's bar, in the rows of a fact list |
| `--space-3` | 12px | Between blocks inside a unit (title, chart, table, collapsible block) |
| `--space-4` | 16px | Above the first line of a unit (under its hairline), above a collapsible block that follows a unit |
| `--space-5` | 24px | Between units in a section, between the first-screen blocks (verdict, key numbers, decision), under the reader's bar |
| `--space-6` | 40px | Between groups (`.group`) inside a section, above the reader's bar, the gutter between columns |
| `--space-7` | 56px | Between sections (`.block`) |

- Inside a card, `.card>:not(:first-child)` sets the top margin to 12px. A collapsible block (`details`) under a chart (`figure`) falls under this too.
- When cards, tables and metric definitions follow each other inside a section, they keep 24px. Do not override with `margin:0` in the body fragment.
- Do not add values that are not multiples of 4 (10px, 22px). Replace them with tokens.

Interval charts and difference charts

- Align the row name, figure and value on one center line. If the row name sits on top and the figure in the middle, the eye loses track of which row a value belongs to.
- The row name column keeps a real width (18%, at least 9.5em), the value column takes only what its content needs, and the figure takes the rest. A row name with a note must not wrap word by word.
- In difference charts the value column is 36% wide and left-aligned, because its explanation is a sentence, not a number.
- In a narrow card or on a phone (the chart itself narrower than 620px), nothing sits side by side: the row name, the figure and the values each take a line.
- If baseline labels overlap in the narrowest figure column (230px, on a 320-wide screen), `charts.py` moves one down a line. `scripts/check` checks hand-written labels for overlap by the same rule.
- If more than three baselines crowd together, lines get long, so move one into a legend or a table.

## 11. Term tooltips

Industry terms are explained in dotted-underline tooltips, not in the body. Term explanations that used to take a whole paragraph move out of the sentence, so sentences get shorter.

- `fill.py` wraps the "find" words from the glossary of the report language (`locales/<code>/glossary.md`) in `<span class="term" tabindex="0" data-term data-en data-def>`. Do not write these by hand in the body fragment.
- The same term is wrapped only once per section (`section`), at its first occurrence. The header (`header`) counts as a section too. From the second occurrence in the same section there is no underline.
- Longer words are matched first ("interval of the difference" before "interval"). Words with letters attached in front are not wrapped; suffixes attached after are allowed (in Korean reports, particles).
- Not wrapped: number macro output (`.ratio`, `.delta`, `data-ref`), charts and SVG, links, code, `summary`, quotes, the references section, the glossary section.
- The tooltip shows on hover, keyboard focus, or click. Clicking elsewhere or Esc closes it. Near the window edge it is pushed inward, and if there is no room below it shows above.
- One tooltip (`#term-tip`, `role="tooltip"`) is shared with the evidence tips (section 14), and the shown element gets `aria-describedby`. Width is up to 300px, text 12.5px, background `--ink` and text `--surface`.
- The glossary section at the end is a collapsible block "N terms". When printing, tooltips are hidden and this box is expanded.
- `scripts/check` reports tooltips with empty definitions and terms not wrapped at their first occurrence in a section. Whether tooltips go outside the window is checked by `tipOut` in `__reportCheck()`.

## 13. Reader's bar and role chips

The contents are grouped into the four groups of section 15, and each link carries the state of its section as a shape (and, in the rail, its short word).
Below 1400px the contents are the top row of the bar. At 1400px and wider they move to a rail that stays at the left of the text column (216px, the text column keeps its 1072px), the bar keeps only the role chips, and once the first screen is out of view the rail shows the verdict badge and line above the menu, so the answer stays in sight on every section.
`fill.py` builds both from the body's `nav.jump` and the sections' `data-q`; the body only lists the links.

| Rule | Source |
|---|---|
| The reader's bar (`#bar`) sits right under the decision, where the evidence starts, and follows from there with `position:sticky`. Nothing but the masthead comes before the verdict. `fill.py` builds the bar in place of the body's `nav.jump`. The top row is the contents (section jumps, first a link back to the verdict); the second row holds the role chips. The status line appears only when chips are on: at 1100px and wider beside the chips, otherwise under them. | U01, U05, U73 |
| Spacing inside the bar uses tokens. Top and bottom space and the gap between rows are `--space-2`, between chips `--space-2`, between a row name ("Contents", "Roles") and its first item `--space-3`, between the bar and the body `--space-5`. Chips are 30px at 1440, and 44px below 640px and on touch screens. The row names share one column, so the two rows read as a small table | U26 |
| The bar background spans the full window width, and the content inside follows the same maximum width and side margins as the body. At rest it is ruled like a section head: an ink rule above and a hairline below, as wide as the text. Only when the body passes underneath (after it sticks) does it swap the rules for a thin line and a shadow at the bottom | U12 |
| After it sticks, scrolling down collapses the chip row and leaves the contents row and the status line. Scrolling up even a little, or keyboard focus reaching the bar, expands it again. Bottom margin grows by the collapsed height so the body does not jump. It changes instantly, without motion | U73 |
| Contents links are drawn one step weaker than chips: plain text with no border, and the ink color, an underline and `aria-current="location"` on the section in view. The weight does not change, so the row does not shift when the current section changes | U07, U12 |
| When a row overflows, it scrolls sideways without wrapping. Mouse drag (a click after a drag does not count as a press), trackpad, wheel and Shift+wheel, touch swipe, and keyboard (an item reached with Tab is scrolled into view) all work. The scroll bar is hidden, only the side with more content fades at the edge, and a small arrow button appears (moves 80% of a screen, hidden at the end). The pressed chip and the current section are scrolled into view from the start | U26 |
| A pressed chip is marked by a pale series-color background, a dark border, a check mark and weight. Black fill would draw the eye before the verdict stripe, so it is not used. Border contrast is 3:1 or more against both the chip background and the bar background (`--chip-on` 8.0 on the pressed fill, 9.39 on white) | U10, U12, U28 |
| Sections, cards and blocks get `scroll-margin-top` equal to the open bar height (`--bar-h`). After a jump, the target heading must not be hidden under the bar, and the section it lands on is the one marked in the contents row | U73 |
| When at least one chip is on, the status line in the bar reads "Marketing, Product (PM) in view (blocks that any chosen role reads), 7 blocks for other roles hidden Show all". Links opened with `#roles=` show the same, and the same sentence goes into the print header | U73 |
| The leading chips are All and the main four (leadership, marketing, product, strategy). The other five expand on the same row under "Other roles 5". If a hidden role is selected, it opens expanded | U07 |
| Each chip shows the count of that role's blocks in small text. At 0 the chip is dimmed, and its tooltip says "This data has nothing for this role to see. The data gaps section lists what is needed" | U07 |
| Several roles combine as a union. "All" is exclusive: choosing a role turns it off, turning all roles off turns it on, and pressing it clears all chosen roles | U74 |
| Hidden blocks are collapsed, not removed. Each section keeps one line, "N for other roles hidden, expand", and clicking a link that points to a hidden block, or arriving at its URL, expands that section | U06 |
| The chip group is `role="group" aria-label="Roles reading this"`, and chips are `button[aria-pressed]`. Pressed chips are marked by a check mark and weight as well as color, and the status line is `aria-live="polite"` | U26, U28 |
| Below 640px and on touch screens, chips, jump links and expand buttons are 44px tall | U26 |

The status line, tooltip and labels above are the English strings. Each language takes them from `locales/<code>/strings.json`.

- The verdict, key numbers, decision, the background section, metric definitions, the trust group, gap cards, and blocks with SRM or a guardrail flag are always shown.
- With JavaScript off, the chips are hidden and the contents links and all blocks are shown.
- The bar is below the decision, so it takes no height from the first screen. The first-screen rule (up to the recommendation sentence within 810px) stays the same. Do not cut text or content units.
- To check, pass a role list in the browser, like `__reportCheck(["marketing","pm"])`. With that selection it measures overflow, text overlap, empty sections (`roles.emptySections`) and the first screen, then restores the original selection.
- It also returns, after jumping to each link: headings hidden by the bar (`anchorsCovered`, `__anchorCheck()`), spacing inside the bar and between the bar and the body (`bar ...` in `tightAt`), sideways scrolling, edge marks and keyboard reach when bar rows overflow (`bar.problems`, `__barCheck()`), the hidden count (`roles.hiddenBlocks`), whether the status line shows (`roles.statusShown`), and dead links (`roles.deadLinks`, `__deadLinks()`).

## 14. Layout and design rationale

The template was rebuilt on 2026-12-08 against the dashboard and chart design canon. This section says what the layout is and why, so a later change can be judged against the reason and not against taste.
An ID is an entry in `references/knowledge/`. A name with a link is a source read for the redesign that has no entry yet.

| Name | Source |
|---|---|
| Few | Stephen Few, "Common Pitfalls in Dashboard Design" and "Bullet Graph Design Specification" (U78, U79) |
| Tufte | Edward Tufte, data-ink and "Sparkline theory and practice" (U29, U80) |
| IBCS | Hichert and Faisst, [IBCS for the ISO TC37 forum](https://www.ibcs.com/wp-content/uploads/2023/06/IBCS-for-ISO-TC37-forum-15_2023-06-07_jf.pdf): the same meaning looks the same; a title names who, what and when |
| Knaflic | Cole Nussbaumer Knaflic, [My guiding principles](https://www.storytellingwithdata.com/blog/2017/8/9/my-guiding-principles): remove the non-essential, make it clear where to look, words make a graph accessible |
| WBR | Amazon's Weekly Business Review as described by Commoncog (D48): fixed shapes, explain only the exceptions |

### Reading path

| Step | Block | What the reader gets | Why here |
|---|---|---|---|
| 1 | Masthead | What the report is, the period, the data | Small, so the verdict is the first thing read |
| 2 | Verdict `#verdict` | The question, the state, the conclusion, the reason | Answer first (U01, W24). The eye starts at the top left (U03) |
| 3 | Key numbers `#kpis` | Three numbers, each with its comparison, n and confidence | A number needs "compared with what" next to it (Few) |
| 4 | Decision `#decision` | What to do, why, what would change it, who does what by when | A decision report states the action (Knaflic) |
| 5 | Reader's bar `#bar` | Contents and role chips | Overview first, details on demand (U05). It filters only what follows it |
| 6 | Background `#context` | The service, the attempt, where to look | The reader who goes on needs the frame before the evidence (W11) |
| 7 | Evidence | Metric definitions, funnel, metrics, caveats | Each section opens with its claim (U23, U36) |
| 8 | Appendix | Change log, data gaps, references, glossary | Supporting material last (U06) |

- One left edge. Every block starts on the same left edge, so the eye runs down one line (U21). The status stripe of the verdict hangs in the page margin for that reason.
- Three focal points on the first screen: the verdict line, the row of numbers, the decision panel. Nothing else there is filled or large (U09, U10, U16).
- A section head is a rule, a small name and a claim. The small name finds the section; the claim is what a skimming reader takes away (U02, U23).

### Grid

| What | Rule |
|---|---|
| Page | One column, 1120px at most, 24px side padding (1072px of text), 14px below 560px |
| Key numbers | Three equal columns, a 40px gutter with a hairline in it, an ink rule above and a hairline below |
| Decision panel | Two columns in the ratio 5 to 6 with the same gutter |
| Metric row | A stub of 31% (name, state, number, n), then the reading and its chart from 35% on. One metric per row |
| Two-up units `.two` | Columns of at least 320px, 40px gutter |
| Tables | As wide as their content, not stretched to the page. Row charts and the scorecard take the full width |

The page is one flat surface. Structure comes from three weights of rule and from space: an ink rule opens a section, the key numbers and the reader's bar; a mid-grey rule opens a metric group and closes a table head; a hairline opens every unit and separates rows.
Boxes around every block were removed because they carried no data (U29, U14) and space groups before lines do (U20).
Experts disagree here: a box is the strongest grouping cue (common region, U19). We kept exactly one, the decision panel, because when every block was boxed the boxes no longer told blocks apart (U79).

A metric card is a row, not a tile in a three-column grid. A tile was 276px wide inside, which squeezed every chart and left holes when neighbors differed in height.
A row puts name and number where the eye scans down (U03, U22), keeps the reading directly above its chart (U36) and gives the chart about 680px. The same frame repeats for every metric (U32, WBR's fixed shapes).

### Type scale

| Size and weight | Where |
|---|---|
| 32px, 600 | The verdict line, and only there (U09) |
| 30px, 600 | Key-number values |
| 28px, 600 | Metric values |
| 22px, 600 | Section claims (`.takeaway`) |
| 20px, 600 | The recommendation sentence, the report title |
| 17px and 16px, 600 | Unit titles (`.card h3`), metric names, caveat titles |
| 15px | Body text. 16px for the verdict reason |
| 14px | Tables, lists inside the panel and the caveats |
| 13px to 13.5px | Notes, n lines, folded-block labels |
| 12px to 12.5px | Small names, chart text, tags, the tooltip. Never smaller (section 8) |

- Small names (section, panel, masthead, bar rows, the labels of the reading strip) are 12px, 600, uppercase with letter spacing in Latin scripts. In Korean and Japanese the weight and the grey carry them.
- Digits have one width wherever numbers are compared: tables, charts, key numbers, rates and changes (U76). Numeric cells are right-aligned (U22).
- Headlines (`.verdict-line`, `.takeaway`) use balanced line breaks, so a two-line claim does not end on one word.

### Color roles

| Role | Tokens | Where |
|---|---|---|
| Text | `--ink`, `--ink-2` | All text. Series colors never color text |
| Rules | `--ink`, `--rule`, `--line` | The three weights of rule |
| Fill | `--inset` | The decision panel. Small inset notes: the guardrail line, a query box |
| Focus data | `--s1` | The latest period, the value dot, the funnel step to fix |
| Context data | `--mute` | Earlier periods, the other funnel steps, last year |
| Categories | `--s1` to `--s5` | Only `stack`, `stage_mix` and `slope`: blue, mauve, violet, then two cool greys |
| State | `--good`, `--warn`, `--bad`, `--hold` | The verdict stripe, badge shapes, the fill of `warn` and `bad` badges, the words on the bad side |
| Interaction | `--focus`, `--chip-on` | Focus rings, pressed chips |

Experts disagree on state color. IBCS practice paints good variances green and bad ones red. Few and Tufte keep the display neutral and mark only what needs attention, because a color on every row marks nothing and red against green fails many readers (U79, U28).
We follow Few and Tufte and keep the IBCS idea of polarity: the bad side gets the color, always with a shape and a word (U26); `good` and `hold` get an outline, not a fill. The accent stays in one place per view (U66).

### State and attention

- A state is a shape and a word; color only repeats it (section 3). On the first screen the only filled badges are the verdict and the numbers that need a second look.
- The scorecard answers two questions per row, signal and distance to target, with a bullet graph and a banded trend line in place of colored dots (U78, U80, `references/frameworks.md` section 6). Only rows that need explaining get a sentence (D48).
- The funnel draws every bar grey and the step that loses the most in the series color.
- Numbered lists that ask for action (next actions, where to look) share one drawing: an outlined numeral. Filled numerals would compete with the verdict line.

### Evidence on hover

Every number a reader might doubt says what it comes from: numerator and denominator, the interval, the limits, the basis of a target. Macros and charts write that into `title`; do not write it by hand.

| What | How it shows |
|---|---|
| Any element with a `title` in the body | The help cursor |
| Inline text with a `title` | A dotted underline, like a term |
| A table cell with a `title` | A tint while the pointer is on it |
| A chart mark with an SVG `<title>` | It dims while the pointer is on it |
| A period column of a chart over time (`.c-hit`) | A crosshair cursor and a guide line down the column |

- The page script opens the text in the shared tooltip at once, on hover and on tap. The browser's own tooltip is slow and never shows on touch screens.
- The `title` stays in the file for readers without scripts and for screen readers. While the tooltip shows, the text waits in `data-tip` so the browser does not show it twice.
- A `title` written on several lines (a period column) opens as a small card: the first line in bold, then one fact per line. While it shows, a `title` on a cell around it waits too, so the browser does not open that one underneath.
- Table cells are not keyboard stops: a scorecard would add sixty of them. A chart over time is one stop, and the arrow keys move along its periods. The same values are in the visible text, in "Show as table" or in the card's folded block.
- Paper has no hover, and many readers never hover. What the verdict rests on is in the visible text; a tooltip only adds where a number comes from. The scorecard's difference intervals and process limits are still tooltip-only: when one of them carries the argument, write it in the row's `why` or in the text under the table.

### Forms taken from practice

A second survey looked at the chart and page forms practitioners publish (NHS "Making Data Count", ONS, IBCS 2.0, experiment tools, Wilke, Robbins, the NYT graphics desk). What the template takes from it, and what it leaves:

| Form | Taken | How, or why not |
|---|---|---|
| Summary table with signal and target as two separate marks per row, worst first | Yes | The scorecard's two columns; rows below the floor first inside each objective. The orange, blue and grey icons are not taken: red stays on the bad side only, with a shape and a word (U79) |
| A fixed chart frame: claim, measurement, source | Yes | Card title or reading, `"sub"`, `"source"` |
| Trend with process limits and a target line; 6 weeks beside 12 months | Partly | `signals` draws each metric with its limit band, center line and judged window; scorecard trends and long sparks draw the band; `bars` and `line_ci` draw floor and target lines. The two-panel 6-12 chart needs a year of weekly data and is not drawn |
| A process behaviour chart large enough to read: limits, center and latest value written on it | Yes | `signals` gives a judged special cause a row of its own with a 200px plot and every other metric a 160px plot, two to a row; metrics inside their limits fold under one line when any signal is shown. The three limit values and the latest value sit beside the plot at their own height |
| Small multiples on one scale, one panel per segment (Tufte; Cleveland's trellis) | Yes | `funnel_small`: every funnel takes its own first step as the full width; segments under 100 are left out by name |
| Table lens: a table of rates with a mark only where a cell differs beyond its interval | Yes | `step_table`. The glyph carries the mark and the tint repeats it; cells on fewer than 30 are left with their counts |
| Opportunity sizing from the best segment | With a label | `opportunity` says on the chart that it is simple arithmetic and an upper bound, and names a best segment only when its interval is clear of the average |
| Variation and assurance as two words per metric (NHS "Making Data Count") | Yes | Common cause, special cause of improvement or concern; assurance against the target only while the process is stable. A count that spend buys is an increase or a decrease, never an improvement. The orange and blue icons are not taken |
| A grouped menu with a state per item | Yes | Four groups order the contents; a shape per item repeats its section's state (section 15) |
| Funnel as a trapezoid or a flow diagram | Behind a switch | Bars from one baseline stay the default and the printed form. The trapezoid is taken only with widths that are the counts themselves (the usual funnel shape pads small steps or scales by area, a lie factor above 1), and the flow only with one even scale, so its lost streams are as thick and as wide as their counts. A step that changes its unit of count is marked once |
| Forest plot for experiments: shared zero axis, grey when the interval crosses 0 | Partly | `delta` has the shared axis and now the grey dot. Baseline and variant values stay in the folded table, not in columns |
| Dot with whiskers, never bars with error bars; say what the interval is | Yes | `interval`, `delta`, `line_ci`; each row names its interval and level. Two-level whiskers are not drawn |
| Segment dot plot ranked by value with an overall line | Partly | Ranked by value. No overall line: each row is compared with the rest of the rows, and a line that includes the row itself would contradict the word on the row |
| Funnel as baseline-aligned bars with n and conversion written out | Yes | `funnel`; the other two forms are optional views of the same steps |
| Stacked bars up to four parts, a slopegraph for two periods | Partly | Guidance only (section 5). The limit stays at five so existing reports still build |
| A stacked page written by the author: one screen only at the top, the score first, exploration last, nothing essential in a tooltip | Yes | Sections 1 and 14 |
| Margin notes beside cards | No | The stub of a metric row already holds the name, the number and its n in the margin position; a second margin would take the width the charts need and fold away on a phone |

### Narrow cards and phones

Layouts switch on the width of the block itself (container queries), not of the window. A half-width column on a wide screen is as narrow as a phone.

| Block | Switches below | What changes |
|---|---|---|
| Key numbers, decision panel | 860px window | One column; hairlines between the numbers |
| Metric row | 700px list width | The stub goes above the reading; the state badge moves to the right of the name |
| Row charts (`funnel`, `interval`, `delta`, `dumbbell`, `stage_mix`) | 620px chart width | The row name on its own line, the mark across the full width, the values on a line of their own |
| Signals | 640px chart width | The two-column grid becomes one column, and a wide row puts its plot under its text. The plots keep their height |
| Funnel as a flow | 104px per step | Narrower than that, the flow scrolls sideways inside its own box; the bars form needs no scrolling |
| Small funnels | 260px per funnel | As many columns as fit; one column on a phone |
| Scorecard | 760px chart width | Each key result becomes a block: name, period values with their period names, signal, bullet graph, trend |
| Fact list `.facts` | 560px window | The name above its value |
| Other tables | Always inside `.table-wrap` | Sideways scroll with the first column fixed (section 4) |
| Reader's bar | Row overflow | Sideways scroll with edge fades; chips and links 44px tall below 640px |

### Print

- The same light page. Buttons, the contents row and the chips are dropped; the role status line stays when a filter is on.
- A unit, a figure or a table row is not split across pages, and a heading stays with what follows it.
- The stripe of the verdict moves inside the text column, and the decision panel gets a rule because printers often drop backgrounds.
- On a portrait page the scorecard prints as blocks, the period charts print their default grain with its table, and the glossary is opened.

### What did not change

The first-screen rule (section 1), the order of the first three sections, every class name and data attribute the scripts read, and the chart markup. Additions: `data-label` on scorecard cells, the row name of the contents row (`.bar-label`), a first contents link back to the verdict, `data-q` on sections, the reading strip (`dl.sowhat`), the rail (`nav.rail`), and `data-obs`, `data-sigs`, `data-base` and `data-judge` on figures that the checker reads.
`fill.py` puts the reading (`.metric-read`) above the chart in every metric card, whatever order the body wrote them in.

## When changing the template

If you changed the template CSS, run `python3 -I scripts/selftest.py` and section 9 again.
Do not change the template for one report. If a shape is needed only for that report, express it with a table or sentences in the body fragment.
