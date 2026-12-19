# Calibrate sensor choice across two Gemma models and response formats

[Protocol](relay_protocol.md) · [Results](evidence/relay.json) · [Recorded calls](evidence/relay.jsonl)

None of the four interfaces passed 15/18 with the rule supplied. Free text gave E4B 10 and 26B 14 correct selections. JSON gave 8 and 14. All 72 answers parsed. Recounting extrema from printed tables agreed. These are the same panels across conditions, so the small differences cannot rank architectures generally.

A known rule should reliably choose the informative measurement before asking if advice helps. Next, hold the measurements fixed and expose the extrema by name. Keep an unaided transfer reference on fresh panels to check whether ranking support alone solves the task. Report the support explicitly as computation provided by the experimenter.

## Reproduce

From the repository root run `uv run python relay.py evidence/relay.jsonl | diff - evidence/relay.json`. For new local inference use a fresh path with `uv run python relay.py runs/relay-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
