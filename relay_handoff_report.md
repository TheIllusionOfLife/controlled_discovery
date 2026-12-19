# Test disconnected reuse and interference from a correct team record

[Protocol](relay_handoff_protocol.md) · [Results](evidence/relay_handoff.json) · [Recorded calls](evidence/relay_handoff.jsonl)

On compatible instruments, verified records gave 36/36 correct sensor choices, reader fields 17, raw reports 21 and no record zero. All 36 bare cells used an invalid None response shared across three prompts. Random sensor choice would achieve 66.67% expected bit accuracy instead of the 50% invalid fallback. The verified versus reader bit gain of 26.39 points clears the first gate.

With replacements, verified records gave 30/36, reader fields 32 and bare or raw 36. In all six verified misses, the answer matched the obsolete sensor. The 8.33 point bit loss against bare exceeds the five-point allowance. A separate count from printed labels agreed. The 288 cells share 111 calls. Certificates supply the answer explicitly. The verifier and nature of the task limit generalization.

Next test a restriction printed on each record against externally filtering it by device scope. Use fresh label permutations and a control with the same record length. Keep forced use as a diagnostic.

## Reproduce

From the repository root run `uv run python relay_handoff.py evidence/relay_handoff.jsonl | diff - evidence/relay_handoff.json`. For new local inference use a fresh path with `uv run python relay_handoff.py runs/relay_handoff-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
