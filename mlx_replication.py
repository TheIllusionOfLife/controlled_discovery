"""Local MLX inference on the frozen Gemma 4 26B panels. Replay needs no MLX."""

import argparse
import hashlib
import json
import platform
from copy import deepcopy
from importlib.metadata import version
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import calibration
import procedures
import sensitivity
from audit import audit
from replication import (
    check_truncations,
    development,
    display_effect,
    feedback_diagnostics,
    read_rows,
)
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


def instruction_prefix(tokenizer, prompt, tokens):
    template = tokenizer.apply_chat_template(
        [dict(role="user", content=prompt)],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    menu = prompt.rsplit("\n", 1)[-1]
    prefix_text = template[: template.rindex("\n" + menu) + 1]
    ids = tokenizer.encode(prefix_text, add_special_tokens=False)
    if not 0 < len(ids) < len(tokens) or tokens[: len(ids)] != ids:
        raise ValueError("prefix boundary differs")
    return tuple(ids)


def cache_stats(rows):
    seen = {}
    reused = 0
    for row in rows:
        method = row["method"]
        size = row["prefix_tokens"]
        if (
            row["built_prefix"] != (method not in seen)
            or not 0 < size < row["input_tokens"]
            or size != seen.get(method, size)
        ):
            raise ValueError("unexpected cache boundary or setup")
        if method in seen:
            reused += size
        seen[method] = size
    if set(seen) != set(calibration.METHODS):
        raise ValueError("missing prefix")
    return dict(builds=len(seen), reused_tokens=reused)


class MLX:
    version = VERSION
    formulas = False
    prefixes = None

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
        input_count = len(tokens)
        cache = None
        extra = {}
        if self.prefixes is not None:
            from mlx_lm.models.cache import make_prompt_cache

            key = instruction_prefix(self.tokenizer, prompt, tokens)
            extra = dict(prefix_tokens=len(key), built_prefix=key not in self.prefixes)
            if key not in self.prefixes:
                prefix = make_prompt_cache(self.model)
                self.model(mx.array([list(key)]), cache=prefix)
                mx.eval([c.state for c in prefix])
                self.prefixes[key] = prefix
            cache = deepcopy(self.prefixes[key])
            tokens = tokens[len(key) :]
        parts = stream_generate(
            self.model,
            self.tokenizer,
            prompt=tokens,
            prompt_cache=cache,
            max_tokens=8 if choices else 160,
            sampler=sampler,
        )
        text, usage = decode(parts, choices, self.formulas)
        mx.synchronize()
        return text, usage | dict(
            input_tokens=input_count, latency_ns=perf_counter_ns() - start, **extra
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


def timing(calls):
    totals = {}
    for field in ("input_tokens", "output_tokens", "latency_ns"):
        values = [c[field] for c in calls]
        if not values or min(values) <= 0:
            raise ValueError(f"missing or invalid {field}")
        totals[field] = sum(values)
    return dict(
        calls=len(calls), **totals, median_ns=median(c["latency_ns"] for c in calls)
    )


def compare_calibration(ollama, mlx):
    same = faster = 0
    for a, b in zip(ollama, mlx, strict=True):
        if any(a[k] != b[k] for k in ("prompt", "seed", "enum")):
            raise ValueError("calibration inputs differ")
        same += a["choice"] == b["choice"]
        faster += b["latency_ns"] < a["latency_ns"]
    return dict(pairs=len(mlx), same_choice=same, mlx_faster=faster)


def validate_run(metadata, calls):
    hashes = metadata["sha256"]
    weights = [hashes[name] for name in sorted(hashes) if name.endswith(".safetensors")]
    if (
        weights != WEIGHTS
        or "mlx-lm " + metadata["packages"]["mlx-lm"] != RUNTIME
        or metadata["load_ns"] <= 0
    ):
        raise ValueError("unrecognized MLX runtime or weights")
    for row in calls:
        if row["model_version"] != VERSION or not 0 < row["input_tokens"] < 3900:
            raise ValueError("invalid MLX request")
        if row.get("role", "choose") == "choose":
            if row["output_tokens"] != 4:
                raise ValueError("invalid constrained generation")
        elif not 0 < row["output_tokens"] <= 160:
            raise ValueError("invalid generation length")


def recordings(folder):
    return dict(
        pilot=[
            r for r in read_rows(folder / "events.jsonl") if r["event"] == "inference"
        ],
        calibration=read_rows(folder / "calibration.jsonl"),
        procedures=read_rows(folder / "procedures_capped.jsonl"),
    )


def cached_calibration(folder, snapshot):
    model = MLX(snapshot)
    if (
        model.metadata["sha256"]
        != json.loads((folder / "runtime.json").read_text())["sha256"]
    ):
        raise ValueError("changed snapshot")
    model.prefixes = {}
    calibration.run(folder / "cached.jsonl", False, version=VERSION, provider=model)


def replay(folder):
    if json.loads((folder / "config.json").read_text()) != config_for(folder):
        raise ValueError("wrong MLX panel")
    metadata = json.loads((folder / "runtime.json").read_text())
    mlx = recordings(folder)
    ollama = recordings(Path("evidence/gemma26"))
    durations = {}
    for name, run in (("ollama", ollama), ("mlx", mlx)):
        if {k: len(v) for k, v in run.items()} != {
            "pilot": 1640,
            "calibration": 192,
            "procedures": 96,
        }:
            raise ValueError("incomplete study")
        all_calls = run["pilot"] + run["calibration"] + run["procedures"]
        if name == "mlx":
            validate_run(metadata, all_calls)
        durations[name] = {k: timing(v) for k, v in run.items()}
        durations[name]["all"] = timing(all_calls)
    summary = audit(folder)
    summary["development"] = development(read_rows(folder / "events.jsonl"))
    cal = calibration.run(folder / "calibration.jsonl", True, version=VERSION)
    cal["display"] = display_effect(mlx["calibration"])
    capped = check_truncations(mlx["procedures"])
    study = procedures.study(folder / "procedures_capped.jsonl", True, version=VERSION)
    cached = calibration.run(folder / "cached.jsonl", True, version=VERSION)
    extra = read_rows(folder / "cached.jsonl")
    validate_run(metadata, extra)
    cached.update(
        cache_stats(extra),
        timing=timing(extra),
        vs_uncached=compare_calibration(mlx["calibration"], extra),
    )
    return dict(
        cached=cached,
        timing=durations,
        mlx_load_ns=metadata["load_ns"],
        matched=compare_calibration(ollama["calibration"], mlx["calibration"]),
        pilot=summary,
        calibration=cal,
        truncated_rules=capped,
        procedures=study,
        sensitivity=sensitivity.analyze(study),
        feedback=feedback_diagnostics(study["trajectories"]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--snapshot", type=Path)
    mode.add_argument("--cached-calibration", type=Path)
    mode.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.replay:
        print(json.dumps(replay(args.folder), indent=2))
    elif args.cached_calibration:
        cached_calibration(args.folder, args.cached_calibration)
    else:
        collect(args.folder, args.snapshot)
