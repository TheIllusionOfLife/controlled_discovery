# Separate complementary measurements from the ability to combine them

[Protocol](relay_team_protocol.md) · [Results](evidence/relay_team.json) · [Recorded calls](evidence/relay_team.jsonl)

The contingent planner chose a new field on 18/18 layouts, versus 8/18 replayed plans and 18/18 fixed allocations. Pooled expected prediction reached 100%, 86.11% and 100%. The fresh reader scored 73.61%, 62.50% and 75%. Contingency cleared the ten-point replay margin but fell short of fixed, which can also save a planning call. A separate decode of all printed field codes agreed.

In the contingent arm the reader got 17/18 positive confirmations and 0/18 pairs of distinct exclusions. Fixed allocation also gave 0/18 on the latter. Every redundant replay missed, limiting the comparison. These outcomes share prompts. Communication produced enough evidence yet a simple allocation did too. Neither establishes a live dialogue effect.

Next disconnect the team. Compare retaining the reader field with a mechanically verified record, no record and raw observations in a new sensor deployment. Include tasks where following the old rule is actively harmful.

## Reproduce

From the repository root run `uv run python relay_team.py evidence/relay_team.jsonl | diff - evidence/relay_team.json`. For new local inference use a fresh path with `uv run python relay_team.py runs/relay_team-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
