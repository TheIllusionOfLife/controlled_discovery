# Method discovery with Gemma 4 26B

[Protocol](series26_protocol.md) · [Recorded calls](evidence/discovery26.jsonl) · [Scores and paired contrasts](evidence/discovery26.json)

The verified rule predicted 79.05% correctly on the 48 original blocks.
It solved both target reversals in 33 blocks, up from [11 with E4B](discovery_report.md).
Yet even a 26B rule given no rewards solved 30. Target sensitivity alone
provides weak evidence of learning from feedback.

| Comparison with verified feedback | Control accuracy | Verified gain in points | Paired 95% interval | Sign p |
|---|---:|---:|---:|---:|
| Rewards hidden | 78.56% | +0.49 | −1.13 to +2.11 | .522 |
| Rewards rotated | 77.13% | +1.91 | +0.49 to +3.34 | .071 |
| Targets misaligned at deployment | 76.36% | +2.69 | +1.70 to +3.68 | <.001 |

The target-sensitivity check passes. The joint feedback gate fails.
Verified scores exceeded blind scores on both switches (79.92% vs 79.58%)
and balls (78.18% vs 77.54%). Neither overall feedback contrast reached
the required two points. A richer one-step planner scored 85.15%.

Compared with E4B, verified accuracy changed by +0.82 points (−0.72 to
+2.36). The verified-minus-blind effect changed by −0.27 points (−1.91
to +1.37). The controls are consistent with a strong pre-existing ranking
preference. These comparisons cannot establish a model-size effect.

## Reproduction

Use [the local server setup](README.md) with the pinned 26B model. Omit
`--replay` and give a new path for live inference. The runner hit a Metal
memory error on request 75. A stalled restart was stopped before a reply.
The successful restart preserved all 74 complete records byte for byte and
resumed with the same seed and prompt for request 75. The 144 successful
calls used 60,726 input and 1,872 output tokens. Treat timing as incidental.

```sh
uv run python series26.py discovery --replay evidence/discovery26.jsonl | diff - evidence/discovery26.json
uv run python - <<'PY'
import json
from discovery import compare
def scores(path):
    rows = json.load(open(path))["rows"]
    return {(r["block"], r["arm"]): r["accuracy"] for r in rows}
for adjust in (False, True):
    def series(data):
        return {b: data[b,"real"] - adjust * data[b,"blind"] for b in range(1200,1248)}
    result = compare(series(scores("evidence/discovery26.json")), series(scores("evidence/discovery.json")))
    print([round(result[k]*100, 3) for k in ("mean", "low", "high")])
PY
```
