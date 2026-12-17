# Six episodes of experiment selection

[Protocol](longitudinal_protocol.md) · [Recorded model responses](evidence/longitudinal.jsonl) · [Checkpoint scores and paired differences](evidence/longitudinal.json) · [Exact search control](evidence/search_control.json)

The [earlier three-episode study](growth_report.md) found a 3.07 percentage point gain over the starting method. A control that simply selected among fresh proposals finished within 0.38 points of the revised system. This study tests whether the early result replicates on new blocks, whether gains continue through episode six, and how much improvement a verifier can produce from random proposals.

## Results

**The revised system improved slowly. Selecting random proposals under the same validation rule performed better.** All arms share the same first model proposal in each block. The table gives held-out accuracy in percent.

| Method | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Fresh proposal alone | 78.46 | 77.33 | 78.26 | 78.20 | 77.97 | 77.73 |
| Select fresh proposals | 78.46 | 78.98 | 79.67 | 80.21 | 80.20 | 80.22 |
| Revise and select | 78.46 | 78.97 | 79.39 | 79.82 | 80.17 | 80.32 |
| Select sampled random proposals | 78.46 | 79.20 | 80.17 | 80.88 | 81.61 | 81.97 |
| Exact expectation for random proposals¹ | 78.46 | 79.44 | 80.22 | 80.85 | 81.32 | 81.70 |

¹ Additional sensitivity analysis conditional on the first method and validation tasks.

| Comparison | Mean difference, percentage points | Approximate paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Revised, episode 6 minus 3 (primary) | +0.93 | +0.29 to +1.58 | 10 / 37 / 1 | 0.012 |
| Revised, episode 3 minus 1 (replication) | +0.92 | +0.14 to +1.71 | 11 / 32 / 5 | 0.210 |
| Revised, episode 6 minus 1 | +1.86 | +1.01 to +2.71 | 21 / 22 / 5 | 0.002 |
| Final revised minus selected | +0.10 | −0.76 to +0.95 | 11 / 25 / 12 | 1.000 |
| Final revised minus sampled random | −1.65 | −2.62 to −0.69 | 11 / 12 / 25 | 0.029 |
| Final revised minus fresh | +2.59 | +1.53 to +3.64 | 30 / 10 / 8 | <0.001 |

**Neither the early nor late gain met the two-point criterion.** From episode three to six the gain was 1.03 points on switches and 0.83 on Hamming balls. Thirty-seven of 48 blocks showed no change over this period. The earlier three-episode result should be treated as provisional. The new study used the same task families and fresh instances. All intervals are paired t intervals. Sign tests use only non-ties and measure consistency of direction rather than magnitude. No multiplicity adjustment was made.

### What changed in the proposals?

Before selection, proposals made with access to the incumbent scored 1.21 points higher on average than fresh proposals over episodes four through six (95% interval +0.37 to +2.06). Copying a good incumbent can improve this metric without adding a useful new candidate. The revised model repeated its incumbent's exact weights on 155 of 240 opportunities. Including algebraically equivalent proposals raises the count to 163. The corresponding counts for fresh proposals were 71 and 89.

| Method | Mean distinct ranking directions in six proposals | Replacements across episodes 2–6 |
|---|---:|---:|
| Revised | 2.35 | 28/240 |
| Selected | 2.94 | 38/240 |
| Sampled random | 5.42 | 51/240 |

Random search exposed the verifier to more alternatives. This is a plausible explanation for its advantage. The experiment did not randomize diversity independently of the proposal source. The analyst's fixed rule that penalizes unresolved target disagreements reached 82.93% on these panels. These results concern a small engineered search space and an external scorer, with no claim about general intelligence or the effect of peer interaction.

**Next discriminating experiment.** Give each arm the same number of behaviorally distinct proposals. Compare model-generated alternatives with random directions under the same validation budget and record the extra generation cost. Measure unseen-task accuracy before selection as well as the final score. This tests whether the model contributes useful search guidance once repetition is controlled.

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

The final revised result was 1.38 percentage points below the exact random expectation (approximate paired 95% interval −2.09 to −0.68). The sampled random arm was 0.27 points above the expectation (−0.40 to +0.94). This comparison supports the same qualitative conclusion as the prespecified random arm.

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

The 528 local model calls used 237,344 input and 6,864 output tokens with no paid API. The same fresh proposal feeds two controls. All 1,440 checkpoint and proposal scores were also checked against the original sequential decoder.

To reproduce the supplementary repetition counts, use the following check.

```sh
uv run python - <<'PY'
import json
from discovery import canonical
from search_control import direction
data = json.load(open("evidence/longitudinal.json"))
for arm in ("revised", "selected", "random"):
    pairs = [(canonical(int(b), h[i-1][arm]["kept"]), canonical(int(b), h[i][arm]["proposal"]))
             for b, h in data["trajectories"].items() for i in range(1, 6)]
    print(arm, sum(a == b for a, b in pairs), sum(direction(a) == direction(b) for a, b in pairs))
PY
```
