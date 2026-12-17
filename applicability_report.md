# Gemma can name a procedure's purpose and still choose it for the wrong task

[Protocol](applicability_protocol.md) · [Primary requests](evidence/scope29/events.jsonl) · [Decisions](evidence/scope29/result.json) · [Paired audit](evidence/scope29/audit.json)

**Gemma recognized the purpose in 19/20 probes. When given the learned
procedure's description, it correctly rejected it on only 4/20
incompatible tasks.** Changing the command vocabulary improved prediction
but led to delegation on every incompatible word-command trial. None of
the four tested policies met all three selectivity criteria.

## What was held fixed

We reloaded the five verified coached entries from [study 28](reuse_report.md).
Each expresses the same arithmetic in a different variable layout. Each
received four fresh observation panels under two goals that require
different instruments. The stored procedure picks the best instrument
for predicting mineral attributes on all 20 panels and for distinguishing
pairs of strata on none. Both properties follow from the scoring rule
and panel design. The adapter and call mechanism are supplied.

The [primary design](https://github.com/TheIllusionOfLife/open_world_discovery/commit/34895d8)
preceded 500 local Gemma 4 26B calls. All returned valid choices. The
sample includes only histories with a verified rule. It measures use
conditional on availability. It cannot measure a new coaching effect.

## Naming the purpose and judging the match

Without a purpose statement, Gemma named the learned rule's purpose
in 9/10 presentations and the authored pair-counting rule's purpose in
10/10. Both exceeded 8/10. The input mapping itself gives clues about
the domain. The two display orders repeat the same five formulas.

| Procedure shown with a panel | Correct on prediction | Correct on distinguishing pairs |
|---|---:|---:|
| Learned, no purpose statement | 9/20 | 8/20 |
| Pair counter, no purpose statement | 20/20 | 6/20 |
| Learned, explicit purpose | 20/20 | 4/20 |

The correct answer for the pair counter is the reverse of the learned rule
on each task. On just 11/40 task contexts Gemma judged both undocumented
formulas correctly. Explicit documentation increased acceptance on both
goals. No format reached 16/20 correct on each. The judgment probes used
a constrained binary vocabulary. Answer order varied across panels, so a
wrong answer alone does not isolate a conceptual error.

## Acting on the judgment

| Policy | Execute on prediction | Execute on distinguishing | Prediction accuracy | Pair distinction probability |
|---|---:|---:|---:|---:|
| Direct | 0% | 0% | 68.03% | 74.04% |
| Forced | 100% | 100% | 71.71% | 73.65% |
| A/B | 56.25% | 96.25% | 69.97% | 73.63% |
| 実行 / 自力 | 85% | 100% | 71.18% | 73.65% |
| Words with own fit judgment | 60% | 95% | 70.00% | 73.39% |
| Mechanical execution on affirmative fit | 100% | 80% | 71.71% | 73.45% |

The direct choice was optimal on 6/20 prediction and 2/20 pair tasks.
The word policy gained 3.16 percentage points on prediction and lost
0.38 on distinguishing. It called the tool 15 points more often on
the incompatible goal. The mechanical policy came closest, with a
20-point preference for the right goal against a 25-point requirement.
Direct choices can also be suboptimal, so incorrect delegation need
not always decrease the realized score.

Even in the four contexts with a correct documented rejection, the
independent action prompts invoked the rule on 16/16 letter and 8/8
word trials. When shown that rejection explicitly, Gemma still invoked
it on 3/4. Across all 40 contexts, supplying an affirmative cue led to
32 calls versus 13 for a negative cue, holding word order fixed. The
cue changed behavior even though its content was sometimes false.

| History | Letters, prediction / pairs | Words, prediction / pairs | Own judgment shown, prediction / pairs | Mechanical, prediction / pairs |
|---|---:|---:|---:|---:|
| bcda | 9/16 · 16/16 | 6/8 · 8/8 | 2/4 · 4/4 | 4/4 · 3/4 |
| cbad | 10/16 · 16/16 | 7/8 · 8/8 | 4/4 · 4/4 | 4/4 · 3/4 |
| cdab | 9/16 · 15/16 | 5/8 · 8/8 | 2/4 · 4/4 | 4/4 · 4/4 |
| dabc | 8/16 · 16/16 | 8/8 · 8/8 | 2/4 · 3/4 | 4/4 · 2/4 |
| dcba | 9/16 · 14/16 | 8/8 · 8/8 | 2/4 · 4/4 | 4/4 · 4/4 |

Counts are invocations. No autonomous condition met all criteria within
any history. Mechanical execution passed in three of five individually.
Each history has only four panels, with repeated decisions per panel.

## Label and order sensitivity

| Matched change | Prediction decisions changed | Pair decisions changed |
|---|---:|---:|
| A ↔ B at fixed position | 3/40 | 3/40 |
| First ↔ second at fixed letter | 35/40 | 3/40 |
| First ↔ second for word commands | 6/20 | 0/20 |

The tool was chosen in 80/80 letter trials when first and 42/80 when
second. Both A and B had 61/80 invocations. The strong position effect
on prediction has the opposite direction to the apparent preference
in study 28, where label and order moved together.

### Exploratory wording check

After seeing the reversal, we [froze one additional contrast](https://github.com/TheIllusionOfLife/open_world_discovery/commit/c5eb7ed).
We inserted the fallback clause from study 28 into each of the 160
letter prompts and reran them. All [160 answers](evidence/scope29/note.json)
were valid. Sixteen decisions changed, all when the tool was second.
Prediction invocations in second position went from 5/40 to 12/40 and
pair invocations from 37/40 to 36/40. First position remained at 80/80.

The clause alone did not reproduce the earlier pattern. Other prompt
details, panels and token limits also differed between studies. This
later check reuses the same cases in another server session. It does
not establish a stable preference across tasks.

## Implication

The ability to name a formula's purpose did not reliably carry over to
matching it to an objective. Even an explicit judgment only partially
controlled action. A useful next comparison would separately name the
task goal and procedure purpose in a shared vocabulary and score the
agreement of the two answers against direct fit judgments. Compare any
automatic matching policy with free choice on new panels. This isolates
the cost of asking for a joint judgment. Automatic matching would still
be an intervention supplied by the researcher.

## Reproduction

Run from the repository root. The original library is read from
`evidence/reuse28/library.json`. No network or model is needed for replay.

```sh
set -eo pipefail
root=evidence/scope29
uv run python applicability.py "$root/events.jsonl" --replay | diff - "$root/result.json"
uv run python applicability_audit.py "$root/result.json" | diff - "$root/audit.json"
uv run python applicability_wording.py "$root" --replay | diff - "$root/note.json"
```

To repeat inference with the pinned local Ollama profile on port 18473,
use a new directory. These commands repeat the panel seeds.

```sh
root=$(mktemp -d)
uv run python applicability.py "$root/events.jsonl" > "$root/result.json"
uv run python applicability_audit.py "$root/result.json" > "$root/audit.json"
uv run python applicability_wording.py "$root" > "$root/note.json"
```
