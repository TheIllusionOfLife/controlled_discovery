"""Local MLX inference on the frozen Gemma 4 26B panels. Replay needs no MLX."""

import argparse
import hashlib
import json
import platform
from importlib.metadata import version
from pathlib import Path
from time import perf_counter_ns

import calibration
import procedures
from benchmark import digest
from pilot import Experiment, Ledger, analyze

MODEL = "mlx-community/gemma-4-26b-a4b-it-4bit"
VERSION = "8bcfa0de037c2b1bfa323a1e8d1f0132243b9e87"
RUNTIME = "mlx-lm 0.31.2"
WEIGHTS = [
    "6a6cba167e5c630a69b527b2b095c0da623507511e43c05a57c5527d9b66fa0d",
    "922461e4da8c9e3ae2dc5e4f0ccedf5a0259f1e81d3ebda20b3af39e28118f33",
    "2e92af87837744c385101b71883b4af898be7a6ce03e5babca475899a8268347",
]


def enum_steps(choices, encode, eos):
    """Verify the tokenizer can encode all allowed letters as single tokens."""
    (quote,) = encode('"')
    ids = []
    for letter in choices:
        (token,) = encode(letter)
        if encode(json.dumps(letter)) != [quote, token, quote]:
            raise ValueError("unexpected JSON tokenization")
        ids.append(token)
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("empty or ambiguous choice set")
    return (quote,), tuple(ids), (quote,), (eos,)


def decode(stream, choices, formulas):
    text = ""
    for part in stream:
        text += part.text
    count = part.generation_tokens
    usage = dict(output_tokens=count)
    if part.finish_reason != "stop":
        if formulas and not choices and part.finish_reason == "length" and count == 160:
            return "", usage | dict(truncated_response=text)
        raise ValueError("incomplete generation")
    if choices:
        choice = json.loads(text)
        if count != 4 or choice not in list(choices):
            raise ValueError("invalid choice")
        return choice, usage
    return text, usage


def constrained_sampler(mx, tokenizer, choices):
    steps = enum_steps(
        choices,
        lambda s: tokenizer.encode(s, add_special_tokens=False),
        tokenizer.eos_token_id,
    )
    steps = [mx.array(ids, dtype=mx.uint32) for ids in steps]
    position = 0

    def sample(scores):
        nonlocal position
        # mlx-lm also schedules one speculative next token after EOS.
        index = min(position, 3)
        position += 1
        allowed = steps[index]
        if index != 1:
            return allowed
        return allowed[mx.argmax(scores[:, allowed], axis=-1)]

    return sample


class MLX:
    version = VERSION
    formulas = False

    def __init__(self, snapshot):
        import mlx.core as mx
        from mlx_lm import load

        if snapshot.name != VERSION or "mlx-lm " + version("mlx-lm") != RUNTIME:
            raise ValueError("unexpected snapshot or runtime")
        hashes = {}
        for path in sorted(snapshot.iterdir()):
            if path.suffix in {".json", ".jinja", ".safetensors"}:
                with path.open("rb") as stream:
                    hashes[path.name] = hashlib.file_digest(
                        stream, "sha256"
                    ).hexdigest()
        if [
            h for name, h in hashes.items() if name.endswith(".safetensors")
        ] != WEIGHTS:
            raise ValueError("weight mismatch")
        packages = {
            name: version(name)
            for name in (
                "mlx",
                "mlx-lm",
                "mlx-metal",
                "transformers",
                "tokenizers",
                "huggingface-hub",
                "numpy",
            )
        }
        start = perf_counter_ns()
        self.model, self.tokenizer = load(str(snapshot))
        mx.eval(self.model.parameters())
        mx.synchronize()
        self.metadata = dict(
            load_ns=perf_counter_ns() - start,
            sha256=hashes,
            packages=packages,
            python=platform.python_version(),
            chip=mx.device_info()["device_name"],
        )

    def call(self, prompt, seed, choices):
        import mlx.core as mx
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler

        start = perf_counter_ns()
        mx.random.seed(seed)
        tokens = self.tokenizer.apply_chat_template(
            [dict(role="user", content=prompt)],
            tokenize=True,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        if len(tokens) >= 3900:
            raise ValueError("prompt over budget")
        sampler = (
            constrained_sampler(mx, self.tokenizer, choices)
            if choices
            else make_sampler(temp=0.7, top_k=64, top_p=0.95)
        )
        parts = stream_generate(
            self.model,
            self.tokenizer,
            prompt=tokens,
            max_tokens=8 if choices else 160,
            sampler=sampler,
        )
        text, usage = decode(parts, choices, self.formulas)
        mx.synchronize()
        return text, usage | dict(
            input_tokens=len(tokens), latency_ns=perf_counter_ns() - start
        )


def config_for(folder):
    original = json.loads(Path("evidence/v1/config.json").read_text())
    for file, expected in original["code"].items():
        if digest(Path(file).read_text()) != expected:
            raise ValueError(f"version mismatch: {file}")
    return original | dict(
        run_id=folder.name, model=MODEL, model_version=VERSION, runtime=RUNTIME
    )


def collect(folder, snapshot):
    config = config_for(folder)
    if folder.exists():
        raise FileExistsError(folder)
    provider = MLX(snapshot)
    print("Model loaded", provider.metadata["load_ns"] / 1e9, flush=True)
    with Ledger(folder, config) as log:
        (folder / "runtime.json").write_text(
            json.dumps(provider.metadata, indent=2) + "\n"
        )
        experiment = Experiment(provider, log)
        results = []
        for block in range(config["first"], config["first"] + config["blocks"]):
            results.extend(experiment.block(block, config["tasks"]))
            print(f"Block {block} complete", flush=True)
        (folder / "results.json").write_text(
            json.dumps(dict(trajectories=results, analysis=analyze(results)), indent=2)
            + "\n"
        )
    calibration.run(
        folder / "calibration.jsonl", False, version=VERSION, provider=provider
    )
    print("Calibration complete", flush=True)
    provider.formulas = True
    procedures.collect(
        folder / "procedures_capped.jsonl", False, version=VERSION, provider=provider
    )
    print("Procedure induction complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args()
    collect(args.folder, args.snapshot)
