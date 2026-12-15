# Gemma 4 26B replication

The question is whether changing the model in the original experiment removes the observed barrier to learning from a peer. Reuse the E4B panels for direct comparisons. They are already known to the researchers. This is a paired diagnostic on existing problems, with no new independent test panel.

1. Run the [five-block pilot](protocol.md) on blocks 100–104 with ten test tasks per block. Keep the independent-minus-shared contrast, all controls and the original follow-up criteria. Report proposals promoted and changes in test choices separately from prediction.
2. Repeat [calibration](calibration_protocol.md) across all 192 presentations. Report first displayed choices and the original positive control. An explicit instruction is supplied in this check, so passing would establish execution only.
3. Repeat [procedure induction](procedure_protocol.md) across 12 blocks to separate proposing a scoring rule from executing it. Keep invalid formulas and the original blind, solo, shared and independent comparisons. Report both bits and target accuracy.

Use the same Ollama 0.22.1 endpoint, context, prompts, sampling, seeds and budgets with gemma4:26b (digest pinned in replication.py). The first attempt with the unmodified client stopped on practice call four, before any development or test task. A complete JSON letter followed by whitespace reached the eight-token cap. Restart from the beginning with a separate adapter that accepts a length stop only for a complete, allowed JSON choice at eight tokens. Save the raw string and one-based call number for every exception. No new tokens or retries. Keep the original rejection of truncated free text. This change has no effect on the recorded E4B responses, all of which passed the stricter check. This note records the repair during collection, before any 26B test panel results.

Treat the two weight sets as distinct systems. Neither a capacity-only causal effect nor a conclusion about open-world social learning can be identified from this comparison.

## Reproduction

From the repository root, replay both the frozen pilot and follow-ups offline. The report includes development sequence changes for both models, the calibration display intervention and the [all-law sensitivity analysis](sensitivity.py) for the new formulas. These are secondary diagnostic checks.

```sh
uv run python replication.py evidence/gemma26 --mode replay | diff - evidence/gemma26/summary.json
```

For fresh inference, start the local server as in the [README](README.md). Use the installed 26B digest from [config.json](evidence/gemma26/config.json) on port 18473. Use a new directory for each run. The follow-ups write new files inside the pilot directory.

```sh
uv run python replication.py runs/new26
uv run python replication.py runs/new26 --mode followups
uv run python replication.py runs/new26 --mode replay
```

The recorded responses allow exact offline reconstruction. Seeded model inference can vary by runtime and hardware. The recorded pilot has a separate [aborted attempt](evidence/gemma26/aborted.jsonl) for diagnosis. It contributes no observations to any score.

## Procedure-only amendment before transfer scoring

The original 26B procedure run stopped at call four in block zero. The independent arm generated a repeated arithmetic expression ending in a plus sign at 160 tokens. The [three successfully logged calls](evidence/gemma26/procedures_aborted.jsonl) are excluded. No transfer tasks had been scored. Restart all 12 procedure blocks once as a separate exploratory variant. Retain any rule cut off at 160 tokens verbatim in the transcript, pass an empty invalid expression to the evaluator, and apply the pre-existing first-available fallback. No attempt to finish, repair or selectively resample an expression. A truncated suggestion still aborts collection. Leave pilot and calibration unchanged. Compare with E4B descriptively because this failure handling was added after observing the 26B failure.
