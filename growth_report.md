# The system improved, but selection explains much of the gain

**The observed improvement cleared the prespecified cumulative criterion. The extra benefit of revision did not.** This [study](growth_protocol.md) measures a fixed model plus proposal retention and an external evaluator. Every condition started from the identical first proposal in each block. Three training episodes used new practice families in counterbalanced order. All checkpoints were locked before any test scores were computed.

## Held-out prediction accuracy

| Method | Episode 1 | Episode 2 | Episode 3 |
|---|---:|---:|---:|
| Use only the latest fresh proposal | 77.34% | 78.51% | 79.02% |
| Select between incumbent and fresh proposal | 77.34% | 78.66% | 80.03% |
| Show incumbent to proposer, then select | 77.34% | 79.90% | 80.41% |

| Final revised compared with | Difference in percentage points | Approximate paired 95% interval | Wins / ties / losses |
|---|---:|---:|---:|
| Initial procedure | +3.07 | +1.31 to +4.83 | 10 / 14 / 0 |
| Final selection-only | +0.38 | −1.28 to +2.04 | 9 / 9 / 6 |
| Final reset | +1.39 | −0.10 to +2.88 | 12 / 8 / 4 |

The unit is a matched block, with 24 blocks and 16 new tasks per block. The scorer averages over all eight possible true laws. Relative to the common starting point the revised condition gained 3.39 points on switches and 2.74 on Hamming balls. Its two-sided sign test excluding ties gave p = 0.00195. Fourteen trajectories stayed flat. The final versus selection-only sign test gave p = 0.607.

Nine revised candidates displaced the incumbent in episode two and only one in episode three. Selection among fresh proposals made six and eight replacements, respectively. The evidence supports improvement over the initial snapshot under this three-episode system. Even fresh proposals improved on average. The comparison against matched selection leaves little evidence that revising a remembered strategy caused the gain. No conclusion about continued growth beyond three episodes is supported.

## Exploratory mechanism check

Shuffling candidate-to-target associations at evaluation reduced the revised trajectory from 77.34% → 80.41% to 76.46% → 77.47%. Paired switches of which probe resolved the target were handled correctly by 7 of 24 initial policies and 15 of 24 final revised policies. These are secondary diagnostics on the same policies, not an independent replication.

## Reproduction

Run from the repository root. The [setup](README.md) describes the local model. There were 120 unique calls, 53,801 input and 1,560 output tokens, with the common first proposal and the reset stream shared for matched comparisons. No paid endpoints were used.

```sh
uv run python growth.py --replay evidence/growth.jsonl | diff - evidence/growth.json
uv run python growth.py fresh-growth.jsonl > fresh-growth.json
```

To reproduce the exploratory check from the recorded methods, run the following command.

```sh
uv run python - <<'PY'
import json
from statistics import mean
from discovery import accuracy, canonical, panel, reversal
rows = json.load(open("evidence/growth.json"))["checkpoints"]
for step in (0, 2):
    rules = [(r["block"], canonical(r["block"], r["weights"])) for r in rows
             if r["arm"] == "revised" and r["step"] == step]
    print(step, mean(accuracy(panel(b), w, True) for b, w in rules),
          sum(reversal(w) for b, w in rules))
PY
```

[Transcript](evidence/growth.jsonl) · [Development decisions, trajectories and intervals](evidence/growth.json)
