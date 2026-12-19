# Separate questions rarely tracked a reversal of the evidence

Gemma 4 26B identified the right hypothesis under both possible results
and both question wordings in **2/64 pairs (3.13%)**. Those two
successes were different answer layouts of the same red/blue problem.
When neither hypothesis could be eliminated, the model correctly kept
both under both wordings in **52/64 decisions (81.25%)**. Only this
last outcome met the [prespecified](binary_update_protocol.md) 80% bar.

## What changed

[Study 42](update_format_report.md) found that asking for surviving
hypotheses by name rarely produced a joint answer. We kept the same
80 histories with both hypotheses' predictions and two observations.
This time the model only had to answer yes or no about one hypothesis
at a time. Each call was independent.

* Match asks whether the hypothesis agrees with both observations.
  A yes retains it.
* Conflict asks whether it contradicts at least one observation.
  A no retains it.

Code combines the two judgments into a surviving set. The strict
score requires both wordings to give the correct set. It uses four
calls per observation history and layout. Rejecting both hypotheses
fails because one is guaranteed to be true.

## Three tests of an update

When the first observation leaves both hypotheses possible and the
second can distinguish them, change only the second result. The model
must keep X alone for X's result and Y alone for Y's result. The
other two tests use a redundant second measurement. It should preserve
a decisive first observation or keep both candidates if neither
observation distinguishes them.

| Method | Correct under both results | Preserve a decisive first result | Keep both when ambiguous |
|---|---:|---:|---:|
| Archived letter menu | 9/48 (18.75%) | 43/96 (44.79%) | 38/48 (79.17%) |
| Archived name answer | 3/48 (6.25%) | 60/96 (62.50%) | 0/48 |
| Separate match questions | 7/64 (10.94%) | 62/128 (48.44%) | 55/64 (85.94%) |
| Separate conflict questions | 4/64 (6.25%) | 30/128 (23.44%) | 60/64 (93.75%) |
| Correct with both wordings | 2/64 (3.13%) | 20/128 (15.63%) | 52/64 (81.25%) |

The [letter](evidence/contradiction41/learn.jsonl) and
[name](evidence/format42/learn.jsonl) baselines have three layouts.
The new test crosses both assignments of yes/no to A and B with
both printed line orders. The same four layouts apply to each of
16 informative pairs, 32 decisive controls and 16 ambiguous controls.
The strict score asks more of the model than either baseline.

## Agreement can coexist with a wrong conclusion

Both hypotheses predicted success on the first experiment, which
succeeded. X then predicted failure and Y predicted success. With
[failure observed](evidence/binary43/learn.jsonl#L561-L576), Gemma
said X did not match both results and did contradict at least one.
It kept Y alone. With [success observed](evidence/binary43/learn.jsonl#L577-L592)
it gave the same four judgments in the same layout. The answers were
internally consistent, but the first outcome required keeping X.

In a successful case, both hypotheses predicted red and red was
observed. X then predicted red and Y predicted blue. Gemma kept Y
[when blue appeared](evidence/binary43/learn.jsonl#L913-L928) and X
[when red appeared](evidence/binary43/learn.jsonl#L929-L944) under
both wordings with A meaning yes and printed first.

Of 32 pairs per vocabulary, match passed seven color pairs and zero
success/failure pairs. Conflict passed three color pairs and one
success/failure pair. Neither wording alone exceeded the earlier
letter score across the full grid.

## Which changes affected the answers?

The two logically opposite questions elicited opposite answers on
485/640 matched comparisons (75.78%). This measures consistency across
wordings. A model can invert a wrong answer correctly.

| Per-hypothesis comparison | Match | Conflict |
|---|---:|---:|
| Correct individual yes/no answer | 430/640 | 397/640 |
| Answered yes | 314/640 | 207/640 |
| Answer changed when the informative result reversed | 34/128 | 31/128 |
| Answer changed in the correct direction | 34/128 | 23/128 |
| Answer changed when moving the two lines only | 18/320 | 57/320 |
| Answer changed when swapping the letters only | 16/320 | 53/320 |
| Same surviving set across four layouts | 64/80 | 37/80 |
| Both hypotheses rejected | 62/320 | 29/320 |

Each informative pair tests two individual hypotheses. Both answers
must change in the correct direction for the pair to pass. Even for
match, where every change was in the right direction, 94/128 answers
did not change. The layout comparisons include all histories, so their
denominators and evidence mix differ from the reversal comparisons.

## Exploratory comparison reversing the order of observations

The main transcript already includes the same histories in reverse
order, but with different generation seeds. After primary scoring
we [fixed a follow-up](https://github.com/TheIllusionOfLife/open_world_discovery/commit/7bb42041e54b49ea42d774fe548f65231942c4ef)
that exchanges the two observation blocks while preserving the seed,
wording and layout. For each pair the distinguishing experiment now
comes first. The correct answer is unchanged.

| Required answers | Informative last | Informative first | Gained / lost | Correct in both orders |
|---|---:|---:|---:|---:|
| Match | 7/64 | 4/64 | 4 / 7 | 0/64 |
| Conflict | 4/64 | 2/64 | 1 / 3 | 1/64 |
| Both wordings | 2/64 | 1/64 | 1 / 2 | 0/64 |

The [surviving set changed](evidence/binary43/order.json) on 56/128
individual histories and layouts for match and 70/128 for conflict.
The one success under both wordings after reversal came from a
different pair. No pair passed across both wordings and both orders.

All [512 new calls](evidence/binary43/order.jsonl) finished normally,
using 49,408 input and 2,048 output tokens. Their answers matched
508/512 earlier calls with identical text and different seeds.
The four differences limit claims about exact repeatability. The
comparison in the table uses the new seed-matched calls.

A next test could ask whether one prediction agrees with one observation,
then intersect the two sets of compatible hypotheses in code. Compare
with the same model seeing both observations at once. That would help
separate errors in a single comparison from errors combining evidence.
The program would supply the combination rule.

## Evidence and limits

We [fixed the primary protocol and code](https://github.com/TheIllusionOfLife/open_world_discovery/commit/f51a42e2fdb8d3f51c1b63cf9615f121a01176ca)
before inference. The [1,280 calls](evidence/binary43/learn.jsonl)
all parsed and stopped normally. They used 123,520 input and 5,120
output tokens with at most 104 combined in a 2,048-token window.
Connections closed after 68 and 137 calls. A local server with the
same pinned model and runtime completed the run. Both saved prefixes
matched the final transcript byte for byte.

The [sealed responses](evidence/binary43/learn.json) precede separate
[scoring](evidence/binary43/transfer.json). An [independent audit](evidence/binary43/audit.json)
reads the printed predictions, observations and answer meanings to
reconstruct the survivor sets and both earlier baselines.

The histories reuse six initial logical cases under two vocabularies
and two orders of X and Y. These are dependent comparisons. The
procedure changes wording, answer space and number of calls together.
The model receives noiseless predictions and a fixed experiment.
This tests one update and leaves autonomous investigation untested.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/binary43
uv run python binary_update.py learn "$root" --replay | diff - "$root/learn.json"
uv run python binary_update.py transfer "$root" | diff - "$root/transfer.json"
uv run python binary_update_audit.py "$root" | diff - "$root/audit.json"
uv run python binary_order.py "$root" --replay | diff - "$root/order.json"
```

For fresh inference, run the pinned Gemma 4 26B profile on port 18473
or supply `--port` to the inference commands. The order comparison uses
the checked-in primary transcript. To resume either inference, use a
new directory and add `--resume path/to/partial.jsonl` to that command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python binary_update.py learn "$root" > "$root/learn.json"
uv run python binary_update.py transfer "$root" > "$root/transfer.json"
uv run python binary_update_audit.py "$root" > "$root/audit.json"
uv run python binary_order.py "$root" > "$root/order.json"
```
