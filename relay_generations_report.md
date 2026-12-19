# Trace claims and verified evidence across three generations of researchers

[Protocol](relay_generations_protocol.md) · [Results](evidence/relay_generations.json) · [Recorded calls](evidence/relay_generations.jsonl)

Final field hits across the 18 orders and truths were 6 without inheritance, 10 with the previous claim, 16 with raw observations and 18 with a checked archive. Checked therefore gained eight over claims and twelve over reset, passing the screen. Across 36 transitions per arm, claim chains repeated a wrong field 14 times versus one for raw and zero for checked or reset. Reset also missed all twelve negative final readings, so low repetition alone can be misleading. A separate decode of stored calls confirmed the field choices.

Logical input plus output tokens were 4050, 4194, 4140 and 4218 respectively. Reusing requests gave 105 physical calls. All arms receive the same fixed sequence of distinct checks. By the last generation the external constraint solver can already identify the unique field. Raw records come within two hits. This is bounded evidence retention, with no new method invented.

Next remove guaranteed diversity. Compare early and distributed sharing of the same two records while letting new researchers choose a measurement. Include an independent plan and track duplicates separately from final accuracy.

## Reproduce

From the repository root run `uv run python relay_generations.py evidence/relay_generations.jsonl | diff - evidence/relay_generations.json`. For new local inference use a fresh path with `uv run python relay_generations.py runs/relay_generations-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
