# Do different outcomes create complementary skills?

[Design and thresholds](specialties_protocol.md) · [Original calls](evidence/specialties26.jsonl) · [Original results](evidence/specialties26.json)

Imagine four devices. Which one will change its output when switched at
time two? In one lab only one device responds to the switch and all clocks
repeat after two ticks. In the other all four respond at time zero, but
only one clock repeats after two ticks. Sensors are anonymous. One test
can identify the responding device in each field. The useful tests differ.
We show the same readings to both learners and vary only the feedback.
At evaluation the frozen test runs on new tables without another model call.

## Original experiment

**Neither specialist cleared the threshold.** No block ended with both
correct rules. The blind agent returned A+ in 23 of 24 blocks. With
feedback, the intervention learner returned A+ in 17 and the recurrence
learner in 11. Because A+ sometimes is correct, the blind baseline can
exceed the 25% accuracy of guessing one device uniformly.

| Field | First packet | Final | Other specialist | Blind | Rotated labels |
|---|---:|---:|---:|---:|---:|
| Intervention | 42.06% | 48.96% | 37.76% | 42.58% | 42.84% |
| Recurrence | 35.29% | 33.72% | 24.48% | 16.02% | 32.68% |

| Own minus control | Intervention, points (95% interval) | Recurrence, points (95% interval) |
|---|---:|---:|
| Other specialist | +11.20 (−2.84 to +25.24) | +9.24 (−5.88 to +24.37) |
| Blind | +6.38 (−1.99 to +14.75) | +17.71 (+3.36 to +32.05) |
| Rotated labels | +6.12 (−9.36 to +21.60) | +1.04 (−13.51 to +15.60) |

In a diagnostic after the run, exactly one of the eight tests fit all
eight practice outcomes in every field and block. Final rules matched
that test in 8 of 24 intervention blocks and 4 of 24 recurrence blocks.
The recurrence learner lost all four correct first rules and acquired
four new correct rules. This motivated a separate interface experiment.
We retained all 216 original calls and froze the new comparison before
collecting more model responses.

## Matched follow-up on 24 fresh seeds

[Calls](evidence/readout26.jsonl) · [Rules, scores, intervals and sign tests](evidence/readout26.json)

The interpreter executed all eight diagnostics on the same four practice
tables and listed each rule's four predictions. Gemma still had to select
a rule using the observed answers. We gave no match counts. This reduced
the problem to matching short sequences. It changed both representation
and how much work the interpreter performed.

| Input and field | First packet | Final | Other specialist | Blind | Rotated labels |
|---|---:|---:|---:|---:|---:|
| Raw, intervention | 35.03% | 46.22% | 37.50% | 40.36% | 33.20% |
| Raw, recurrence | 38.80% | 31.77% | 23.70% | 18.10% | 20.05% |
| Predictions, intervention | 100.00% | 100.00% | 23.96% | 23.96% | 41.67% |
| Predictions, recurrence | 93.62% | 96.74% | 24.48% | 24.61% | 36.20% |

| Prediction table minus comparison | Intervention, points (95% interval) | Recurrence, points (95% interval) |
|---|---:|---:|
| Same learner with raw input | +53.78 (+38.61 to +68.94) | +64.97 (+51.16 to +78.79) |
| Opposite field with predictions | +76.04 (+73.53 to +78.55) | +72.27 (+64.24 to +80.29) |
| Blind with predictions | +76.04 (+67.54 to +84.54) | +72.14 (+61.49 to +82.78) |
| Rotated with predictions | +58.33 (+45.26 to +71.40) | +60.55 (+48.02 to +73.07) |

**Both complementary rules emerged in 23 of 24 assisted blocks and zero
raw blocks.** The assisted condition passed every follow-up criterion.
In block 25036, B+ and D− both fit all eight recurrence observations and
the model kept B+. This was the only ambiguous case in the two fields.
Keep all blocks for the exchange test. The follow-up used 432 calls.
The paired intervals use 24 blocks, each averaging 32 new tables per field.

## Scope

Most of the assisted score was already present after one packet. A simple
exact matcher could solve every unambiguous training set. The result
establishes that separately acquired, executable choices are available
for a composition study. It leaves open whether the model can infer a
causal mechanism, autonomously invent a diagnostic, combine two rules,
or benefit more from a peer than from equally rich solo training.

## Reproduction

Use the [pinned Ollama profile](series26_protocol.md) for new inference.
Supply a new path and omit `--replay`. For offline verification run the
following in the repository root. The final snippet checks rule identity
and whether the eight labeled labs uniquely identified a diagnostic.

```sh
uv run python series26.py specialties --replay evidence/specialties26.jsonl | diff - evidence/specialties26.json
uv run python series26.py readout --replay evidence/readout26.jsonl | diff - evidence/readout26.json
uv run python - <<'PY'
import json
from collections import Counter
from specialties import BLOCKS, FRESH, FIELDS, RULES, oracle, pure, score
original = json.load(open("evidence/specialties26.json"))["histories"]
paired = json.load(open("evidence/readout26.json"))["histories"]
for name, h, blocks in (("original", original, BLOCKS), ("raw", paired["raw"], FRESH),
                        ("table", paired["table"], FRESH)):
    print(name, Counter(h[str(b)][FIELDS[0]]["blind"] for b in blocks))
    print("Both", sum(tuple(h[str(b)][f]["trained"]["second"] for f in FIELDS)
                      == oracle(b) for b in blocks))
    for j, f in enumerate(FIELDS):
        print(f, Counter(tuple(h[str(b)][f]["trained"][stage] == oracle(b)[j]
                              for stage in ("first", "second")) for b in blocks))
        print("Fits", Counter(sum(score(pure(b, "first", 4, f) + pure(b, "second", 4, f), w) == 1
                                  for w in RULES) for b in blocks))
PY
```
