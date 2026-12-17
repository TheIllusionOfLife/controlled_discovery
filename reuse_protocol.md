# Can a learner decide when to reuse its own procedure?

Freeze before inference. [Study 27](execution_report.md) left unequal retry
opportunities. Here the paired unit is one new training history. The eight
histories share a model and coach. They are replications under varied inputs,
not independent model populations.

## Acquisition

* Run the local pinned Gemma 4 26B profile. Use the eight previous variable
  mappings, separate seeds and six sampled practice tables per history
  (learn28). Each fresh context first proposes an arithmetic expression
  for hits with a binary measurement and asks a question after three
  execution examples. Share these two calls across conditions.
* In each history the current Codex session answers once in Japanese,
  up to 120 characters, using that draft, examples and question. Explain
  concepts or errors without supplying executable code. Compare with the
  same fixed conceptual explanation across histories and with private
  review. No evaluation outcomes until all histories finish.
* Give each arm two revision calls regardless of success. Supply its last
  attempt, output and expected counts on the first three then the other
  three practice tables, the shared question and the assigned advice.
  Match seeds, shuffle order and cap every training call at 160 tokens
  with temperature 0.4. Equal learner calls leave prompt lengths, actual
  tokens and coach effort unequal. No extra retries.
* Keep the earliest strict whole-response expression giving exact hits
  on all 620 tables with totals 8 or 12. Restrict arithmetic as before.
  Do not disclose this audit to Gemma. Track the three pass flags including
  regressions. A separate process checks the saved digest and repeats the
  audit. Only the expression and its variable mapping carry over.

## Transfer

Draw three disjointly seeded panels per history (transfer28). Each has 19
equally likely strata, four candidate instruments with four colors each and
two binary mineral attributes. Exclude color pair sizes 8 and 12 for
(0,1) and (2,3). Require different unique best instruments for two goals
on the same panel. This selects for conflict and limits external validity.

1. Predict both attributes by majority in each color. Enumerate all 16
   possible binary prediction maps per attribute to score each instrument.
2. Distinguish a uniformly drawn pair of distinct strata by color. Count
   all 171 unordered pairs.

Ask once for a direct choice per panel and goal. Give each arm a separate
choice of whether to delegate to its stored procedure or keep this direct
choice. Supply the procedure's source task and the fixed adapter that
combines two binary calls per attribute. Show absence explicitly if empty.
Use greedy enum decoding with an eight-token cap, both label assignments
for delegation, and shuffled condition order. Average the two outcomes.
Execution chooses the first maximum. Missing, invalid or declined delegation
leaves the direct answer in place. Invalid direct answers receive the
uniform expectation. Score forced delegation on the same cases.

## Decision

Report acquisition counts and paired changes, direct, automatic and elected
mean utility by goal, delegation conditional on availability and label
disagreement. Report trajectory wins, ties and losses. Require a live gain
of at least two percentage points over both controls on prediction and
no more than one point loss against either on separation to advance
interactive coaching. Separately call reuse selective for an arm only if
it gains at least two points over direct on prediction, loses at most one
on separation, and delegates at least 25 points more often on prediction
among available cases. Treat missing coverage as inconclusive. These
are descriptive thresholds. The adapter, verifier, memory and tool
description are supplied. No claims of general reasoning gains, human
transfer, unconstrained tool discovery or weight changes follow.
