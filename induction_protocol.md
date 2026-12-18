# Can an outcome history teach the conditions for using a procedure?

Freeze before inference. In [study 33](conditions_report.md), a program
knew the compatibility rules. Here two opaque procedures change between
histories. Gemma writes a reusable note after six practice cases. A fresh
session receives only the note and a previously unseen configuration.
The model decides whether to use 甲, 乙 or neither.

## Hidden procedures and feedback

Use the previous binary metric, prediction target and pair population.
All eight settings are possible. The evaluator implements four procedures.
One predicts both minerals using the archived bcda formula. One uses
the study 29 pair counter. Two use the study 32 restricted scores for
one mineral and for pairs containing mineral one in both strata. Each
procedure picks its own highest-scoring instrument.

Pick one prediction procedure and one pair procedure and assign them
to 甲 and 乙 in both orders, giving eight environments. The learner is
never told this family, the formulas, the label assignment, or which
conditions matter. Practice rows show the metric, target, population
and success or failure for each action. We provide the fields and
examples. The learner need not discover a representation or run probes.

For each setting take one practice and one test table from the previous
generator. Pin the first 16 indices in the stream induce34-0, induce34-1
and so on for layout bcda having at least two positive strata for mineral
one and four distinct unique optima. Assign the first eight in binary
order to practice and the last eight to transfer. A success means the
chosen instrument independently maximizes the requested objective.
Both procedures can fail. In that case the correct action is self.
The conflict requirement makes these labels unambiguous and artificial.
The mean best-minus-uniform instrument gap is 5.19 points across the
eight test tables. Correct tool use alone cannot close the entire gap
because the correct action is self in half the decisions.

## Paired training

Use four folds. Hold out one target and population combination under
both metrics. Train on all six other triples in a seeded order shared
across environments and arms. Neither held-out triple appears in its own
practice history. Other folds reuse examples in separate contexts.

* True outcomes provide the actual results of the two procedures.
* Hidden outcomes replace each success or failure with unknown.
* Shuffled outcomes permute whole result pairs within fold. Preserve
  label counts. Use a fixed derangement shared across all environments
  in the fold, rejecting any that would generate a true history for
  another assignment. This contrast includes inconsistency of feedback.

Give each a single greedy note-writing call at a common seed per fold.
Keep the first 140 characters of stripped output even on truncation.
Retain empty notes. Persist all notes with a checksum before starting
transfer in a separate process. The hidden prompts are identical within
fold and share one response. Total training calls are 32 true, 32 shuffled
and four hidden. No selection, edits or retries.

## Transfer

Use a new prose description, reversing the presentation of population
and target. Only a one-line request and definitions accompany the note.
The chooser never sees the table, tool outputs, test results or other
arms. The application never parses the note as a rule. Give two more
controls the full six true records or a correct hand-written rule in
the same prompt slot. These differ in length and information content.

Rotate all three action lines, holding the enum order and seed fixed
across rotations, arms and environments within a test setting. Share the
hidden decision across environments at identical input. Each setting
also has one direct instrument choice with the table but no advice.
Self or an invalid answer uses the shared direct choice. Invalid choices
receive no classification credit. An invalid direct letter gives the
uniform expectation. Record all 800 transfer calls, including 24 shared
hidden decisions and eight direct choices.

Compare also with a symbolic learner given the three binary fields and
the same true practice outcomes. For each procedure enumerate conjunctions
of field assignments in increasing length, requiring an exact match to all
six labels. A unique shortest rule exists in each history. Apply the
unique matching rule or decline. This check solved all 64 decisions
before inference. It supplies the representation and search language.
Always declining scores 50% on these balanced environments.

Use the pinned local Gemma 4 26B and Ollama runtime, 2,048 context
tokens, greedy decoding and independent calls. Notes get 160 output
tokens, choices 12 with a constrained vocabulary. Audit input length.
Resume only after infrastructure interruption, with checked completed
requests and fresh output paths.

## Decision

The primary endpoint is correct action, averaging rotations within
each of 64 paired environment-setting cases and weighting cases equally.
Require a gain of at least ten percentage points over both hidden and
shuffled, and a strictly positive gain in at least six of eight
environments against each. Separately report whether true notes beat
always declining, raw examples and the supplied rule. Report action
accuracy by label and environment, correct decisions on both sides
when procedure identities swap, order sensitivity, truncation and
instrument utility by objective. The direct instrument can outperform a
wrong tool or lose to it. Classification and utility are separate.

The eight environments exhaust one finite family. Folds, environments,
reused calls and answer rotations are dependent. These thresholds are
descriptive. Success cannot establish open-ended discovery, weight
updates, or durable learning outside the external note.
