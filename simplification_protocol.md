# When should a learner drop a condition?

Freeze before inference. In [study 35](revision_report.md), an external
search removed redundant conditions after observing the failures. Here
Gemma edits those same rules. A separate paired task tests whether the
learner can choose one experiment to tell when simplification is wrong.

## Revisit the saved pairs

Use all 16 verified pairs from the contradictions arm of study 35.
Give separate sessions the same previous pair and six outcomes. Ask for
a review or explicitly request as many condition removals as the evidence
allows. Use the same seed and grammar. Keep any proposed pair reproducing
all six outcomes. Otherwise preserve the previous pair. Leave the 16
absent memories empty. Score the same 64 decisions, including self
fallback. Report accepted and changed pairs, gains and losses from 38/64.
Count simplification as useful here if it adds at least seven decisions
over both the original and review, with no losses from the original.
The program's post hoc result of 51/64 is a reference. These cases were
used to design the study and favor broad rules.

## Identical evidence, opposite answers

Use one synthetic procedure. A pattern specifies required bits and
wildcards. Enumerate all 32 four-character strings with one wildcard.
For each starting string hide one of the three fixed positions in turn.
This makes 96 blocks. The narrow world uses the supplied starting rule.
The broad world replaces the hidden position with a wildcard.

Each history shows the two inputs satisfying the starting rule. In one
seeded setting of the wildcard also show failures obtained by flipping
each of the two fixed positions shared by both rules, one at a time.
Shuffle the four rows. Exactly two of all 81 patterns fit. Neither the
number of fits nor the alternate rule is supplied. Hold out the input
that flips the remaining fixed bit in this same setting.

Offer all three single flips in the opposite setting of the wildcard.
Exactly one would distinguish the worlds. The other two are new inputs
where both rules predict failure. The decisive probe differs from the
held-out input. Never display the held-out input in its own block.

## Calls and scoring

Ask Gemma to pick one probe under each of three cyclic menu orders with
fixed A/B/C decoding order. Use the first displayed probe on invalid
selection. Also request a private review and a simplification without a
probe. For each distinct possible probe and outcome, request simplification
with that one additional row. Reuse the response for identical evidence
across choices and worlds. Each rule writer sees only the starting rule,
history and any added row. Use the same seed and 81-way grammar for
all six writers in a block. Score raw proposals. Invalid rules get zero.
No verifier repairs or rejects a well-formed rule in this task.

The 32 earlier calls plus nine per block (three choices, two unassisted
proposals and four potential observation responses) give 896 calls.
Use study 35's local Gemma 4 26B and Ollama profile, greedy independent
requests, 2,048 context tokens, 64 output tokens for pairs and 12 for
each choice or single rule. Retain every response. Resume interrupted
runs only with a checked transcript prefix. Freeze responses with a
checksum before scoring in another process.

Compare the model's choice with uniform choice averaged over all three
probes and always giving the distinguishing probe. All three policies
get one observation and the same downstream responses for that input.
The latter two use no model call for selection. Also compare with the
two no-observation conditions. Report probe selection by position, rule
consistency, exact recovery per world, simultaneous recovery in both
worlds and accuracy on the unseen distinguishing input.

The primary endpoint is exact rule recovery averaged equally over worlds,
rotations and blocks. Require at least 75% with model selection, at least
65% in each world and at least ten percentage points above both uniform
choice and unaided simplification. Without an observation the ceiling
is 50%. A perfect updater with random selection averages 2/3. A symbolic
learner enumerating fitting patterns and selecting their disagreement
can recover every rule. Report these as design checks. The gates are
descriptive, with shared data, repeated patterns and dependent rotations.
This tests one supplied grammar and a finite family with noiseless labels.
