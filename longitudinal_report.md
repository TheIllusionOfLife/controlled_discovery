# Six episodes of experiment selection

[Protocol](longitudinal_protocol.md) · [Recorded model responses](evidence/longitudinal.jsonl) · [Checkpoint scores and paired differences](evidence/longitudinal.json) · [Exact search control](evidence/search_control.json)

The [earlier three-episode study](growth_report.md) found a 3.07 percentage point gain over the starting method. A control that simply selected among fresh proposals finished within 0.38 points of the revised system. This study tests whether the early result replicates on new blocks, whether gains continue through episode six, and how much improvement a verifier can produce from random proposals.

## Design

The model proposes a rule for choosing experiments. An external evaluator decides whether the new rule beats the retained one on separate development problems. The four conditions share a first proposal and use the same problems within each block.

- **Revised** sees the retained weights when proposing the next method. The evaluator chooses between old and new.
- **Selected** competes against the previous method using a fresh proposal made without access to it.
- **Fresh** uses that same fresh proposal without a development decision.
- **Random** competes under the same development rule using four independent random integers after episode one.

On episodes four to six, the same three practice families recur in the same order with new tasks. The model has no access to held-out switch or Hamming-ball tasks. During evaluation a frozen method selects two adaptive probes and a fixed decoder predicts eight target bits. The score integrates over all eight possible true laws. All checkpoints use the same test panel within block. The independent unit is the block. There are 48 blocks and 16 held-out tasks per block.

## Why an exact random comparison is possible

This additional check was designed after the run started. It does not change the primary comparisons. The four readings count pairs of candidate laws. For a particular decision, let `c0,c1,c2,c3` be those counts in canonical order. The sums `c0+c2` and `c1+c3` depend only on which laws agree about the targets. They are constant across the available probes. With weights `a,b,c,d`, ranking by the original score therefore gives the same ordering as ranking by

```text
(c − a) × c2 + (d − b) × c3
```

Rescaling both differences by the same positive factor also preserves the ordering. The 2,401 legal weight vectors reduce to **97 directions**, including the always-tied rule. Particular tasks may distinguish even fewer. Uniform weight sampling does not give each direction equal probability.

For each block the calculation starts at its observed first rule. At every subsequent episode it counts how many possible random draws promote each rule, preserving the incumbent on ties. It propagates these integer counts through all five decisions, then computes average test accuracy using the final distribution. This covers every possible sequence of random proposals, conditional on the particular tasks and starting method. The calculation never chooses a rule based on test performance. The exact comparison removes random-draw noise but adds no independent learning trajectories.

## Reproduction

From the repository root, with [the pinned Python runtime](README.md), replay the recorded calls and recompute the random search expectation.

```sh
uv run python longitudinal.py --replay evidence/longitudinal.jsonl | diff - evidence/longitudinal.json
uv run python search_control.py | diff - evidence/search_control.json
```

For fresh inference, start the documented local Ollama server and run the following with unused output paths.

```sh
mkdir -p runs
uv run python longitudinal.py runs/longitudinal.jsonl > runs/longitudinal.json
```
