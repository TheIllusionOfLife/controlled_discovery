# Does remembering past experiments improve the next proposal?

[Frozen protocol](experience_protocol.md) · [Model calls](evidence/experience.jsonl) · [Histories, proposals and paired differences](evidence/experience.json)

**The model gained little from seeing which earlier experiments paid off.** Correct records beat an equally long archive with scrambled rewards by 0.14 percentage points. Simply passing on a previously selected rule gained 2.31 points over starting fresh. In an additional check, deploying that rule unchanged scored 80.40% and asking the model to revise it scored 80.17%.

## What the comparison isolates

In the [previous study](longitudinal_report.md), an external evaluator could create apparent progress by selecting among random proposals. Here each block starts with a shared five-episode history. We vary what reaches the sixth decision and score the proposed rule directly, before any final selection. All model conditions get the same 16 current examples, paired sampling seeds and fresh contexts. A separate call summarizes the five trials for the explanation condition. That condition receives the note alone alongside the current examples.

Each of 48 fresh blocks supplies 16 held-out tasks, eight switches and eight Hamming balls. Each rule chooses two probes adaptively. Accuracy averages prediction of eight target bits over all eight possible true laws. The independent unit is the block. The experiment isolates access to a shared past at one decision. It cannot tell us how different memory systems would change the entire training trajectory.

## Results

“Tied” counts blocks where the weights give every possible probe the same score, so the first available probe always wins. Input is the total number of prompt tokens for the 48 final calls per condition. The explanation also costs 16,605 input and 1,297 output tokens to generate.

| Information or method | Accuracy | Switch | Ball | Tied / 48 | Input |
|---|---:|---:|---:|---:|---:|
| A · Current examples only | 77.87% | 78.90% | 76.84% | 23 | 21,097 |
| B · Retained rule | 80.17% | 81.09% | 79.26% | 11 | 22,153 |
| C · Rule and outcome history | 79.50% | 80.58% | 78.43% | 23 | 34,582 |
| D · All observations | 78.65% | 79.49% | 77.81% | 17 | 107,361 |
| E · Model explanation | 78.56% | 79.72% | 77.40% | 23 | 22,538 |
| Scrambled past rewards | 78.51% | 79.48% | 77.53% | 18 | 107,361 |
| Hybrid · Model revises F | 80.93% | 81.86% | 80.00% | 6 | 22,249 |
| F · Ranker on all six packets | 82.69% | 83.40% | 81.98% | 0 | — |
| Ranker on current packet | 81.47% | 82.51% | 80.43% | 0 | — |
| Ranker on first packet | 80.64% | 81.60% | 79.68% | 0 | — |
| Ranker on first three packets | 82.21% | 82.95% | 81.47% | 0 | — |

The ranker compares pairs of experiments within each menu. It rewards ordering them like their verified rewards and penalizes reversals. It exhaustively searches the 97 distinct ranking directions using the known [equivalence of weights](longitudinal_report.md#why-an-exact-random-comparison-is-possible). Its objective and search are engineered. Its advantage over a single model call combines those differences.

| Paired comparison | Difference in points | Approximate 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| D − A (primary) | +0.78 | −0.65 to +2.22 | 24 / 9 / 15 | 0.200 |
| D − scrambled | +0.14 | −1.09 to +1.38 | 13 / 22 / 13 | 1.000 |
| D − B | −1.52 | −2.81 to −0.24 | 14 / 7 / 27 | 0.060 |
| B − A | +2.31 | +0.92 to +3.69 | 25 / 12 / 11 | 0.029 |
| C − A | +1.64 | +0.35 to +2.93 | 22 / 15 / 11 | 0.080 |
| E − A | +0.69 | −0.78 to +2.17 | 19 / 14 / 15 | 0.608 |
| E − C | −0.94 | −1.87 to −0.02 | 8 / 23 / 17 | 0.108 |
| F − D | +4.04 | +3.07 to +5.01 | 41 / 1 / 6 | <0.001 |
| F − current packet | +1.22 | +0.40 to +2.03 | 24 / 13 / 11 | 0.041 |
| Hybrid − F | −1.76 | −2.92 to −0.59 | 16 / 8 / 24 | 0.268 |
| F − first packet | +2.05 | +1.18 to +2.92 | 29 / 9 / 10 | 0.003 |

Paired t intervals measure mean differences. Two-sided exact sign tests omit ties and measure directional consistency. No adjustment for multiple comparisons was made.

- **Primary decision.** D missed the required gain of at least two points with a positive lower interval endpoint against both A and scrambled. The two archives used exactly the same total input tokens. Small effects remain plausible.
- **Statistical learning.** The six-packet fit cleared the exploratory threshold against the first packet. Against the current packet alone it gained 1.22 points, below threshold. These single packets contain different tasks. The latter comparison better isolates the extra value of historical data at the final decision.
- **Model revision.** The hybrid repeated F’s direction in six blocks. Changes reduced mean accuracy by 1.76 points. The loss varied across blocks, with 16 wins and 24 losses. This result concerns one model and one revision prompt.

## Additional checks after the protocol was frozen

**Reuse versus improvement.** Directly deploying the episode-five retained rule scored 80.40%. Condition B repeated that rule's direction in 35 of 48 blocks and changed the mean by −0.22 points (95% interval −1.03 to +0.59) relative to direct deployment. The apparent benefit over starting fresh is consistent with carrying forward a previously selected method. We have no clear evidence that revision itself added value.

**Is the target reachable?** Even choosing the best of all 97 directions separately for each block after seeing its test scores reached only 84.62%. That leaves 1.93 points above F. A two-point hybrid gain was mathematically out of reach on these panels within this rule class. This hindsight bound is deliberately optimistic and cannot be deployed. The limitation applies to the hybrid comparison. The primary memory comparison had ample room.

**Next decision.** Test whether the model can guide exploration under a fixed number of distinct proposals. On separate calibration blocks, first check how much improvement is possible over random search at the proposed budget. If that margin is too small, expand the task or rule class before spending model calls. Freeze the comparison on fresh blocks. Compare guided and random directions with identical validation budgets, recording repeats, total calls and accuracy before and after selection. Defer peer interaction until we can identify a useful individual contribution.

## Reproduction

Use the [pinned environment](README.md#reproduce). The study recorded 624 local Gemma 4 E4B calls, including 240 shared history calls, 48 explanations and 336 final proposals. They used 463,682 input and 8,787 output tokens. A runner failure after 41 responses and a session interruption after 186 required resuming from the verified prefixes. Each completed response was preserved. No completed proposal was replaced or filtered. The run used one model digest and Ollama 0.22.1 throughout. All blocks were frozen before test scoring. Offline replay reconstructed the full report byte for byte. An additional check reproduced all 528 rule scores through the original sequential simulator.

```sh
uv run python experience.py --replay evidence/experience.jsonl | diff - evidence/experience.json
```

For a fresh run with the documented local server and unused output paths, use

```sh
mkdir -p runs
uv run python experience.py runs/experience-new.jsonl > runs/experience-new.json
```

Recompute the supplementary checks from the frozen proposals with the following command.

```sh
uv run python - <<'PY'
import json
from statistics import mean
from discovery import accuracy, canonical, compare, panel
from search_control import direction, masses

data = json.load(open("evidence/experience.json"))
prior = {int(b): canonical(int(b), h["history"][-1]["kept"])
         for b, h in data["trajectories"].items()}
retained = {r["block"]: r for r in data["proposals"] if r["arm"] == "retained"}
unchanged = {b: accuracy(panel(b), w) for b, w in prior.items()}
print(mean(unchanged.values()), sum(direction(w) == tuple(retained[b]["direction"])
                                    for b, w in prior.items()))
print(compare({b: r["accuracy"] for b, r in retained.items()}, unchanged))
directions = masses()
def upper(b):
    tasks = panel(b)
    return max(accuracy(tasks, (0, 0, *d)) for d in directions)
bound = mean(map(upper, prior))
print(bound, bound - data["summary"]["means"]["ranker"])
PY
```
