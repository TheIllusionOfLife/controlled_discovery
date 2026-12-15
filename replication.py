"""Paired Gemma 4 26B replication with the frozen v1 experiment."""

import argparse
import json
from pathlib import Path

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


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    pilot(parser.parse_args().folder)
