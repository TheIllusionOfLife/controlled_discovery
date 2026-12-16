# Did reciprocal advice reach the final experiment?

[Protocol](series26_protocol.md#independent-practice-and-exchange) · [397 calls](evidence/peers26.jsonl) · [All 576 proposal uses and results](evidence/peers26.json)

**Reciprocal advice changed the focal scientist's first question in one
of 24 blocks.** Each scientist was a separate session of Gemma 4 26B on
Ollama. They could share four retained integer weights after each round.
We measured what one scientist could do alone on new tasks after practice.
Each arm had six proposal opportunities per block. The private scientist
could use both practice packets sequentially. The paired scientists worked
in parallel and could use only the previous round's advice.

| Practice | Round 1 | Round 2 | Round 3 | Mean of 2 and 3 |
|---|---:|---:|---:|---:|
| Mutual, different problems | 80.19% | 81.49% | 82.45% | 81.97% |
| Mutual, identical problems | 80.19% | 81.10% | 81.48% | 81.29% |
| One-way, different problems | 80.19% | 81.49% | 82.49% | 81.99% |
| Sequential private practice | 81.15% | 82.39% | 82.74% | 82.57% |

| Mutual minus comparison | Rounds 2–3, points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Identical practice | +0.68 | +0.08 to +1.29 | 7 / 16 / 1 | .070 |
| Private practice | −0.60 | −1.27 to +0.08 | 2 / 16 / 6 | .289 |
| One-way advice | −0.02 | −0.06 to +0.02 | 0 / 23 / 1 | 1.000 |

The primary gate required two points over both identical and private
practice, with positive lower bounds and positive final differences.
Neither comparison met the gate. At the last checkpoint mutual was +0.98
points above identical practice (+0.07 to +1.88) and −0.28 relative to
private practice (−1.01 to +0.44). The separate final comparison with
one-way advice was −0.04 (−0.11 to +0.04). Intervals are approximate
and calculated across paired blocks. Large numbers of ties limit
interpretation. The private comparison also includes a scheduling effect.

## Following the reply

Mutual and one-way focal checkpoints were identical for all blocks in
rounds one and two. A reply can first return in round three. In three
blocks the focal scientist received a different vector. Only one yielded
a different proposal. That proposal survived development, changed the
first probe on at least one test menu and lowered mean block accuracy.
The other 23 tied. With [E4B](peers_report.md) the corresponding message,
proposal and retention counts were 10, 6 and 3. The counts describe
where a difference disappeared. They cannot establish why it disappeared.

Identical requests within a round were shared across arms. The actual
calls used 187,491 input and 5,161 output tokens. Counting each logical
use separately gives 144 proposals and 1,872 output tokens per arm.
Input totals were 68,206 mutual, 68,214 identical, 67,102 one-way and
66,526 private. There were no external participants.

## Decision on the open-world test

Keep Blueprint A as a later field test. The original hypothesis involves
independently operated scientists, richer interaction and isolated transfer.
These same-model sessions exchanged only a short rule, and the comparison
allowed a single reply to affect the outcome. This leaves the broader
hypothesis open.

The [hidden-goal intervention](adaptation_report.md) shows that informative
feedback can steer choices. The [retention results](retention26_report.md)
show how much validation alone can accomplish. A focused next test in
Blueprint B would give a peer evidence that distinguishes two competing
methods. Compare one counterexample selected in response to the learner's
current method with a replayed counterexample and equally budgeted private
practice. Keep the task facts out of the final test. Track whether the
message changes the next experiment and whether that improves unaided
prediction on fresh families. Require a gain over both controls before
expanding to external interaction.

## Replay and diagnostic

```sh
uv run python series26.py peers --replay evidence/peers26.jsonl | diff - evidence/peers26.json
uv run python - <<'PY'
import json
from discovery import canonical, choose, panel, PROBES
data = json.load(open("evidence/peers26.json"))
pairs = {}
for b, rounds in data["trajectories"].items():
    assert all(r["checkpoint"]["mutual"] == r["checkpoint"]["one_way"] for r in rounds[:2])
    pairs[int(b)] = [rounds[2]["changes"][a][0] for a in ("mutual", "one_way")]
for field in ("advice", "proposal", "kept"):
    print(field, sum(m[field] != o[field] for m, o in pairs.values()))
def changed(b, pair):
    rules = [canonical(b, p["kept"]) for p in pair]
    return any(len({choose(t.laws, PROBES, w) for w in rules}) > 1 for t in panel(b))
print("first probe", sum(changed(b, pair) for b, pair in pairs.items()))
PY
```
