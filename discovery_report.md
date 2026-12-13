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
