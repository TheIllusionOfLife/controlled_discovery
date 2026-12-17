"""Paired Gemma 4 26B replication with the frozen v1 experiment."""

import argparse
import gzip
import json
from pathlib import Path
from statistics import mean

import calibration
import procedures
import sensitivity
from audit import audit, paired_changes
from benchmark import digest
from pilot import Experiment, Ledger, Ollama, analyze

VERSION = "5571076f3d70050487b26b341705799e0ab29b808164f90d20d4cf84f699d251"
MODEL = "gemma4:26b"
RUNTIME = "0.22.1"


class ReplicationModel(Ollama):
    def __init__(self, exceptions):
        super().__init__(18473, MODEL)
        if (self.version, self.runtime) != (VERSION, RUNTIME):
            raise ValueError("unexpected model or runtime")
        self.exceptions = exceptions
        self.calls = 0

    def request(self, path, data=None):
        result = super().request(path, data)
        if path != "chat":
            return result
        self.calls += 1
        if "format" in data and result["done_reason"] == "length":
            if not result["done"] or result["eval_count"] != 8:
                raise RuntimeError("unexpected choice termination")
            content = result["message"]["content"]
            if json.loads(content) not in data["format"]["enum"]:
                raise ValueError("invalid choice")
            print(
                json.dumps(dict(call=self.calls, content=content)),
                file=self.exceptions,
                flush=True,
            )
            # The original client still enforces the prompt cap and parses JSON.
            return result | dict(done_reason="stop")
        return result


class FormulaModel(ReplicationModel):
    """Preserve budget failures for scoring by the invalid-rule fallback."""

    def __init__(self):
        super().__init__(None)

    def request(self, path, data=None):
        result = super().request(path, data)
        if (
            path == "chat"
            and result["done_reason"] == "length"
            and result["done"]
            and result["eval_count"] == 160
        ):
            self.truncated = result["message"]["content"]
            return result | dict(done_reason="stop")
        return result

    def call(self, prompt, seed, choices):
        self.truncated = None
        text, usage = super().call(prompt, seed, choices)
        if self.truncated is not None:
            return "", usage | dict(truncated_response=self.truncated)
        return text, usage


def check_truncations(rows):
    truncated = [r for r in rows if "truncated_response" in r]
    for row in truncated:
        if (
            row["role"] != "rule"
            or row["output_tokens"] != 160
            or row["response"] != ""
        ):
            raise ValueError("invalid formula budget record")
    return len(truncated)


def pilot(folder):
    original = json.loads(Path("evidence/v1/config.json").read_text())
    for file, expected in original["code"].items():
        if digest(Path(file).read_text()) != expected:
            raise ValueError(f"version mismatch: {file}")
    config = original | dict(run_id=folder.name, model=MODEL, model_version=VERSION)
    with (
        Ledger(folder, config) as log,
        (folder / "length.jsonl").open("x") as exceptions,
    ):
        model = ReplicationModel(exceptions)
        experiment = Experiment(model, log)
        results = []
        for block in range(config["first"], config["first"] + config["blocks"]):
            results.extend(experiment.block(block, config["tasks"]))
            print(f"Block {block} complete", flush=True)
        report = dict(trajectories=results, analysis=analyze(results))
        (folder / "results.json").write_text(json.dumps(report, indent=2) + "\n")


def verify_lengths(calls, rows):
    previous = 0
    for row in rows:
        i = row["call"]
        if not previous < i <= len(calls):
            raise ValueError("invalid length exception index")
        call = calls[i - 1]
        choice = call.get("choice") if "choice" in call else call.get("response")
        if (
            call.get("role", "choose") != "choose"
            or call["output_tokens"] != 8
            or json.loads(row["content"]) != choice
        ):
            raise ValueError("length exception differs from recorded choice")
        previous = i
    return len(rows)


def read_rows(path):
    with path.open() if path.exists() else gzip.open(str(path) + ".gz", "rt") as stream:
        return [json.loads(line) for line in stream]


def development(rows):
    """Compare two-probe sequences before deciding whether to keep a proposal."""
    traces = {"candidate": {}, "incumbent": {}}
    for row in rows:
        if row["event"] == "commit" and row["stage"] == "development":
            key = tuple(row[k] for k in ("seed", "condition", "episode", "task_id"))
            trace = traces[row["purpose"]]
            trace[key] = trace.get(key, "") + row["probe"]
    if any(len(pair) != 2 for arm in traces.values() for pair in arm.values()):
        raise ValueError("incomplete development trial")
    return paired_changes(traces["incumbent"], traces["candidate"])


def display_effect(rows):
    # Layout masks 2 and 4 swap the display and schema independently.
    choices = {(r["block"], r["method"], r["layout"]): r["choice"] for r in rows}

    def switches(mask):
        return sum(
            choice != choices[block, method, layout ^ mask]
            for (block, method, layout), choice in choices.items()
            if not layout & mask
        )

    return dict(
        first_displayed=sum(c["choice"] == c["display"][0] for c in rows),
        switched=switches(2),
        schema_switched=switches(4),
        pairs=len(choices) // 2,
    )


def followups(folder, replay):
    path = folder / "calibration.jsonl"
    formulas = folder / "procedures_capped.jsonl"
    lengths = folder / "calibration_length.jsonl"
    if not replay:
        with lengths.open("x") as exceptions:
            model = ReplicationModel(exceptions)
            calibration.run(path, False, version=VERSION, provider=model)
            print("Calibration complete", flush=True)
        procedures.collect(formulas, False, version=VERSION, provider=FormulaModel())
        print("Procedure induction complete", flush=True)
    cal = calibration.run(path, True, version=VERSION)
    calls = read_rows(path)
    cal["display"] = display_effect(calls)
    cal["length_exceptions"] = verify_lengths(calls, read_rows(lengths))
    return dict(
        calibration=cal,
        truncated_rules=check_truncations(read_rows(formulas)),
        procedures=procedures.study(formulas, True, version=VERSION),
    )


def ranks_by_balance(expression):
    """Check all ordered pairs of splits at the same number of survivors."""
    try:
        rule = procedures.compile_rule(expression)
    except ValueError:
        return False
    return all(
        (rule(x, n - x) <= rule(y, n - y)) == (abs(n - 2 * x) >= abs(n - 2 * y))
        for n in range(1, 9)
        for x in range(n + 1)
        for y in range(n + 1)
    )


def feedback_diagnostics(rows):
    arms = {
        arm: {r["block"]: r for r in rows if r["arm"] == arm}
        for arm in ("solo", "blind")
    }
    balanced = {
        arm: [b for b, r in data.items() if ranks_by_balance(r["rule"])]
        for arm, data in arms.items()
    }
    deltas = {b: r["bits"] - arms["blind"][b]["bits"] for b, r in arms["solo"].items()}
    valid = [
        d for b, d in deltas.items() if all(data[b]["valid"] for data in arms.values())
    ]
    return dict(
        balanced_blocks=balanced,
        balanced_contribution=sum(deltas[b] for b in balanced["solo"]) / len(deltas),
        both_valid=len(valid),
        both_valid_delta=mean(valid) if valid else None,
    )


def replay_all(folder):
    config = json.loads((folder / "config.json").read_text())
    reference = json.loads(Path("evidence/v1/config.json").read_text())
    if config != reference | dict(
        run_id=folder.name, model=MODEL, model_version=VERSION
    ):
        raise ValueError("pilot configuration differs")
    summary = audit(folder)
    events = read_rows(folder / "events.jsonl")
    calls = [row for row in events if row["event"] == "inference"]
    summary["length_exceptions"] = verify_lengths(
        calls, read_rows(folder / "length.jsonl")
    )
    summary["development"] = development(events)
    studies = followups(folder, True)
    reference_checks = dict(
        development=development(read_rows(Path("evidence/v1/events.jsonl"))),
        display=display_effect(read_rows(Path("evidence/calibration.jsonl"))),
    )
    return dict(
        pilot=summary,
        **studies,
        sensitivity=sensitivity.analyze(studies["procedures"]),
        feedback=feedback_diagnostics(studies["procedures"]["trajectories"]),
        e4b=reference_checks,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--mode", choices=("pilot", "followups", "replay"), default="pilot"
    )
    args = parser.parse_args()
    if args.mode == "pilot":
        pilot(args.folder)
    elif args.mode == "followups":
        followups(args.folder, False)
    else:
        print(json.dumps(replay_all(args.folder), indent=2))
