# Explicit predictions improved experiment selection, but Gemma discarded viable hypotheses

Gemma chose the decisive experiment on **300/576** menus when shown
two rules. Adding their predictions raised this to **514/576**.
When both rules agreed with the observation, it kept both on **0/384**
and **13/384** trials respectively. Neither condition passed all four
[prespecified criteria](hypothesis_choice_protocol.md).

## What changed?

In [study 36](simplification_report.md), Gemma had to write a four-bit
rule. Here we gave it both candidates consistent with the same four
examples in each of 96 histories. It chose an experiment from three
possibilities. In separate calls we showed each possible observation
and asked which rules survived. X and Y selected one rule each. Z
retained both. The table condition added the predictions of the two
rules for each displayed experiment. Those predictions came from code.

Each history has two assignments of the rules to X and Y. Selection
also has three menu rotations. We tested the updater on every outcome
regardless of what Gemma chose, so a poor selection cannot hide a good
update. The paired update requires the model to keep the right rule
on success **and** the other rule on failure for the same experiment.
The joint score also requires choosing that experiment.

| Criterion | Rules | Rules with predictions | Required |
|---|---:|---:|---:|
| Choose the decisive experiment | 300/576 (52.08%) | 514/576 (89.24%) | 60% |
| Pass the paired update | 65/192 (33.85%) | 146/192 (76.04%) | 60% |
| Keep both rules when evidence is inconclusive | 0/384 (0%) | 13/384 (3.39%) | 80% |
| Choose correctly and pass the paired update | 94/576 (16.32%) | 393/576 (68.23%) | 40% |

Across matched presentations, showing predictions gained 224 correct
experiment choices and lost 10. It gained 85 paired updates and lost
four. Joint success gained 304 and lost five. A uniform choice would
identify the decisive experiment one third of the time. Using the same
updaters, uniform selection would yield 11.28% and 25.35% joint success.
A program that chooses the disagreement and filters out contradicted
predictions solves every case in this noiseless family.

## When the evidence does not decide

In the [first history](evidence/choice37/learn.jsonl#L1-L14), X is
`000*` and Y is `*00*`. Each wildcard accepts either bit. The experiment
`1001` distinguishes them. The table led Gemma to pick it in all six
presentations. With X assigned the narrow rule, success led to Y and
failure to X, both correct. After swapping the names, it chose X on
both outcomes.

Now consider `0011`. Both rules predict failure. Observing failure
leaves both viable. The table explicitly gave both predictions, yet
Gemma chose X alone under both assignments. This behavior recurred
across histories.

| Evidence and correct answer | Chose X | Chose Y | Kept both |
|---|---:|---:|---:|
| Rules, X only | 177 | 13 | 2 |
| Rules, Y only | 125 | 66 | 1 |
| Rules, both | 361 | 23 | 0 |
| Predictions, X only | 177 | 15 | 0 |
| Predictions, Y only | 34 | 158 | 0 |
| Predictions, both | 347 | 24 | 13 |

All 92 net gains in individual decisive updates came when Y was correct.
The X total stayed at 177. With predictions, 347 of the 371 erroneous
eliminations under ambiguous evidence favored X. The answer for keeping
both was always Z and always presented last. The experiment leaves open
how much of this error reflects response position, wording or reasoning
about inconclusive evidence.

## Order and transfer checks

| Measure | Rules | Rules with predictions |
|---|---:|---:|
| Chose A / B / C | 345 / 96 / 135 | 246 / 144 / 186 |
| Same experiment across all rotations | 74/192 | 137/192 |
| Correct experiment across all rotations and assignments | 17/96 | 56/96 |
| Update correct after success | 141/192 | 181/192 |
| Update correct after failure on decisive probe | 102/192 | 154/192 |
| Paired update with narrow rule named X | 60/96 | 92/96 |
| Paired update with narrow rule named Y | 5/96 | 54/96 |
| Paired update under both assignments | 4/96 | 50/96 |

Study 36 found 70/288 decisive choices and 1/96 paired updates. Counting
those same observations under both assignments here gives 140/576 and
2/192. Relative to that repeated reference, rules alone gained 182
choices and lost 22, and gained 64 paired updates and lost one. We
changed the prompt, supplied the alternative hypothesis and replaced
rule construction with a three-way choice. These comparisons cannot
isolate the effect of removing rule generation.

The same histories, rotations and responses appear in multiple scores.
The comparisons are descriptive. The only disagreement in a menu is
also the only row containing a predicted success. The broader pattern
always wins after a decisive success, and all ambiguous observations
are failures. A shortcut exploiting those regularities could perform
well. A next test could rotate the answer for keeping both, test each
hypothesis independently and include cases where both predict success.

## Evidence and replay

The [runner and protocol](https://github.com/TheIllusionOfLife/open_world_discovery/commit/3424b053c47566feccc71f6f9416957f48eee4af)
were frozen before inference. We logged [2,688 independent requests](evidence/choice37/learn.jsonl)
using the pinned local Gemma 4 26B and Ollama profile. All answers
parsed and stopped normally. Usage was 434,784 input and 10,752 output
tokens. The largest combined count was 175 tokens within a 2,048-token
window.

The dedicated runner ran out of GPU memory after 142 completed answers.
A shared local server continued until it disconnected after 926 total.
A dedicated server completed the remainder. Both prefixes matched byte
for byte. No recorded answer was replaced. We sealed the [choices](evidence/choice37/learn.json)
before [scoring](evidence/choice37/transfer.json). The [audit](evidence/choice37/audit.json)
checks the scores against full truth sets, including the post hoc
breakdown by correct answer.

Replay offline from the repository root.

```sh
set -eo pipefail
root=evidence/choice37
uv run python hypothesis_choice.py learn "$root" --replay | diff - "$root/learn.json"
uv run python hypothesis_choice.py transfer "$root" | diff - "$root/transfer.json"
uv run python hypothesis_choice_audit.py "$root" | diff - "$root/audit.json"
```

For fresh inference, use the pinned local profile on port 18473. After
an interruption, create a new directory and add `--resume path/to/partial.jsonl`
to the learning command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python hypothesis_choice.py learn "$root" > "$root/learn.json"
uv run python hypothesis_choice.py transfer "$root" > "$root/transfer.json"
uv run python hypothesis_choice_audit.py "$root" > "$root/audit.json"
```
