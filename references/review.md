# Independent review

Read in step 6, by the reviewer, not by the author.
The reviewer is a second analyst who did not write the report. It gets the conclusions and the received data, not the argument, and tries to prove the verdict wrong. Experiment teams at large companies send results to a second analyst or a review meeting for the same reason: the author cannot see the assumptions it made (X03, X61, D46).
Review as a senior analyst would before the report goes to a decision meeting. A report can pass `scripts/check` and still be wrong: a change measured against a week with paused ads, a cause named without its decomposition, a spend decision with no cost on the page. Those are the errors this review exists for.

## Inputs and limits

- The review packet from `scripts/review.py brief`: verdict, recommendation and reasons, threshold, key numbers, metric definitions, the comparisons and their bases, the claims of cause and absence, the ladder tests, sizing and owners, the provenance list from `review.py trace`, and the data table. Data files named in the table (CSV and the like) may be opened.
- Do not open the report HTML or its `.src.html`. Caveats and metric readings are left out so the reviewer finds its own explanations.
- Do not edit any file except the Recount, Senior analyst checklist and Findings sections at the end of the packet.
- Compute with `scripts/stats.py` and `scripts/ledger.py`. No mental math. Put the command and its output in the evidence column.

## What to check, in order

1. Recount. Recompute at least 10 numbers from "Conclusions to test", "Key numbers as shown" and the comparisons table: rates with `ratio`, differences with `diff`, intervals, zero events with the upper bound, mix splits with `mix`. Write each in the Recount table with its command and output. A number that does not match is a blocker.
2. Senior analyst checklist. Answer every item A to L in its table, `pass` with evidence or a finding ID. The questions and what counts as a finding are below.
3. Decision rule. Was the goal metric, baseline or practical significance boundary set before the data (the metric definitions say so, or say "assumed")? Does an assumed boundary yield `good`? Put in another plausible objective for the attempt (the goal row): does the verdict flip? Praise gets the same test as criticism (novelty, mix shift, pulled-forward sales). For a significant win, is the false positive risk stated (`stats.py fpr`, X61)? For an experiment, SRM (`stats.py srm`, X04), peeking (X26) and the number of metrics compared (X25).
4. Alternative explanations. List up to five explanations that would produce the same numbers without the author's conclusion. Check these first: a change in definition or tracking (X03, X06), a shift in mix (`stats.py mix`), an abnormal base period, a shrinking denominator (X33), seasonality or a period in progress, novelty (X46), regression to the mean, selection into the group. For each, say what in the data rules it out, or what data would.
5. Flip the verdict. Write the strongest case for the opposite verdict, using only the data. If it is as strong as the author's case, the verdict is too confident.
6. Past decisions. If the ledger has decisions on the same topic (`ledger.py ls --from <report folder> --match <topic>`), does this verdict contradict one without saying why?

## Senior analyst checklist

| Item | Check | Finding when |
|---|---|---|
| A | Baseline integrity | The data table marks a period abnormal (paused ads, outage, tracking change, holiday) and a change, mix split or attribution is measured against it; or the headline and the cards use different bases for the same metric. Recompute against the last normal period with `stats.py mix --base ... --abnormal ...` and `diff`; if the conclusion changes, it is a blocker |
| B | Attribution | "Main driver", "mostly because of", "most of the rise" without a decomposition number and its base, or graded confirmed when only the abnormal base supports it |
| C | Cost and unit economics | A spend, acquisition or ads decision with no spend, CPM, CTR, CPC, cost per sign-up or cost per activated user on the page, and no request for them as the first action with a date. No learning-budget framing while revenue is near zero. The cost of what sign-up gives away (points, credits, trials) ignored. A segment with meaningful exposure and zero conversions without a stop rule from its upper bound |
| D | Behaviour change | The recommendation changes nothing the team does, or "hold" and "keep" do not say what stops or starts; "expansion" not defined in budget or campaign count |
| E | Design | A comparison without random assignment called an experiment, or read as cause; attribution rule, unit of count and denominator construction not stated. For a test: a window, look or threshold that differs from the plan without saying so, an action that reads the goal metric before the planned look, an assumption (significance level, guardrail margin) shown as part of the plan |
| F | Power realism | A threshold or a per-segment re-judgment that cannot pass or fail with the n it will have on its date (`stats.py threshold <n> <p> --expected <rate>`); a cohort that mixes a policy change; a test sized on all traffic when only some people are eligible; an MDE the change cannot plausibly reach; a sizing metric that differs from the metric of the action that runs it |
| G | Provenance | A number in the packet that is not in the data table (see the provenance list); a check on one cohort that cites another cohort's number; a proxy (people came back) used as proof that a different event (reuse) is recorded |
| H | Consistency | A count of rows below the floor that disagrees with the statuses under one rule (whole interval below the floor is below; an interval across it is at the floor); one metric with two definitions in two places |
| I | Ladder gaps | A test whose prediction and rejection leave results that decide nothing, with no unclear zone and its action; a test that measures a quantity mixing several cohorts |
| J | Unused data and unsupported claims | A data section no number of the report uses that would change a claim (the provenance list names them); an absence claim ("no bottleneck") without a number |
| K | Metric fit | A verdict metric whose window does not fit how often people need the product (a 7-day reuse rate on a one-shot product) with no secondary metric proposed (`references/frameworks.md` section 13) |
| L | Ownership | No named decision owner (a role is fine) for the decision date; every next action unassigned |

`scripts/check` already warns on part of this (two bases for one value, a base listed as abnormal, a spend decision without cost, an observational section without its design, a sizing whose metric differs from its action, a below-floor count that disagrees, an absence claim without a number, a ladder gap, missing owners). The checker reads markup; the reviewer reads meaning. Check every item even when the checker passed.

## Findings table

Append rows to the table at the end of the packet. One row per finding, most severe first.

| Column | What to write |
|---|---|
| ID | R1, R2, ... |
| Severity | `blocker`: a number is wrong, the base is abnormal and changes the conclusion, or the verdict does not follow. `major`: confidence or certainty should drop, an alternative explanation is missing, or a checklist item fails. `minor`: wording or a clearer action |
| Finding | One sentence, starting with the checklist item letter when it comes from one ("A: ...") |
| Evidence | Numbers, the command and its output, or a line of the data table |
| Fix | What the author should change |
| Resolution | Left empty by the reviewer. The author fills it |

If nothing is wrong, write one `minor` row "no findings" with the checks that were run as evidence.
End with "Verdict after review:" and the verdict the reviewer would give, with one line why.

## What the author does with it

- Every row gets a resolution: `fixed: <what changed>` or `rebutted: <why, with evidence>`. A blocker can be rebutted only with numbers.
- A missing alternative explanation becomes a caveat card or a line in the metric definitions, and a next action if the data cannot settle it.
- If the reviewer's verdict differs and the author keeps its own, the verdict reason says why in one sentence.
- Rebuild, run `scripts/check` and `review.py trace`, then `python3 -I scripts/review.py done <report>.review.md`. It fails while a finding is open, while the Recount has fewer than 10 rows with a `stats.py` command, or while a checklist item has no result and evidence.
