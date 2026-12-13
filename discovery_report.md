# Can a scientist infer which experiment to run?

This [exploratory protocol](discovery_protocol.md) follows the failed direct-choice calibration. The local model writes a ranking rule without seeing a test problem. The interpreter supplies an informative representation and applies the rule. A successful outcome here would establish limited procedure induction within that representation.

## How to interpret the controls

Each possible probe has four readings. Across targets and pairs of candidate laws, they count agreements and disagreements on both probe and target. One useful strategy is to penalize pairs that predict the same probe outcome but different target outcomes. Even after a probe, such pairs leave an unresolved prediction. The feature names and strategy are hidden from the learner. Only a permuted set of numbers and the scores of practice probes appear in the model input.

The no-reward arm tests what the model can do with those numbers alone. Scrambling the rewards keeps their distribution but breaks their link to the probe. A further intervention shuffles the link between candidate laws and target predictions at test, while the evaluator scores the true system. In a separate diagnostic, the same two probes both divide eight candidates equally. The target switches from one probe to the other. A policy must pick correctly in both presentations.

The greedy planner sees the full candidate predictions, so it has more information than the model. An additional analyst-specified linear rule checks how much can be achieved using only the four readings available to the learner. This check was added after inference started, never enters a prompt and does not change the decision criteria.

## Reproduction

Run in the repository root. Fresh inference requires the [local model setup](README.md). The transcript records the exact prompts, seeds, model digest, responses and usage. The JSON summary stores rules in canonical order so they can be compared after undoing the block permutations.

```sh
uv run python discovery.py --replay evidence/discovery.jsonl | diff - evidence/discovery.json
uv run python -c 'from discovery import reference_check; print(reference_check(range(1200, 1248)))'
uv run python discovery.py fresh-discovery.jsonl > fresh-discovery.json
```

[Recorded decisions](evidence/discovery.jsonl) · [Scores and paired differences](evidence/discovery.json)

## Result • no reliable method discovery

The 48 paired blocks produced 144 valid responses with 60,150 input and 1,872 output tokens. All calls used local weights. Scores below are percentages of correct target bits, averaging over every possible true law in each environment. The 768 environments are repeated measurements of 48 paired learning trajectories.

| Method | Overall | Switch | Hamming ball | Both target swaps correct |
|---|---:|---:|---:|---:|
| Verified outcomes | 78.23% | 78.96% | 77.49% | 11/48 |
| No outcomes | 77.47% | 78.13% | 76.81% | 8/48 |
| Scrambled outcomes | 77.51% | 78.18% | 76.84% | 6/48 |
| Verified, then mismatched targets | 77.56% | 78.25% | 76.86% | — |
| First available | 77.89% | 78.57% | 77.21% | 0/48 |
| Balanced split | 76.42% | 77.55% | 75.29% | 0/48 |
| Greedy target planner | 85.15% | 86.42% | 83.88% | 48/48 |

The mean gain from verification was **0.76 percentage points** against missing feedback (approximate paired 95% interval −0.27 to +1.79) and **0.72 points** against scrambled feedback (−0.12 to +1.56). Neither reached the prespecified two-point criterion. Correct candidate-to-target alignment was worth 0.67 points (−0.11 to +1.45). Only 11 policies followed both diagnostic target changes, below the required 24.

The separate linear capacity check reached **82.84%** with intact target associations and 77.67% when those associations were scrambled. Thus a useful method was expressible. In contrast, 25 of 48 policies with real rewards assigned all four readings the same weight. Since the readings sum to a constant within each decision, these policies always tied. Constrained output eliminated invalid syntax but left this behavioral failure visible. The next experiment separates iterative revision from selecting among independent proposals.
