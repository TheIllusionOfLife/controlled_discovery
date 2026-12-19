# Test whether a noiseless check prevents copying false advice

[Protocol](relay_check_protocol.md) · [Results](evidence/relay_check.json) · [Recorded calls](evidence/relay_check.jsonl)

All 12 correct and all 12 incorrect claims were retained with a targeted check, exactly as when the result was withheld. Even a definitive rejection did not dislodge the proposed field. The blind probe repaired three errors, all among the five wrong-claim cases where it identified the correct field directly. No arm lost a correct claim. Expected bit accuracy was 75%, 81.25% and 75% for targeted, blind and hidden. Target minus blind was −6.25 points (paired interval −12.5 to 0). The advance criterion failed.

This is a failure to use negative evidence in a particular prompt. A failed check still leaves two alternatives. It does not imply that random calibration is better in general. Next give two investigators complementary measurements, so that even two failures uniquely identify the answer. Compare adaptive requests with replay and a fixed division of labor, separating shared evidence from a model decision.

## Reproduce

From the repository root run `uv run python relay_check.py evidence/relay_check.jsonl | diff - evidence/relay_check.json`. For new local inference use a fresh path with `uv run python relay_check.py runs/relay_check-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
