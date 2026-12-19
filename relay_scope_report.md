# Compare printed applicability limits with filtering obsolete records

[Protocol](relay_scope_protocol.md) · [Results](evidence/relay_scope.json) · [Recorded calls](evidence/relay_scope.jsonl)

Every policy selected the right sensor on 18/18 compatible cases. After replacement, a neutral note gave 9/18, the warning 11/18, and filtering 18/18. Forced reuse necessarily scored zero. The warning missed both its gain and absolute gates. Five of its seven errors selected the obsolete sensor. Two selected something else. Three rotated codebooks from the previous pilot could not capture this whole grid, and the wording also changed.

The filter passes only by acting on an externally supplied compatibility flag. In this synthetic deployment a program can already read the replacement answer. This does not establish autonomous recognition of scope. Hold the device family stable next and test a separate failure mode of repositories. After full turnover, does a chain preserve more by transmitting a conclusion, raw records or mechanically checked constraints?

## Reproduce

From the repository root run `uv run python relay_scope.py evidence/relay_scope.jsonl | diff - evidence/relay_scope.json`. For new local inference use a fresh path with `uv run python relay_scope.py runs/relay_scope-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
