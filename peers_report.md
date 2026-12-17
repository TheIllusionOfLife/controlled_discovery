# Does a separately developing peer accelerate learning?

[Protocol](peers_protocol.md) · [Recorded local decisions](evidence/peers.jsonl) · [Policy histories and paired results](evidence/peers.json)

Each block has three practice rounds. Two scientists are separate sessions of the same local model. They share the meaning of the four sensor readings. Their only memory is the retained four-weight method. Advice is the other scientist's method at the end of the preceding round. The model can ignore it. A strict development check decides which proposal survives. All snapshots precede evaluation on the same 16 new tasks per block. A single method is tested without access to its peer or practice records.

### What each comparison identifies

| Relative to mutual exchange on different problems | What changes |
|---|---|
| Matched histories | Both scientists practice on identical problems and validate on the same examples. This tests whether nonredundant experience is useful. |
| One-way advice | The peer gets no advice back. Its response can first affect the focal scientist in round three. |
| Sequential private practice | One scientist gets both sets of evidence, with two successive development decisions. This tests the opportunity cost of splitting work between learners. |

The primary measure averages round two and round three accuracy. All conditions have received the same number of proposal opportunities at each comparison point. The private learner can immediately use the first update in a round to make the second. The two social learners operate in parallel and only see preceding-round methods. The experiment tests this scheduling choice as part of the private versus social comparison. A three-round schedule permits only one opportunity for a reciprocal reply to affect the focal learner.

## Reproduction

Run the replay command from the repository root. The second command requires the [local model setup](README.md) and a fresh path. The replay reconstructs matching requests, both scientists' development gates and all frozen checkpoints.

```sh
uv run python peers.py --replay evidence/peers.jsonl | diff - evidence/peers.json
uv run python peers.py fresh-peers.jsonl > fresh-peers.json
```

The following diagnostic follows the return message through the last round. It compares mutual exchange with one-way advice within the same block, using the same initial data and seeds. A difference in weights can still lead to the same chosen experiments.

```sh
uv run python - <<'PY'
import json
study = json.load(open("evidence/peers.json"))
for key in ("advice", "proposal", "kept"):
    pairs = [rounds[2]["changes"] for rounds in study["trajectories"].values()]
    print(key, sum(r["mutual"][0][key] != r["one_way"][0][key] for r in pairs))
PY
```

## Result • no measurable acceleration from mutual exchange

All numbers below are percentages of target bits predicted correctly. Curves average 24 paired blocks. The final two columns separate the last round by held-out family.

| Method | Round 1 | Round 2 | Round 3 | Final switch | Final Hamming ball |
|---|---:|---:|---:|---:|---:|
| Mutual, different practice | 77.75 | 78.43 | 80.05 | 81.12 | 78.99 |
| Mutual, matching practice | 77.75 | 78.74 | 79.48 | 80.49 | 78.47 |
| One-way advice | 77.75 | 78.43 | 79.94 | 80.84 | 79.04 |
| Sequential private practice | 78.65 | 79.85 | 80.21 | 81.32 | 79.10 |

| Mutual minus comparison | Rounds 2–3, points | Approximate paired 95% interval | Final difference, points | Final 95% interval |
|---|---:|---:|---:|---:|
| Matched histories | +0.13 | −0.80 to +1.05 | +0.57 | −0.53 to +1.67 |
| Private practice | −0.79 | −1.82 to +0.23 | −0.15 | −1.53 to +1.22 |
| One-way advice | +0.06 | −0.28 to +0.40 | +0.11 | −0.57 to +0.80 |

The primary criterion required a two-point advantage over both matched histories and private practice, positive lower interval endpoints and positive final differences. The study met neither that criterion nor the separate threshold for reciprocal communication. The private learner had 8 wins against mutual, 13 ties and 3 losses on the primary average. The exact two-sided sign test dropping ties gave p = 0.227. These data do not establish equivalence.

### Where the reply mattered

In round three, changing the peer from a one-way adviser to a reciprocal partner changed the message the focal learner received in **10 of 24** blocks. The focal learner then wrote a different proposal in **6**, and the development check retained a different rule in **3**. Accuracy improved in two blocks and fell in one. The other 21 tied. These post-hoc counts describe how frequently the intervention reached the measured behavior. They do not independently identify why a proposal failed.

### Scope and cost

All four conditions used 144 logical proposals each. Reusing identical seeded requests within a round reduced 576 logical proposals to 412 local calls. The logs contain 192,844 input and 5,356 output tokens. Counting shared calls in each arm gives 67,630 input tokens for mutual, 67,638 for matched, 66,526 for one-way and 65,950 for private. Each arm used 1,872 logical output tokens. No paid API calls or outside participants were involved.

The bounded message is a four-integer policy. Both agents share model weights and a representation. The evidence is specific to this communication channel, these tasks, and a single opportunity for a reply to affect the learner. It cannot settle whether independently operated scientists, heterogeneous models or richer dialogue would help.
