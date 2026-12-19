# Does explicitly identifying contradictory predictions improve updating?

[Study 40](stopping_report.md) found only nine correct updates out of
48 pairs of opposite informative results. Hold the chosen experiment
fixed. Test whether Gemma can identify contradictions in isolation
and use its own judgments to combine two observations.

## Freeze before inference

Use the [study 39](memory_action_protocol.md) binary, noiseless predictions
and the same final question, seed and three rotations of the survivor
options. Keep both vocabularies and both X/Y display orders. Include
all 32 ambiguous-then-informative histories and all 48 histories ending
in a redundant measurement. The other 32 histories, with two decisive
observations, cannot isolate either reversal or retention and are excluded.

First ask which hypothesis has a prediction that contradicts one
observation, with choices X, Y or neither. Collect all 24 displays in
three rotations, once each. No other observation is visible. For each
history cross the first and second conflict rotations independently
with all three survivor rotations. Match all three rotations across
the two possible informative results.

Run the following conditions in seeded random order within each history.
Reuse a response whenever the two displayed judgments coincide for a
given history and final layout. Record each distinct request once.

* Direct repeats the 240 original requests without an extra line.
* Blank adds one line showing two unknown conflict judgments.
* Own adds the two decoded judgments, retaining mistakes. This is the
  primary intervention. The model sees both original observations.
* Oracle supplies the true conflicts. On informative pairs also test
  reversing the correct second conflict, holding the first fixed.
  Both are diagnostics with externally provided information.
* Rule removes every hypothesis marked as contradicted in either
  model judgment using code. An empty set fails. This diagnostic
  measures the consequence of outsourcing the final combination.

Use local Gemma 4 26B with the pinned [profile](human_pilot.py),
greedy decoding, 2,048 context and 12 output tokens. Calls use fresh
conversations. Invalid or capped responses fail the affected paths.
Preserve the raw log, resume only from an exact completed prefix in a
new directory and seal the decoded answers before scoring.

## Decision and diagnostics

A pair passes only when the answer is X alone for X's result and Y
alone for Y's result. Count eight ambiguous displays × two directions
of the distinguishing experiment × 27 layouts, or 432 pairs. Direct
and blank are each replicated across the nine conflict layouts.
Require at least 80% for own, at least ten percentage points over
both direct and blank, and no deterioration against direct on either
redundant control. The controls require preserving a decisive first
observation (864 paths) or retaining both compatible hypotheses (432).

Report gains and losses, identical answers across opposite outcomes,
individual outcome accuracy and performance on the two types of
isolated conflict. Check the fresh direct answers against study 39.
Break down results by vocabulary and hypothesis order. Compare the
model and the rule on the same inputs. The layout combinations are
dependent, and the model gets extra calls. This measures updating with
supplied predictions and an externally specified procedure.

## Exploratory test after primary scoring

The model often failed to combine correct judgments. Remove the raw
prediction and observation block from each populated intervention.
Keep the opening premise, both conflict labels, final instruction,
options and seed. Reuse identical requests across histories, yielding
138 calls. Score own, correct and reversed labels on the original
layouts. This asks how the model uses supplied summaries when it can
no longer check them against raw evidence. The primary decision stays
fixed.
