# Can Gemma execute the method it learned?

[Protocol](execution_protocol.md) · [Calibration](evidence/execution27/calibration.json) · [Fresh coaching](evidence/execution27/training/result.json) · [Main panel](evidence/execution27/evaluation.json) · [Independent audit](evidence/execution27/audit.json)

**Gemma sometimes translated the coached strategy into an exact
scoring rule.** Three of eight variable layouts produced a formula
correct on every tested contingency table. Four other responses failed
to execute. With all eight included, the coached Python system beat
private practice by 0.73 points. No mode cleared the two-point
coaching criterion.

## Calibration before new coaching

We took the [previous coached method](coaching_report.md) and changed
only the output interface on twelve new menus. Direct enum and free
answers differed once. Accuracy was 68.40% and 69.79% respectively.
After cycling the four tests through different letters, each format
preserved the same underlying choice in just 4/12 cases. Both then
scored 65.63%. Row order and letter assignment changed together.

None of the eight original Python responses for this method passed the
whole-response contract. After seeing that failure, we registered a
[secondary last-line check](execution_protocol.md#calibration-triggered-sensitivity-check)
before the main evaluation. Under this rule seven of eight formulas
were exact. The calibration result is exploratory. We kept the strict
parser and the original prompts for the new run.

## New conversation and held-out decisions

The local Gemma 4 26B model and the active Codex session completed
three new rounds. The exchange used [six actual replies](evidence/execution27/training/coach.jsonl).
Gemma first asked how a positive or negative test changed candidate
probabilities. In the last round it asked about the prevalence of each
target within each group. Its retained rule said to compare presence
with absence in each group and maximize the sum of the larger counts.
The private learner proposed maximizing a difference between rates.

After freezing the rules, we evaluated all four on the same 24 unseen
menus. Initial uses the original rule. Private retains three rounds of
independent practice with correct scores. Reset starts over at round
three with the same final two messages as the live learner. The metric
is mean expected prediction accuracy given a selected test.

| Retained method | Letter enum | Free letter | Counts then letter | Python |
|---|---:|---:|---:|---:|
| Initial | 67.71% | 68.23% | 68.40% | 67.66% |
| Private | 68.06% | 68.23% | 68.06% | 70.55% |
| Coached | 67.88% | 67.88% | 68.40% | 71.27% |
| Reset | 68.58% | 69.10% | 69.27% | 66.95% |
| No supplied method | — | — | — | 67.69% |

Uniform test selection yields 67.66%. The best test on every menu
yields 77.78% because even the best measurement leaves some ambiguity.
Invalid responses receive uniform expected utility on the affected
menu. All 288 direct and table calls produced a valid final letter.
The Python scores include failures and average the eight name layouts.

**Direct choice.** Enum and free prompts were identical in each pair.
Only nine of 96 pairs changed the selected letter. With the coached
method the only changed choice tied the original on accuracy. The
large effect previously seen on supplied sums did not recur here.
These direct modes differ from Python in both computation and the
available representation.

**Count table.** All 96 responses contained four in-range integers and
selected a maximum in their own table. None of the 384 counts equaled
the verified total. In the coached arm ten of 24 tables gave all tests
the same value. The prompt requested correct counts without spelling
out their denominator. Numerical misunderstanding, counting failures
and output conventions remain possible. A table of claimed scores is
not a trace of how they were computed.

## What did the Python condition measure?

Before any menus were shown, Gemma wrote an expression for one test
and one target. Python supplied the counts of target presence and
absence among positives and negatives. A restricted interpreter
evaluated the rule, summed scores over targets and averaged ties.
There was no arbitrary model code execution. Each method used eight
variable name layouts, four cyclic and four reversed. They test
sensitivity to naming and are dependent measurements.

| Method | Executable layouts on all 24 menus | Exact count rules | Last-line accuracy |
|---|---:|---:|---:|
| Initial | 0/8 | 0/8 | 68.87% |
| Private | 8/8 | 0/8 | 70.55% |
| Coached | 4/8 | 3/8 | 71.27% |
| Reset | 7/8 | 0/8 | 66.95% |
| No supplied method | 1/8 | 0/8 | 70.17% |

The first two columns use the primary parser. We checked numerical
equality against the majority hit count on every nonnegative four-cell
table with total eight or twelve, 620 tables per rule. This is a
stronger requirement than ranking the tests correctly. With the
canonical names, Gemma returned `max(a,b)+max(c,d)`. Three layouts
were exact under both parsers. A fourth valid formula mixed up the
groups. Four others tried to apply `sum` to a scalar. The permissive
last-line check also recovered one exact no-method rule. The task
description and supplied counts provide substantial guidance.

The coached system gained 3.39 points against its own direct choice.
Python had precomputed groups and deterministic arithmetic. It also
used different model and tool budgets. This comparison does not
isolate a change in the learner's unaided intelligence.

## Exploratory retry on a further 24 menus

After observing the scalar `sum` errors, we [fixed a follow-up](execution_protocol.md#exploratory-correction-after-the-main-panel)
before generating additional replies. Of 40 formulas across five
conditions, 20 failed an execution check. For each failure, Gemma had
one neutral retry and a separate matched retry with a brief runtime
diagnostic. Neither received any target examples or scores. Executable
formulas stayed fixed. We evaluated the original and revised sets
on the same additional 24 menus. These scores should be compared only
within this table.

| Strategy | Original on new panel | Neutral retry | Diagnostic retry | Exact after diagnostic |
|---|---:|---:|---:|---:|
| Initial | 65.71% | 67.66% | 67.66% | 0/8 |
| Private | 68.98% | 68.98% | 68.98% | 0/8 |
| Coached | 69.39% | 73.06% | 73.06% | 6/8 |
| Reset | 67.49% | 67.49% | 67.55% | 0/8 |
| No supplied method | 66.33% | 68.69% | 68.69% | 1/8 |

Both retries made all eight coached formulas executable. Three more
became exact, yielding six exact layouts. The two remaining formulas
used an incorrect grouping. The coached result rose by 3.68 points,
beating private by 4.09. The coached arm received four extra calls per variant. The private
arm received none because all its formulas ran on the first attempt. No advantage of adding the error message was
visible for the coached method. The [two sets of replies](evidence/execution27/repair.json)
preserve this distinction.

This is a candidate mechanism for another test. A retained strategy can
become useful when translated into an executable rule and given a
second attempt after failure. The retry analysis was added after the
first comparison, uses one trajectory and shares the same task family.
It does not overturn the negative primary decision. A replication should
randomize the availability of revision, give every arm the same number
of calls, include a static explanation and evaluate independently
trained trajectories on a new family.

## Reproduce

The 515 local Gemma calls consist of 76 calibration, 71 training,
328 main evaluation and 40 extra retry requests. All transcripts are
from AI sessions. The run required an active Codex coach for six
training turns. Offline checks need no model server.

```sh
root=evidence/execution27
uv run python execution.py "$root/calibration.jsonl" --replay | diff - "$root/calibration.json"
uv run python execution_audit.py "$root/calibration.json" | diff - "$root/calibration-audit.json"
uv run python execution.py train "$root/training" --stream learn27 --replay | diff - "$root/training/result.json"
uv run python execution.py "$root/evaluation.jsonl" --training "$root/training/result.json" --replay | diff - "$root/evaluation.json"
uv run python execution_audit.py "$root/evaluation.json" | diff - "$root/audit.json"
uv run python repair.py "$root/repair.jsonl" --replay | diff - "$root/repair.json"
```

For a new model draw, use the local [pinned profile](series26_protocol.md)
and fresh paths. Omitting `--replay` makes live requests. Training accepts
the coach's one-line answers via standard input. Evaluation can resume
from a complete-line transcript prefix using `--resume` with a new path.
The calibration, evaluation and correction menu streams are fixed in
code. A future confirmatory experiment needs new streams.

```sh
mkdir -p runs
uv run python execution.py runs/new-calibration.jsonl >runs/new-calibration.json
uv run python execution.py train runs/new-training --stream fresh27 >runs/new-training.json
uv run python execution.py runs/new-evaluation.jsonl --training runs/new-training.json >runs/new-evaluation.json
uv run python execution_audit.py runs/new-evaluation.json
```
