# Where does a two-observation update fail?

[Study 43](binary_update_report.md) found two correct reversals in 64
paired layouts when the model had to answer both positive and negative
questions correctly. Separate the comparison of one observation with
one prediction from the operation that combines two judgments. Freeze
the runner and criteria before inference.

## Inputs and interventions

Use the same two vocabularies, noiseless predictions and 80 histories.
For every item ask whether the prediction matches and, separately,
whether it conflicts. Rotate the mapping of yes/no to A/B and the order
of the two lines independently. Decode a yes on match or a no on
conflict as compatible. Use the same layout and question polarity
within each replay path.

* Single compares just one predicted word with one observed word. No
  hypothesis name, rival prediction or other observation is shown.
  Two vocabularies × four word pairs × eight prompts give 64 calls.
  Code retains a hypothesis exactly when both comparisons accept it.
  This is the primary condition.
* Table keeps the two hypotheses and their printed order, but shows
  one observation per call. Ask about one hypothesis at a time and
  apply the same rule in code. This adds 24 displays × two hypotheses
  × eight prompts, or 384 calls.
* Model receives exactly the two compatibility judgments used by
  Single, including errors, in observation order. Ask whether both
  match or at least one conflicts. Collect all four possible judgment
  pairs × eight prompts, or 32 calls, including unused branches.
  No raw observations appear in these requests.
* Direct uses the [archived study 43 responses](evidence/binary43/learn.json)
  where Gemma evaluated both observations and both predictions in
  one prompt per hypothesis and wording.

Collect 480 independent local calls in a seeded shuffle with the
pinned Gemma 4 26B profile, greedy decoding, 2,048 context and 12
output tokens. Seeds are fixed per vocabulary for Single, per display
for Table as in study 43 and shared across the four combination inputs.
Reuse identical inputs across histories. Preserve all responses,
resume into a new directory from a verified prefix and seal answers
before scoring. Invalid and capped answers invalidate the path even
if the other answer could determine the result.

## Decision

For each of 16 informative pairs, flip the distinguishing observation.
Require X alone on X's result and Y alone on Y's, under both wordings.
With four layouts this gives 64 pairs. For redundant second observations
require the correct singleton after decisive evidence (128 decisions)
or both candidates when still ambiguous (64). Rejecting both fails.

Require Single to reach 80% on each of the three strict outcomes and
improve on Direct by at least ten percentage points on pairs. Report
paired gains and losses against each comparison, results by wording,
vocabulary and input type, and the proportion of correct component
judgments before reuse. Distinguish missed comparisons from failures
to combine correct inputs. These are dependent replays of a small
finite grid. Code supplies the rule in Single and Table. Call counts,
visible evidence, seeds and wording differ across conditions.

## Exploratory test after primary scoring

Five of six isolated errors involved a predicted failure and an
observed failure. Repeat the 64 original calls and replace just the
question in a matched 64 calls. Ask if the words in the prediction
and observation fields are the same or different. Also replace
failure/success with 甲/乙 in both wordings while keeping seeds
and layouts. These 64 additional calls use only the failure/success
half of the history grid. Shuffle the 192 requests together. Replay
the program and the archived model combination on the new answers.
No changes to the primary decision.
