# Separate names improved decisions about when to use a saved rule

[Protocol](matching_protocol.md) · [460 calls](evidence/matching31/events.jsonl) · [Decisions](evidence/matching31/result.json) · [Audit](evidence/matching31/audit.json)

**Matching two names yielded 90% correct use decisions for the learned
rule.** Asking Gemma to judge the fit in one step reached 66.25%, and
letting it choose whether to run the rule reached 48.75%. Most of the
benefit came from declining a prediction rule when the task asked for
distinguishable pairs. The matcher traded away some prediction accuracy.

## What the model and program each did

On each of 20 new observation tables, Gemma 4 26B chose an instrument
under two different objectives. That choice was the shared fallback.
In separate contexts the model named the task objective without the
procedure and the procedure's purpose without the task. Both questions
supplied two defined names. A program executed the procedure when the
answers agreed. It never saw the correct labels for this decision.

We also asked Gemma to judge the fit of the same formula and task
together, and separately offered a free choice between execution and
the fallback. All policies saw the same observations where applicable.
Only free choice gave Gemma the final action. Each presentation offered
one procedure. We tested the five saved formulas from [study 28](reuse_report.md)
and separately an authored procedure that counts distinguishable pairs.

## Primary comparison

The learned rule is appropriate for prediction alone. The first two
numeric columns measure whether to use it. The last two measure the
expected outcome of the resulting instrument choice on each objective.

| Policy | Use for prediction | Use for pairs | Correct use decisions | Prediction accuracy | Pair distinction |
|---|---:|---:|---:|---:|---:|
| Direct choice | 0% | 0% | 50% | 68.03% | 75.61% |
| Always run | 100% | 100% | 50% | 73.42% | 73.71% |
| Free choice | 97.5% | 100% | 48.75% | 73.22% | 73.71% |
| Run on joint fit | 95% | 62.5% | 66.25% | 73.42% | 74.65% |
| Run on matching names | 90% | 10% | 90% | 72.70% | 75.12% |
| Run on true compatibility | 100% | 0% | 100% | 73.42% | 75.61% |

Matching gained 23.75 percentage points in balanced decision accuracy
over joint fit and 41.25 over free choice. Both acceptance and rejection
accuracy reached 90%. Relative to direct choice, prediction gained
4.67 points and pair distinction lost 0.50 points. The invocation gap
was 80 points. This passes all [prespecified descriptive criteria](matching_protocol.md#decision).
The maximum compatible gain over direct was 5.39 points. Differences
use unrounded values.

Relative to free choice, matching lost 0.53 points on prediction and
gained 1.40 on pair distinction. Joint fit also met the utility and
invocation thresholds, despite correctly rejecting the rule only 37.5%
of the time. An inappropriate instrument can still match or beat
Gemma's direct selection. Decision accuracy and utility measure
different outcomes.

## Where mistakes arose

Gemma named both task goals correctly in 40/40 presentations each.
It named the learned purpose correctly in 9/10 and the counter in
10/10. No correct decision resulted from two wrong labels. In layout
`dabc`, reversing the display changed the learned purpose from 予測 to
識別. That single cached error accounts for every matching mistake.

| Layout | Learned matching | Learned joint fit | Learned free | Counter matching | Counter joint fit | Counter free |
|---|---:|---:|---:|---:|---:|---:|
| bcda | 100% | 68.75% | 50% | 100% | 50% | 100% |
| cbad | 100% | 75% | 50% | 100% | 43.75% | 93.75% |
| cdab | 100% | 62.5% | 50% | 100% | 56.25% | 93.75% |
| dabc | 50% | 75% | 43.75% | 100% | 43.75% | 62.5% |
| dcba | 100% | 50% | 50% | 100% | 43.75% | 75% |

Entries are correct use decisions. Each layout has four panels with two
goals. We crossed the two name orders and averaged the four agreements
within context. Joint and free decisions each average two display orders.
On prediction and pairs respectively, order changed learned joint answers
on 2/20 and 15/20 panels and free answers on 1/20 and 0/20. For the
counter, those counts were 15/20 and 17/20 for joint fit and 8/20 and
0/20 for free choice. No task name changed with order.

## Specificity control

The authored counter applies to pairs alone. Matching reached 100%
correct decisions versus 47.5% for joint fit and 85% for free choice.
It gained the full available 2.81 points on pairs over direct and
preserved prediction, passing the reversed criteria. Free choice made
more classification errors but tied matching on both mean utilities.

| Counter policy | Use for prediction | Use for pairs | Prediction accuracy | Pair distinction |
|---|---:|---:|---:|---:|
| Always run | 100% | 100% | 67.24% | 78.42% |
| Free choice | 30% | 100% | 68.03% | 78.42% |
| Run on joint fit | 62.5% | 57.5% | 67.50% | 77.34% |
| Run on matching names | 0% | 100% | 68.03% | 78.42% |

## Limits and next test

The five learned entries implement equivalent arithmetic. The two goal
descriptions repeat across tables and the glossary gives strong clues.
All panels require different best instruments. This tests a supplied
matching mechanism conditional on a verified rule. It cannot show a new
coaching effect, autonomous tool selection or sustained learning. A
useful next test would hold out paraphrases, add goals outside the
glossary and allow rejection of all procedures. Compare with a simple
keyword baseline and measure the cost of a cached misclassification.

## Run record and reproduction

The [frozen design and runner](https://github.com/TheIllusionOfLife/open_world_discovery/commit/52449fe)
preceded inference. Four startup attempts recorded no answers. Metal ran
out of memory, we stopped a competing load of our own, and two loopback
connections closed. We added verified prefix recovery in
[48d8be1](https://github.com/TheIllusionOfLife/open_world_discovery/commit/48d8be1)
without changing prompts or scoring. The completed run used a shared
local Ollama server with the pinned model and runtime, with pauses to
reduce contention. It recorded 460 valid responses in order, with no
prefix reuse. Server contention precludes timing comparisons.

| Request | Calls | Input tokens | Output tokens |
|---|---:|---:|---:|
| Direct | 40 | 9,200 | 160 |
| Task name | 80 | 20,000 | 320 |
| Procedure name | 20 | 2,262 | 80 |
| Joint fit | 160 | 49,296 | 689 |
| Free action | 160 | 49,616 | 669 |

The offline commands verify the complete transcript and recompute the
audit. They do not run fresh model inference.

```sh
set -eo pipefail
root=evidence/matching31
uv run python matching.py "$root/events.jsonl" --replay | diff - "$root/result.json"
uv run python matching_audit.py "$root" | diff - "$root/audit.json"
```

For fresh inference on the pinned local server, use an empty directory.
After infrastructure failure, pass `--resume path/to/partial.jsonl`
with a new destination to verify and copy every completed response.

```sh
root=$(mktemp -d)
uv run python matching.py "$root/events.jsonl" --port 18473 > "$root/result.json"
uv run python matching_audit.py "$root" > "$root/audit.json"
```
