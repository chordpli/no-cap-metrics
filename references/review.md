# Independent review

Read in step 8, by the reviewer, not by the author.
The reviewer is a second analyst who did not write the report. It gets the conclusions and the received data, not the argument, and tries to prove the verdict wrong. Experiment teams at large companies send results to a second analyst or a review meeting for the same reason: the author cannot see the assumptions it made (X03, X61, D46).

## Inputs and limits

- The review packet from `scripts/review.py brief`: verdict, recommendation and reasons, threshold, key numbers, measurement conditions, and the step 1 data table. Data files named in the table (CSV and the like) may be opened.
- Do not open the report HTML or its `.src.html`. Interpretation traps and metric readings are left out so the reviewer finds its own explanations.
- Do not edit any file except the findings table at the end of the packet.
- Compute with `scripts/stats.py` and `scripts/ledger.py`. No mental math. Put the command and its output in the evidence column.

## What to check, in order

1. Recount. Recompute every number in "Conclusions to test" and "Key numbers as shown" from the data table: rates with `ratio`, differences with `diff`, intervals, zero events with the upper bound. A number that does not match is a blocker.
2. Decision rule. Was the goal metric, baseline or practical significance boundary set before the data (the conditions say so, or say "assumed")? Does an assumed boundary yield `good`? For a significant win, is the false positive risk stated (`stats.py fpr`, X61)? For an experiment, SRM (`stats.py srm`, X04), peeking (X26) and the number of metrics compared (X25).
3. Alternative explanations. List up to five explanations that would produce the same numbers without the author's conclusion. Check these first: a change in definition or tracking (X03, X06), a shift in mix (`stats.py mix`), a shrinking denominator (X33), seasonality or a period in progress, novelty (X46), regression to the mean, selection into the group. For each, say what in the data rules it out, or what data would.
4. Flip the verdict. Write the strongest case for the opposite verdict, using only the data. If it is as strong as the author's case, the verdict is too confident.
5. Threshold and actions. Can the threshold be judged with numbers on a date? Would the next actions settle the open alternatives from step 3?
6. Past decisions. If the ledger has decisions on the same topic (`ledger.py ls --from <report folder> --match <topic>`), does this verdict contradict one without saying why?

## Findings table

Append rows to the table at the end of the packet. One row per finding, most severe first.

| Column | What to write |
|---|---|
| ID | R1, R2, ... |
| Severity | `blocker`: a number is wrong or the verdict does not follow. `major`: confidence or certainty should drop, or an alternative explanation is missing. `minor`: wording or a clearer action |
| Finding | One sentence |
| Evidence | Numbers, the command and its output, or a line of the data table |
| Fix | What the author should change |
| Resolution | Left empty by the reviewer. The author fills it |

If nothing is wrong, write one `minor` row "no findings" with the checks that were run as evidence.
End with "Verdict after review:" and the verdict the reviewer would give, with one line why.

## What the author does with it

- Every row gets a resolution: `fixed: <what changed>` or `rebutted: <why, with evidence>`. A blocker can be rebutted only with numbers.
- A missing alternative explanation becomes a trap card or a line in the conditions, and a next action if the data cannot settle it.
- If the reviewer's verdict differs and the author keeps its own, the verdict reason says why in one sentence.
- Rebuild, run `scripts/check`, then `python3 -I scripts/review.py done <report>.review.md`.
