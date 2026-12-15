# MLX replication of the Gemma 4 26B study

Repeat the [Ollama replication](replication_protocol.md) using the existing MLX 4-bit instruction model on the same M2 Pro. Reuse all pilot, calibration and arithmetic panels, seeds, paired blocks, evaluator, stopping rules and original follow-up criteria, including the procedure-only truncation amendment. No test-driven prompt selection. The panels are known, so this is a robustness comparison.

Keep thinking disabled. Apply the local tokenizer's chat template. Use greedy constrained JSON for choices with the original eight-token ceiling. Force the opening quote, maximize the next-token score among the permitted letters, and close with a quote and EOS. No optional whitespace. Preserve enum order for tie breaking. Free responses use 160 tokens, temperature 0.7 and the Ollama model's top-k 64 and top-p 0.95 settings. Reset the sampling seed for each call. Tokenization, quantization, sampling and grammar implementations may differ. The experimental unit is a complete block, never an individual test question.

Measure the total duration of all 1,928 successful-run calls and per-study totals. MLX measures from prompt formatting through synchronized response, with weights loaded once and fresh context per call. Measure explicit loading separately from checksum verification and imports. Compare with recorded Ollama server durations, which include server-side overhead and any in-call loading. Compare the fixed calibration prompts separately to avoid differences in generated histories. No claim about isolated engine speed or exact same-weight replication.

## Secondary speed diagnostic

After seeing early pilot latencies, add one separate pass over the fixed calibration panel. Reuse the MLX attention state for the identical instruction tokens before the menu, once per instruction. Copy that state on each call. Include prefix preparation in the first call for each instruction. No menu, answer or decision history enters the cache. Compare choice agreement and timing to the original MLX calibration. Reordering floating-point computations could affect close decisions. This extra panel is excluded from the primary 1,928 calls and all learning contrasts.

## Reproduction

The [runtime file](evidence/gemma26-mlx/runtime.json) lists package versions and SHA-256 hashes for the model, template and tokenizer. Inference used Python 3.12.11. Offline replay uses the repository Python without MLX or a GPU.

```sh
uv run python mlx_replication.py evidence/gemma26-mlx --replay | diff - evidence/gemma26-mlx/summary.json
```

For fresh inference, use a Mac with enough unified memory and an existing local snapshot at the recorded revision. The commands below create an isolated environment under the ignored runs directory. Use a new output name for each experiment. Allow inference to complete before starting the cache check.

```sh
snapshot="$HOME/.cache/huggingface/hub/models--mlx-community--gemma-4-26b-a4b-it-4bit/snapshots/8bcfa0de037c2b1bfa323a1e8d1f0132243b9e87"
uv venv --python 3.12.11 runs/mlx-env
uv pip install --python runs/mlx-env/bin/python mlx==0.31.1 mlx-metal==0.31.1 mlx-lm==0.31.2 transformers==5.5.3 tokenizers==0.22.2 huggingface-hub==1.10.1 numpy==2.4.4
HF_HUB_OFFLINE=1 uv run --offline runs/mlx-env/bin/python mlx_replication.py runs/new-mlx --snapshot "$snapshot"
HF_HUB_OFFLINE=1 uv run --offline runs/mlx-env/bin/python mlx_replication.py runs/new-mlx --cached-calibration "$snapshot"
uv run python mlx_replication.py runs/new-mlx --replay
```

Live inference and timing may vary. The replay reconstructs the scored decisions and summarizes recorded latencies. It cannot reproduce elapsed time without running the model.
