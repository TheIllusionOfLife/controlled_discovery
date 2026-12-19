# Count inherited sensor errors after charging for the sender

[Protocol](relay_sender_protocol.md) · [Results](evidence/relay_sender.json) · [Recorded calls](evidence/relay_sender.jsonl)

With a real first decision, 26B chose the true field just 2/18 times. Claim-only recipients reproduced all 18 choices, inheriting 16 mistakes. Access to the original evidence repaired nine errors and lost one correct answer (10/18). Expected prediction for claim alone was 55.56% against 77.78% for review, a −22.22 point difference (descriptive paired interval −36.11 to −8.33). Including the shared first pass, both use 36 calls, costing 3132 and 3492 total tokens respectively.

The positive oracle result in #52 does not survive this sender. Review could also be benefiting from re-encoding or a fresh look. The very weak first pass offers unusually many repair opportunities. A new wrong field is still an error even when it no longer matches the sender. These same-model roles convey no independent experience.

Next compare a targeted check of the claim with a blind calibration at equal cost. Include correct as well as incorrect advice by design to measure damage as well as repair.

## Reproduce

From the repository root run `uv run python relay_sender.py evidence/relay_sender.jsonl | diff - evidence/relay_sender.json`. For new local inference use a fresh path with `uv run python relay_sender.py runs/relay_sender-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
