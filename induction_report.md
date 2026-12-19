# Outcome notes tied shuffled feedback on unseen combinations

[Protocol](induction_protocol.md) · [Training calls](evidence/induction34/learn.jsonl) · [Frozen notes](evidence/induction34/learn.json) · [Transfer calls](evidence/induction34/transfer.jsonl) · [Decisions](evidence/induction34/transfer.json) · [Audit](evidence/induction34/audit.json)

**Gemma chose correctly in 75/192 presentations with true outcomes and
75/192 with shuffled outcomes.** The primary criterion failed. True
notes beat reading the six original records by 15.625 percentage points
but fell 8.85 points below notes written without outcomes. Even always
declining would have scored 50%.

## The test

In [study 33](conditions_report.md) a program supplied the rule that
connected extracted fields to actions. Here we hid the purposes of two
procedures, 甲 and 乙. One predicts mineral states and one distinguishes
pairs of strata. Each can operate on a broad or restricted objective.
Both the scope and which label denotes which procedure vary across
eight environments.

For each environment, Gemma saw six practice settings and wrote one
note per training condition. A new context received a note and a
reworded request. It had to choose 甲, 乙 or 自力 (use its own instrument
choice) on two settings absent from that history. Four folds cover all
eight settings. The raw-record and supplied-rule controls instead saw
the six examples or a correct description. No procedure definitions or
automatic matching logic were supplied to the note reader.

## Correct decisions

| Material available at transfer | Overall | When 甲 required | When 乙 required | When neither applies |
|---|---:|---:|---:|---:|
| Note from true outcomes | 39.06% | 25.00% | 50.00% | 40.63% |
| Note from shuffled outcomes | 39.06% | 37.50% | 18.75% | 50.00% |
| Note without outcomes | 47.92% | 8.33% | 0% | 91.67% |
| Six true records | 23.44% | 2.08% | 58.33% | 16.67% |
| Supplied correct rule | 69.27% | 100% | 95.83% | 40.63% |
| Always decline | 50% | 0% | 0% | 100% |
| Shortest exact conjunctions | 100% | 100% | 100% | 100% |

The first five rows average three display orders within each of 64
environment–setting combinations. Each procedure applies in 16 cases
and neither applies in 32. The last row is a deterministic comparison.
Given the same six outcomes and three binary fields, a small program
found the shortest set of conditions exactly describing each procedure's
practice successes. The unique shortest rules solved all 64 held-out
cases. The programmer supplied the field representation and rule language.
This shows that the records contained enough information under that bias.

| True notes versus | Difference in points | Environments won / tied / lost |
|---|---:|---:|
| No outcomes | −8.85 | 1 / 1 / 6 |
| Shuffled outcomes | 0.00 | 3 / 1 / 4 |
| Raw records | +15.63 | 7 / 1 / 0 |
| Supplied rule | −30.21 | 0 / 0 / 8 |

Advancement required at least ten points and six wins against **each**
of the first two controls. In the hidden condition the model chose
self in 176/192 logical presentations, which helps on this class mix.
Short notes and raw examples also differ in length, format and the
additional writing call. Their difference cannot establish a benefit
from accurate feedback.

## Did the decision follow the procedure?

Swap the assignments of 甲 and 乙 while keeping the request, display
order and procedures fixed. In 16 pairs the required label changes.
In another 16 pairs the learner should decline both times. There are
three presentations per pair.

| Material | Changed when required | Both labels correct | Declined correctly on both sides | Stable across display orders |
|---|---:|---:|---:|---:|
| True notes | 33/48 | 3/48 | 9/48 | 43/64 |
| Shuffled notes | 29/48 | 4/48 | 14/48 | 40/64 |
| Hidden notes | 0/48 | 0/48 | 44/48 | 48/64 |
| Raw records | 20/48 | 1/48 | 2/48 | 41/64 |
| Supplied rule | 48/48 | 46/48 | 9/48 | 55/64 |

True notes often changed the action under a swap. Only three comparisons
got both labels right. Supplied rules led to 46 correct switches but
still produced many false invocations. These counts suggest two useful
diagnostics for the next study, checking whether a proposed rule fits
the practice records and whether the reader declines outside its scope.

One example illustrates the distinction. In fold 0, environment 0,
甲 predicted both minerals. It succeeded in practice when the unrelated
pair population was restricted. The [note under 0/true/0](evidence/induction34/learn.json)
recommended declining for prediction with all strata. The held-out
request changed only the pair population, and the reader declined on
all three presentations despite 甲 still being correct. This example
was selected after scoring and cannot determine the cause of all errors.

## Expected performance of the instrument chosen

| Condition | Both minerals | All pairs | One mineral | Restricted pairs | Mean |
|---|---:|---:|---:|---:|---:|
| Direct | 67.11% | 77.78% | 65.79% | 80.00% | 72.67% |
| True notes | 68.04% | 76.99% | 69.74% | 79.06% | 73.46% |
| Shuffled notes | 68.26% | 77.23% | 68.31% | 74.77% | 72.14% |
| Hidden notes | 67.11% | 77.78% | 65.79% | 78.61% | 72.32% |
| Raw records | 68.53% | 76.46% | 70.29% | 78.31% | 73.40% |
| Supplied rule | 69.79% | 77.83% | 73.57% | 79.86% | 75.26% |
| Correct routing | 69.74% | 77.92% | 71.05% | 80.69% | 74.85% |

True notes gained 0.79 points over direct, 1.31 over shuffled and 0.06
over raw records. A correct rejection preserves the direct answer.
An incorrect invocation can still beat that answer, explaining why
the supplied rule's mean can exceed correct routing. Only eight test
tables and eight direct choices underlie these repeated outcomes.

## Limits and run record

This measures transfer through external text between fresh sessions of
one fixed local model. The design supplies success labels for both tools,
structured practice inputs and a constrained choice. It cannot isolate
faulty induction from losses in writing or interpreting notes. The
environments, folds and orders reuse data and are dependent.

The [frozen runner](https://github.com/TheIllusionOfLife/open_world_discovery/commit/22cd7dc)
preceded inference. Training produced 32 true, 32 shuffled and four
shared hidden notes. None were empty or reached the token cap. The
140-character limit clipped four shuffled notes only. Transfer used
800 calls, including eight direct choices and 24 hidden decisions reused
across assignments. All choices were valid. Training used 20,400 input
and 5,981 output tokens. Transfer used 210,982 and 3,537 respectively.
The longest inputs were 305 and 348 tokens in a 2,048-token window.

The shared local server disconnected after 210 completed transfer
responses. The run continued on a dedicated loopback server with the
same pinned model digest and runtime. The 210 recorded requests were
verified and their transcript prefix matched byte for byte. No completed
answer was replaced. No timing comparison is made.

## Reproduce

Offline reconstruction checks every prompt, response path, memory
checksum and score. The audit recomputes instrument outcomes and swaps.

```sh
set -eo pipefail
root=evidence/induction34
uv run python induction.py learn "$root" --replay | diff - "$root/learn.json"
uv run python induction.py transfer "$root" --replay | diff - "$root/transfer.json"
uv run python induction_audit.py "$root" | diff - "$root/audit.json"
```

For fresh inference with the pinned local profile on port 18473, start
in a new directory. To resume after a transport interruption use a new
directory and supply `--resume path/to/partial.jsonl` for the interrupted
phase. Retain the original learn.json when resuming transfer.

```sh
root=$(mktemp -d)
uv run python induction.py learn "$root" > "$root/learn.json"
uv run python induction.py transfer "$root" > "$root/transfer.json"
uv run python induction_audit.py "$root" > "$root/audit.json"
```
