# Gemma wrote more usable rules but rarely chose to use them

[Protocol](reuse_protocol.md) · [Conversation and proposals](evidence/reuse28/train.jsonl) · [Pass histories](evidence/reuse28/train.json) · [Library](evidence/reuse28/library.json) · [Transfer](evidence/reuse28/deploy.json) · [Audit](evidence/reuse28/audit.json)

**Individual replies helped Gemma produce verified expressions in this
sample. The gain disappeared against fixed advice when Gemma decided
whether to use them.** Neither the interactive coaching criterion nor
any arm's selective reuse criterion passed. The procedure itself would
have picked the best instrument on every prediction panel where it
was available. Label sensitivity makes it hard to infer why the learner
declined it.

## Acquiring a procedure

Gemma asked eight questions. One draft, under mapping `cbad`,
compared the wrong pairs and predicted six hits when only four were
possible. I explained which variables belonged together. Gemma then
returned the exact formula on both attempts. The fixed explanation also
worked on that history. All conditions started with the same draft and
question and had two further calls per history.

| Condition | Initial pass | Revision 1 | Revision 2 | Saved | Recovered from a failed draft |
|---|---:|---:|---:|---:|---:|
| Private review | 1/8 | 0/8 | 0/8 | 1/8 | 0/7 |
| Fixed explanation | 1/8 | 2/8 | 2/8 | 2/8 | 1/7 |
| Codex reply | 1/8 | 4/8 | 4/8 | 5/8 | 4/7 |

The archive kept the first passing expression per history. One coached
history (`dcba`) and the initially successful private history (`cdab`)
lost a correct rule on revision. Saving the first verified solution
protected both. The coached archive gained three histories over fixed
advice and four over private review, with no losses. These are eight
paired histories under one shared model and one coach.

Five drafts hit the 160-token cap. Of 16 revisions per condition, six
coached, eight fixed and nine private outputs hit it. The coached
revision prompts totaled 7,035 input tokens against 6,717 fixed and
6,322 private. Replies often supplied the exact variables to compare
and a worked example. That difference in information limits attribution
to dialogue. The coach could see earlier exchanges and interim training
outputs. Transfer began only after all training was complete.

In a post hoc format check, looking for any standalone passing line
anywhere in the raw proposals, including truncated output, found one
additional coached history (`adcb`). This uses the verifier to search
within an answer and did not affect storage or scoring.

## Applying the saved rule to new observations

A fresh process read only the verified expressions and variable layouts.
The harness supplied the grouping of four colors into two pairs and a
description of what the procedure does. Gemma chose whether to delegate
without seeing the tool result or the separately elicited direct choice.
The same 24 panels were evaluated for prediction and for distinguishing
pairs. The numbers below are expected success rates over strata and
pairs respectively, averaged across panels and both label assignments.
Automatic use falls back to direct choice if no procedure exists.

| Condition | Prediction, elected | Prediction, automatic | Distinguishing, elected | Distinguishing, automatic |
|---|---:|---:|---:|---:|
| Direct | 69.85% | 69.85% | 75.05% | 75.05% |
| Private | 70.12% | 71.16% | 74.96% | 74.88% |
| Fixed | 70.29% | 71.49% | 74.91% | 74.78% |
| Codex | 70.29% | 73.03% | 74.81% | 73.98% |
| Best possible instrument | 74.23% | 74.23% | 78.12% | 78.12% |

For Codex, automatic application gained 3.18 points over direct prediction
but lost 1.07 on distinguishing pairs. With discretion, the differences
were +0.44 and −0.24 points. Elected prediction tied fixed advice in
all eight histories. The three extra coached libraries yielded no net
prediction gain. The overall comparison with private review was +0.16
points. Differences use unrounded scores.

| Codex vs control | Prediction wins / ties / losses | Distinguishing wins / ties / losses |
|---|---:|---:|
| Direct | 2 / 6 / 0 | 2 / 3 / 3 |
| Private | 1 / 7 / 0 | 2 / 4 / 2 |
| Fixed | 0 / 8 / 0 | 2 / 5 / 1 |

## Choosing whether to delegate

Each available procedure faced each panel twice, with opposite option
assignments. All direct and delegation answers were valid. The
denominators below exclude absent procedures.

| Condition | Prediction delegations | Distinguishing delegations | Prediction panels with a changed decision | Distinguishing panels with a changed decision |
|---|---:|---:|---:|---:|
| Private | 1/6 | 3/6 | 1/3 | 3/3 |
| Fixed | 2/12 | 5/12 | 2/6 | 5/6 |
| Codex | 4/30 | 11/30 | 4/15 | 11/15 |

Every delegation with a procedure present occurred when delegation was
the second option, B. No panel showed a stable decision to delegate in
both orderings. Under Codex the tool was optimal on 15/15 prediction
panels and 0/15 distinguishing panels by the conflict design. Yet the
learner delegated 13.3% versus 36.7% of the time. Letter, position and
the enum interface remain entangled. These repeated choices do not give
30 independent trials.

The next test should freeze this library and separate recognizing when a
procedure applies from choosing to invoke it. Ask for the relevant goal
in words before exposing action labels, then vary the order and encoding
of the actions on fresh panels. Keep the no-tool and forced-tool controls.
This would distinguish a failure of applicability judgments from a
decision interface that suppresses correct judgments.

## Reproduction

The [frozen implementation](https://github.com/TheIllusionOfLife/controlled_discovery/commit/94e8be7)
preceded all 64 local training and 336 transfer calls. The eight coach
replies came from the active Codex session. Replay checks prompts,
responses through their downstream results, and the library. It cannot
recreate a new coach's answers or guarantee identical inference.

```sh
set -eo pipefail
root=evidence/reuse28
uv run python reuse.py train "$root" --replay | diff - "$root/train.json"
uv run python reuse.py deploy "$root" --replay | diff - "$root/deploy.json"
uv run python reuse_audit.py "$root" | diff - "$root/audit.json"
```

For a fresh run use an empty directory, a local pinned Ollama server
on port 18473 and an interactive coach. Redirect stdout only. Prompts
go to stderr. These commands repeat the seeds and tasks.

```sh
root=$(mktemp -d)
uv run python reuse.py train "$root" > "$root/train.json"
uv run python reuse.py deploy "$root" > "$root/deploy.json"
uv run python reuse_audit.py "$root" > "$root/audit.json"
```
