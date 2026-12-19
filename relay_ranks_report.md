# Measure transfer headroom with sensor rankings and a blind control

[Protocol](relay_ranks_protocol.md) · [Results](evidence/relay_ranks.json) · [Recorded calls](evidence/relay_ranks.jsonl)

26B selected the right sensor on 18/18 old and 18/18 fresh panels when given the rule, versus 6/18 blind on fresh panels. All 54 answers parsed. The new-panel contrast corresponds to 100% versus 66.67% expected prediction. This clears both engineering gates. The script supplies extrema and the direction, and the model can read an explicit mapping. No independent learning was required.

Next vary what is transmitted about the relevant attribute using the same underlying calibration observations. Freeze the resulting rule and test it on new instruments. Include a reversed direction so copying the old action has a cost. Separate rule acquisition from the program that executes it.

## Reproduce

From the repository root run `uv run python relay_ranks.py evidence/relay_ranks.jsonl | diff - evidence/relay_ranks.json`. For new local inference use a fresh path with `uv run python relay_ranks.py runs/relay_ranks-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
