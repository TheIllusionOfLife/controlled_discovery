# Correctly identifying a conflict did not ensure a correct update

Gemma 4 26B solved **18.75%** of paired updates when given the raw
observations alone. Showing the model its own judgments about which
predictions contradicted each observation lowered this to **4.86%**.
Even with completely correct conflict labels it solved only **8.33%**.
The [prespecified intervention](contradiction_protocol.md) failed.

## A pair where the intermediate judgments were right

Consider two hypotheses that both predict blue. The first observation
is blue. Gemma correctly reported [no conflict](evidence/contradiction41/learn.jsonl#L37).
In a new experiment X predicts blue and Y predicts red. Looking at that
experiment alone, the model identified [Y as contradicted by blue](evidence/contradiction41/learn.jsonl#L40)
and [X as contradicted by red](evidence/contradiction41/learn.jsonl#L43).

We then showed both observations and the two conflict labels to a
fresh session. With the same menu, Gemma retained both hypotheses
[for blue](evidence/contradiction41/learn.jsonl#L547) and
[for red](evidence/contradiction41/learn.jsonl#L556). Either result
uniquely determined the correct hypothesis.

## Reversing only the second observation

A pair passes when Gemma keeps X alone for X's result and Y alone for
Y's result. For each of eight ambiguous displays we tested two directions
of the distinguishing experiment. Each of the two conflict questions
and the final survivor question had three answer rotations. We crossed
these independently and matched them across outcomes, giving 432 pairs.
The same 48 direct pairs from [study 40](stopping_report.md) count nine
times each. The fresh run reproduced all 240 shared [study 39](memory_action_report.md)
answers, including the controls.

| Method | Both results correct / 432 | Same answer / 432 | Individual results correct / 864 |
|---|---:|---:|---:|
| Direct | 81 (18.75%) | 288 | 495 (57.29%) |
| Two unknown labels | 45 (10.42%) | 306 | 360 (41.67%) |
| Own conflict labels | 21 (4.86%) | 306 | 258 (29.86%) |
| Correct labels supplied | 36 (8.33%) | 234 | 270 (31.25%) |
| Code combines own labels | 252 (58.33%) | 126 | 684 (79.17%) |

Against direct, showing the model its own labels gained 12 pairs and
lost 72. Against unknown labels it gained three and lost 27. Reversing
the correct second label yielded zero correct pairs. We required 80%
on pairs and a ten-point gain over both direct and unknown labels, with
no deterioration against direct on either control below.

## Which part failed?

Gemma identified the conflicting hypothesis on 38/48 isolated displays
with a conflict and correctly reported none on 24/24 without one. When
its judgments were correct across both branches, the final model call
solved only **15/252** pairs. The other six successful pairs included
at least one wrong intermediate judgment.

As a diagnostic we removed every hypothesis flagged in either model
answer using code. That rule passed 252/432 pairs. The procedure supplies
the elimination step externally. Its performance also depended on the
words used to describe the same logical cases.

| Display | Direct | Unknown | Own | Correct labels | Code |
|---|---:|---:|---:|---:|---:|
| Success / failure | 27/216 | 18/216 | 12/216 | 27/216 | 36/216 |
| Red / blue | 54/216 | 27/216 | 9/216 | 9/216 | 216/216 |
| X printed first | 54/216 | 45/216 | 18/216 | 27/216 | 144/216 |
| Y printed first | 27/216 | 0/216 | 3/216 | 9/216 | 108/216 |

The first two rows and last two rows partition the same pairs in
different ways. In the color cases the isolated judgments contained
enough information for the rule to solve every pair. The model still
failed on 207/216 when given those judgments alongside the observations.

## Keeping earlier evidence

The second experiment in these controls makes the same prediction
under both hypotheses. The correct surviving set therefore stays
unchanged. Showing Gemma its own labels improved retention of both
hypotheses when both remained possible, but reduced retention of the
right singleton when the first observation was decisive.

| Method | Retain the right singleton / 864 | Retain both / 432 |
|---|---:|---:|
| Direct | 387 (44.79%) | 342 (79.17%) |
| Two unknown labels | 315 (36.46%) | 360 (83.33%) |
| Own conflict labels | 303 (35.07%) | 387 (89.58%) |
| Correct labels supplied | 333 (38.54%) | 387 (89.58%) |
| Code combines own labels | 684 (79.17%) | 432 (100%) |

## Exploratory comparison with only the conflict labels

After primary scoring we [specified a follow-up](https://github.com/TheIllusionOfLife/open_world_discovery/commit/d02c5de0c2afb8c44e8d9b1d742c82b8137bbc24)
that removes the raw predictions and observations. We kept the initial
premise, populated conflict line, instruction, seed and final answer
menu. Identical requests were reused across histories.

Gemma picked **A on all 138 calls**. Across the [first three calls](evidence/contradiction41/only.jsonl#L1-L3)
the meaning of A changes from X alone to Y alone to both. The letter
always appears first, so this design cannot separate a preference for
the letter from a preference for the first position. For both own and
correct labels, [zero pairs](evidence/contradiction41/only.json) passed
and each redundant control scored one third. The 138 calls finished
normally, with 13,020 input and 563 output tokens.

A next test could ask the model to name the surviving hypotheses
directly and compare that with separately shuffled letters and display
positions. Keep the conflict judgments fixed and score both outcomes.
This would test whether the response format helps explain the loss
of information between the two stages.

## Evidence and limits

We [fixed the primary runner and criteria](https://github.com/TheIllusionOfLife/open_world_discovery/commit/b6750fb18053d0fb3b60d0fab34b86a5df9d0f47)
before inference. The [942 local calls](evidence/contradiction41/learn.jsonl)
include 72 isolated judgments and 870 distinct update requests. Every
response parsed and finished normally. The primary run used 113,118
input and 3,877 output tokens with at most 136 combined tokens in a
2,048-token context. We [sealed the decoded answers](evidence/contradiction41/learn.json)
before [scoring](evidence/contradiction41/transfer.json). An independent
[audit](evidence/contradiction41/audit.json) recomputes the answers
from displayed predictions, observed words and menu meanings.

The 80 histories reuse six initial logical cases. We reused identical
requests across conditions and layouts. These counts are dependent.
The conflict procedure adds two isolated calls, and even adding unknown
labels changed performance. The results apply to these prompts and
this model. We supplied the experiment and noiseless predictions. This
study tests updating alone, with no autonomous experiment selection,
stopping or open-world learning.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/contradiction41
uv run python contradiction.py learn "$root" --replay | diff - "$root/learn.json"
uv run python contradiction.py transfer "$root" | diff - "$root/transfer.json"
uv run python contradiction_audit.py "$root" | diff - "$root/audit.json"
uv run python contradiction_only.py "$root" --replay | diff - "$root/only.json"
```

For fresh inference use the pinned local model on port 18473 or pass
`--port` to the inference commands. The exploratory comparison always
uses the archived primary judgments. Resume an interrupted inference
in a fresh directory with `--resume path/to/partial.jsonl`.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python contradiction.py learn "$root" > "$root/learn.json"
uv run python contradiction.py transfer "$root" > "$root/transfer.json"
uv run python contradiction_audit.py "$root" > "$root/audit.json"
uv run python contradiction_only.py "$root" > "$root/only.json"
```
