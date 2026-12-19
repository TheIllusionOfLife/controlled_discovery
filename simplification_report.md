# Gemma rarely used a decisive measurement to simplify a rule

Gemma made **no verified changes** to the 16 rule pairs saved in
[study 35](revision_report.md). In a new task where simplification was
correct half the time, it selected a decisive experiment in **70/288**
choices. Even when we supplied that experiment, it wrote the correct
rule for both possible outcomes in only **1/96** histories. Neither
[prespecified criterion](simplification_protocol.md) passed.

## Reopening the previous rules

Give Gemma each saved pair and the six original examples. A fresh
session either reviews the pair or tries to remove as many conditions
as the data allow. A checker preserves the original if a new pair fails
on any example. Empty memories remain empty. We score all 64 decisions.

| Instruction | Consistent proposals / 16 | Accepted changes | Correct / 64 |
|---|---:|---:|---:|
| Review | 16 | 0 | 38 |
| Simplify | 12 | 0 | 38 |

The four other simplification proposals changed a rule and contradicted
the records. We required seven additional correct decisions over both
review and the original 38, with no losses. The earlier 51/64 came from
programmatic search. That family always rewarded the shortest fit.

## When an extra experiment is necessary

For one synthetic procedure, each bit in a rule must match its input
unless marked with a wildcard. In each of 96 histories exactly two
rules fit four examples. One keeps the supplied starting rule. The
other removes one condition. Both worlds have identical initial evidence
and opposite answers on the unseen test. One of three possible new
observations distinguishes them. The other two have identical outcomes
in both worlds. We rotate the choices and reuse each response for all
paths with identical evidence.

For example, the [first history](evidence/simplification36/learn.jsonl#L33-L41)
shows successes on `0000` and `0001` and failures on `0100` and `0010`.
Both `000*` and `*00*` fit. Observing `1001` would distinguish them.
Gemma skipped it in all three menu orders. When given its outcome anyway,
Gemma wrote `00*1` after both success and failure. That excludes the
observed success `0000`. In the [second history](evidence/simplification36/learn.jsonl#L42-L50)
Gemma correctly kept `000*` on failure of `0101` and switched to `0*0*`
on success. This was the only history with correct responses on both sides.

### Choosing the experiment

| Display position | Chosen / 288 | Decisive when chosen |
|---|---:|---:|
| First | 213 | 62 |
| Second | 22 | 2 |
| Third | 53 | 6 |

Each position contained the decisive option 96 times. All choices
parsed. The same input was chosen across all three orders in 14/96
histories. Selection found the decisive input 24.31% of the time,
below the 33.33% uniform reference. The position preference alone
cannot explain the entire gap because always picking first gives 33.33%.

### Writing the rule

The primary outcome is exact recovery over the full 16-input truth
table. The unseen input column checks a single prediction. A rule can
get it right while contradicting the training data. No checker edits
the proposals in this task.

| Evidence | Exact rule | Narrow world | Broad world | Fits observed data | Unseen input |
|---|---:|---:|---:|---:|---:|
| Review only | 35.94% | 69/96 | 0/96 | 138/192 | 50.00% |
| Simplify only | 26.04% | 47/96 | 3/96 | 100/192 | 41.15% |
| Gemma selects one probe | 27.26% | 155/288 | 2/288 | 283/576 | 50.17% |
| Uniform probe | 25.87% | 145/288 | 4/288 | 252/576 | 50.35% |
| Always decisive | 23.96% | 43/96 | 3/96 | 46/192 | 55.21% |

With model selection, 157/576 rules were correct, a gain of 1.39 points
over uniform and 1.22 over simplification alone. We required ten points
over each, 75% overall and 65% in each world. Simultaneous recovery in
both worlds occurred once in 288 presentations for model selection and
once in 288 for uniform choice. Neither unassisted condition can
distinguish the worlds.

A symbolic updater that keeps any consistent rule gets half the worlds
right when no distinction is possible and both when it is. It would
score 62.15% on Gemma's choices, 66.67% on uniform choices and 100%
with the decisive probe. Thus the choices leave useful information
unused. A decisive observation makes a consistent answer unique, but
Gemma recovered the broader rule only 3/96 times even then. This
task combines reading the bits, following the simplification instruction
and writing a pattern. A follow-up could supply the two consistent
rules explicitly and test selection and updating separately.

## Run record and sensitivity

The [frozen runner and protocol](https://github.com/TheIllusionOfLife/open_world_discovery/commit/55dff3495c419c81000bf1024ff28fb69aa2326c)
preceded inference. The [896 recorded calls](evidence/simplification36/learn.jsonl)
used the pinned local Gemma 4 26B and Ollama profile. Usage was 122,788
input and 5,920 output tokens. The largest combined count was 252 in a
2,048-token window. The [archive](evidence/simplification36/learn.json)
was saved before [transfer](evidence/simplification36/transfer.json).

The primary analysis treats all 29 responses at the token cap as
invalid, including 17 unaided simplifications and 12 observation
responses. All 29 contained complete JSON rules. A post hoc
[replay](evidence/simplification36/audit.json) accepting those rules
raised exact recovery to 34.90% for unaided simplification, 28.99% for
model selection, 27.95% for uniform selection and 26.04% for the
decisive probe. Both-world recovery with decisive evidence remained
1/96. No new responses were generated.

The blocks reuse starting patterns and the scores reuse responses
across worlds and rotations. Counts are descriptive. The synthetic task
supplies a narrow starting rule, a grammar and noiseless outcomes.
It cannot establish how the model would search in an open-ended domain.

## Reproduction

Replay the saved responses and check the archive, scores, truth
tables and cap sensitivity offline.

```sh
set -eo pipefail
root=evidence/simplification36
uv run python simplification.py learn "$root" --replay | diff - "$root/learn.json"
uv run python simplification.py transfer "$root" | diff - "$root/transfer.json"
uv run python simplification_audit.py "$root" | diff - "$root/audit.json"
```

For a fresh run, use the pinned local profile on port 18473. After
interruption, use a new directory and add `--resume path/to/partial.jsonl`
to the learning command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python simplification.py learn "$root" > "$root/learn.json"
uv run python simplification.py transfer "$root" > "$root/transfer.json"
uv run python simplification_audit.py "$root" > "$root/audit.json"
```
