# A counterexample changed the question more than the prediction

[Protocol](counterexamples_protocol.md) · [475 recorded calls](evidence/counterexamples26.jsonl) · [Selections, rules and scores](evidence/counterexamples26.json)

**Targeting the learner's mistake changed the first question on 41.86%
of unseen tasks relative to its starting method.** Prediction accuracy
improved by just 0.34 percentage points. Compared with equally budgeted
private practice, the estimate was −0.36 points. The prespecified transfer
criterion failed.

## What the learner received

Two learners started on different problems in each of 48 blocks. An
independent session of the same model learned a rule from a second packet.
A fixed search compared that rule with each learner's rule on 24 further
menus. The learner saw one menu, its own choice and the outcomes of all
eight possible questions. No peer weights or explanations were shared.
Replay swapped the two selected menus within each block, preserving the
set of examples. Private practice used the learner's own revision on
the second packet as the challenger. Maximum used the largest possible
one-probe loss to select the example without any reviewer.

The independent rule beat the learner on at least one menu for 63 of 96
learners. For the other 33, the interpreter supplied the first observed
failure. The corresponding private counts were 43 and 53. All learners
remained in the analysis. Thus the targeted estimate includes a fallback
and measures the whole selection procedure. Withholding initial weights
from the reviewer was the operational definition of independence.

## Transfer to new tasks

| Condition | Two-probe accuracy | Switch | Ball | First probe changed vs start |
|---|---:|---:|---:|---:|
| Initial | 79.49% | 80.36% | 78.63% | 0% |
| Targeted | 79.84% | 80.68% | 78.99% | 41.86% |
| Replay | 79.58% | 80.37% | 78.79% | 31.18% |
| Private | 80.20% | 81.12% | 79.27% | 39.91% |
| Maximum | 79.71% | 80.62% | 78.80% | 41.41% |

| Targeted minus comparison | Points | Paired 95% interval | Block wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Replay | +0.25 | −0.36 to +0.87 | 16 / 20 / 12 | .572 |
| Private | −0.36 | −0.98 to +0.26 | 8 / 31 / 9 | 1.000 |
| Initial | +0.34 | −0.61 to +1.30 | 24 / 8 / 16 | .268 |
| Maximum | +0.13 | −0.44 to +0.69 | 11 / 27 / 10 | 1.000 |

Differences use unrounded scores. Each block contributes one paired
difference after averaging the two learners on the same 16 tasks. Both
family means rose slightly against the initial rule. All four approximate
intervals contain zero and have upper endpoints below the required two
points. The data do not establish that private practice is superior.

## Where the effect diminished

| Comparison with targeting | Different example, out of 96 | Different updated weights | First probe differs on held-out tasks |
|---|---:|---:|---:|
| Replay | 72 | 44 | 27.34% |
| Private | 40 | 24 | 16.41% |
| Maximum | 48 | 30 | 21.61% |

All 96 targeted menus exposed a mistake. The updated rule selected an
optimal probe on 33 of them. Only 53 replayed menus exposed an error
for the new recipient, of which 5 were fixed. Private practice fixed
36 of 96 on its own examples and maximum fixed 31 of 96. The examples
differ, so these correction counts answer different questions.

As an **exploratory diagnostic**, score every updated rule on the same
96 targeted examples. Targeted solved 33, replay 23, private 32 and
maximum 32. On unseen systems, the targeted update improved two-probe
accuracy on 396 learner–task pairs, worsened it on 357 and tied on 783.
These 1,536 pairs are repeated observations. Even at one probe, the
training horizon, the mean held-out gain was only 0.29 points. This
weakens a simple explanation based on the difference in probe budgets.

## Implication for Blueprint B

This experiment shows that a message can affect behavior while leaving
little net transfer. It does not isolate language-based criticism or
heterogeneous peers. A useful next test is whether a learner can fix a
failure while preserving earlier correct decisions. Compare the same
failure paired with one previously successful case against two failures
and an equally sized private packet. Track corrections and regressions
on separate unseen cases. Keep Blueprint A pending.

## Cost and reproduction

Gemma 4 26B on local Ollama used 180,093 input and 6,391 output tokens.
Counting shared calls once per logical use gives 288 steps each for
targeted, replay and private, and 192 for maximum. Their respective
logical input totals were 114,779, 114,779, 116,879 and 72,194. No
external messages were sent. These are counts of inference steps and
tokens, not measurements of equivalent computation.

The first command checks all requests and regenerates the frozen report.
For fresh inference, use the [pinned local setup](series26_protocol.md)
with a new path and omit `--replay`. The second command reproduces the
exploratory counts and the one-probe diagnostic.

```sh
uv run python series26.py counterexamples --replay evidence/counterexamples26.jsonl | diff - evidence/counterexamples26.json
uv run python - <<'PY'
import json
from statistics import mean
from counterexamples import pool, probe
from discovery import canonical, measure, panel, PROBES, reward

data = json.load(open("evidence/counterexamples26.json"))
rows = []
for block, pair in data["trajectories"].items():
    b = int(block)
    menus, tests = pool(b), panel(b)
    for person in pair:
        arms = person["arms"]
        menu = menus[arms["targeted"]["menu"]]
        old = person["initial"][1]
        def one(t, w):
            return reward(t.laws, probe(b, t, w)) / 64
        for arm, result in arms.items():
            new = result["weights"]
            solved = one(menu, new) == max(reward(menu.laws, k) for k in PROBES) / 64
            delta = [measure(t, canonical(b, new)) - measure(t, canonical(b, old)) for t in tests]
            rows.append((arm, solved, mean(one(t, new) - one(t, old) for t in tests), delta))
for arm in ("targeted", "replay", "private", "maximum"):
    group = [row for row in rows if row[0] == arm]
    changes = [x for row in group for x in row[3]]
    print(arm, sum(row[1] for row in group), round(100 * mean(r[2] for r in group), 3),
          sum(x > 0 for x in changes), sum(x < 0 for x in changes))
PY
```
