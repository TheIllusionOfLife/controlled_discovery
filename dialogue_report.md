# What did Gemma do with Codex's advice?

[Protocol](dialogue_protocol.md) · [Opening dialogue](evidence/dialogue25/result.json) · [Worked example](evidence/check25/result.json) · [Summary check](evidence/format25/result.json)

**The learner changed its choices without a reliable improvement.**
Gemma 4 26B stopped after the first answer. Its expected accuracy fell
from 67.88% to 66.49% on 24 unseen menus. In a separate exercise Codex
corrected a counting error. The apparent advantage over self-review
disappeared when we removed the self-review's extra worked example.

## Gemma initiates

Gemma wanted to split the candidates evenly. It asked Codex whether the
distribution of the prediction target could lead to a better choice.
Codex explained how to partition by each possible test result and count
the majority target label in each partition. On the practice case, B
gets five of eight correct and D only four despite an even split.
Gemma restated the method, describing groups by target instead of test
result, then chose STOP. Its wording raised a question about which way
it was grouping candidates. We did not force another learner question.

| First panel | One target | Two targets | Overall | Optimal choices |
|---|---:|---:|---:|---:|
| Original | 69.79% | 65.97% | 67.88% | 11/24 |
| Self-review | 68.75% | 65.28% | 67.01% | 9/24 |
| First reply and full exchange | 66.67% | 66.32% | 66.49% | 9/24 |

Relative to the original method, eight choices changed, three scores
improved and four fell. Uniform selection averages 65.97%. Optimal
selection averages 76.22%. The accuracy criterion failed. The single
reply and full exchange coincide, so follow-up value is unmeasured.

## Codex initiates a separate check

A new example used eight faults. Faults 1 through 4 cause a stop. Only
fault 1 tests positive under A. Under B, faults 1, 2, 3 and 5 test
positive. Gemma chose B correctly but counted five correct negatives,
including fault 5 in the negative group. The negative group is 4, 6,
7 and 8. Three of those four do not cause a stop. B therefore scores
3 + 3 = 6, compared with 1 + 4 = 5 for A. The verbal ambiguity in the
first exchange did not establish a reversed calculation. The written
attempt exposed a specific counting error.

Codex returned this correction. Gemma then explicitly instructed itself
to partition the candidates without omissions or overlap and count the
majority in each group. A matched private call received the same attempt
without the correction. All three methods faced the same new 24 menus.
Compare only within each panel.

| Second panel | One target | Two targets | Overall | Optimal choices |
|---|---:|---:|---:|---:|
| Inherited from first exchange | 71.88% | 68.06% | 69.97% | 10/24 |
| Self-review as emitted | 67.71% | 67.01% | 67.36% | 6/24 |
| After Codex correction | 72.92% | 69.10% | 71.01% | 11/24 |
| Self-review summary alone, post hoc | 71.88% | 70.49% | 71.18% | 13/24 |

The correction gained 1.04 points over the inherited method and 3.65
over raw self-review. It missed the two-point criterion against both
controls taken together. A uniform choice averages 67.10% and the best
possible choices average 77.26%.

**The raw comparison is confounded.** The private update was 202
characters and included a faulty worked example despite the 100-character
request. The corrected method was 91 characters. We preserved both
responses. In an additional check we retained exactly the text after
the private answer's explicit summary heading, holding the 24 menus and
seeds fixed. Thirteen choices changed. The corrected method scored 0.17
points below this shorter private control. Removing the example changes
both content and length. This check cannot distinguish their effects.

This is one local learner and its experiment designer as coach.
A majority-vote evaluator calculates the expected accuracy of a chosen
test. The model only selects a letter. The 48 menus are repeated
decisions and the second exercise is exploratory. No human consultation
record was used. Before scaling, separate worked calculations from stored
methods in every arm and verify how the learner executes its own rule.

## Run or replay

Use the [pinned Ollama profile](series26_protocol.md) on localhost port
18473. For a fresh run choose a new stream and directory. At each
Codex prompt the coaching agent reads the displayed question and sends
one line of at most 500 characters to standard input. The runs here
used the active Codex chat with a terminal connection to the learner.
The script does not start a separate Codex service. No user relay was
needed. Use only AI responses suitable for disclosure. Both sides of
the exchange are logged.

```sh
uv run python dialogue.py runs/new-dialogue --stream fresh01 > runs/new-dialogue.json
```

To replay the 81 initial calls, 75 diagnostic calls and 24 additional
choices offline, run the following from the repository root.

```sh
uv run python dialogue.py evidence/dialogue25 --replay | diff - evidence/dialogue25/result.json
uv run python dialogue.py evidence/check25 --stream check01 --teach-from evidence/dialogue25/result.json --replay | diff - evidence/check25/result.json
uv run python dialogue.py evidence/format25 --format-check evidence/check25/result.json --replay | diff - evidence/format25/result.json
```
