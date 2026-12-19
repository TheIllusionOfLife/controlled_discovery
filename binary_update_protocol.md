# Do separate yes/no questions track the evidence?

[Study 42](update_format_report.md) found that direct name answers
could be stable even when the evidence reversed. Test each hypothesis
separately, with no need to generate a joint label. Freeze this
protocol and runner before inference.

## Matched questions

Use all 80 [raw histories](evidence/format42/learn.jsonl). Preserve
the initial premise, both hypotheses' predictions, both observations,
order, vocabulary, seed and budget. These are noiseless predictions.
One of X and Y is true. In fresh sessions ask about X and Y separately.

* Match asks whether that hypothesis's predictions agree with both
  observations. Yes means keep.
* Conflict asks whether at least one observation contradicts its
  predictions. No means keep.

For each question cross the yes/no assignment to A and B with the
two printed line orders. Keep the decoding list A then B. Randomize
the 16 requests within each history using a fixed seed. Use the
pinned local Gemma 4 26B profile, greedy decoding, 2,048 context and
12 output tokens. Collect 1,280 responses. A capped or invalid response
fails the corresponding decision. Preserve the log, resume only into
a new directory from a verified prefix, seal the decoded answers and
score separately.

## Decision

Combine X and Y at the same layout. Each wording uses two calls.
Rejecting both is an error. Require the exact survivor set for each
wording individually and measure success under **both** wordings on
the same evidence and layout. This stricter test uses four responses
per history and layout. It cannot select a favorable wording.

* For the 16 informative pairs match the layout under opposite second
  observations. Require X alone when X is right and Y alone when Y is
  right. Four layouts give 64 pairs.
* With a redundant second experiment, require preservation of a
  decisive first observation (32 histories, 128 decisions) or retention
  of both possibilities (16 histories, 64 decisions).

Require 80% in each of these three categories under both wordings.
Compare with the archived [letter](evidence/contradiction41/learn.jsonl)
and [name](evidence/format42/learn.jsonl) answers. The new policy uses
more requests. Report invalid and empty decisions separately.

Measure whether one hypothesis's answer changes when the evidence
reverses, whether that change is correct, and whether opposite questions
elicit opposite answers. Report yes frequency, stability across layouts,
vocabulary effects and changes when only the assignment or line order
changes. All rates describe a dependent grid of prompts. They measure
evidence use in an externally specified task with a fixed experiment.

## Exploratory order comparison

A post hoc comparison of the primary log found that reversing the two
observations often changed the surviving set. Those histories used
different seeds. Retest all 32 informative histories with the two
prediction and observation blocks exchanged. Keep the original seed,
question, budget and answer layout fixed. Collect 512 new calls. Check
agreement with the previously collected reverse histories. Report
changed sets, paired gains and losses and success in both orders.
This follow-up leaves the primary decision unchanged.
