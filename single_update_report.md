# One comparison at a time helped, with a sharp split by vocabulary

Gemma 4 26B passed **32/64 paired updates (50%)** when it compared
individual predictions with observations and code combined the answers.
It had passed **2/64 (3.13%)** when given both observations together
in [study 43](binary_update_report.md). All 32 color pairs passed.
All 32 success/failure pairs failed. The primary procedure missed
the [prespecified](single_update_protocol.md) 80% threshold.

## An error before any evidence had to be combined

The prediction was failure. The observed result was also failure.
Asked whether the two matched, Gemma answered no under
all four answer layouts, including when
[yes was A and first](evidence/single44/learn.jsonl#L208) and when
[yes was B and last](evidence/single44/learn.jsonl#L243). These prompts contained
only two words to compare, the question and the yes/no menu. The
model also [reported a conflict](evidence/single44/learn.jsonl#L122)
on one of the four opposite questions for the same input.

Five of the six errors on isolated comparisons came from that one
word pair. The [sixth](evidence/single44/learn.jsonl#L434) involved a
predicted failure and an observed success. Every distinguishing
success/failure experiment has a possible result in which a correct
prediction of failure must be accepted. Reusing the same rejected
comparison therefore affected every pair in that vocabulary.

## Separating comparison from combination

For each hypothesis, one call tests a single prediction against a single
observation. For the positive question, yes means compatible. For the
negative question, no means compatible. We carry errors forward. For
each wording, code keeps a hypothesis if both comparisons accept it.
The model combination condition instead asks a fresh session to
combine exactly those two decoded judgments. We also keep the rival
hypothesis visible in a separate one-observation control.

| Component before replay | All correct responses | Compatible inputs | Incompatible inputs |
|---|---:|---:|---:|
| One prediction and one observation | 58/64 (90.63%) | 27/32 | 31/32 |
| Both predictions visible, one observation | 340/384 (88.54%) | 226/256 | 114/128 |
| Gemma combines two judgments | 28/32 (87.50%) | 8/8 | 20/24 |

The combination test covers all four possible pairs of judgments.
For instance, when the first judgment indicated a conflict and the
second a match, Gemma [missed the conflict](evidence/single44/learn.jsonl#L267)
in one layout and [again in another](evidence/single44/learn.jsonl#L382).
The input mix differs across rows.

## Replaying the same 80 histories

For each of 16 informative pairs we reverse the second result. The
model must keep X alone for X's result and Y alone for Y's result,
under **both question wordings**. The controls add an uninformative
second observation. It should leave the first decision unchanged.
There are four layouts per history.

| Procedure | Correct under both results | Preserve a decisive observation | Keep both when ambiguous |
|---|---:|---:|---:|
| Gemma sees both observations together, archived | 2/64 | 20/128 | 52/64 |
| Isolated comparisons, code combines | 32/64 | 76/128 | 40/64 |
| Same isolated judgments, Gemma combines | 32/64 | 40/128 | 42/64 |
| Both predictions visible separately per observation, code combines | 38/64 | 90/128 | 46/64 |

The primary procedure gained 30 pairs and lost none against the
archived baseline. Its 46.88 percentage point gain exceeded the
required ten. It reached 59.38% on preservation and 62.50% on keeping
both, below the 80% requirement for each. Keeping the rival prediction
visible gained six success/failure pairs and lost none relative to
isolating one prediction.

The [audit](evidence/single44/audit.json) found 32 pairs where every
required isolated judgment was correct. Both code and Gemma combined
these correctly. Neither recovered a pair with a mistaken comparison.
The two procedures differed substantially on preservation, where the
decisive observation comes first.

| Procedure | Match questions only | Conflict questions only | Both on colors | Both on success/failure |
|---|---:|---:|---:|---:|
| Archived | 7/64 | 4/64 | 2/32 | 0/32 |
| Isolated, code combines | 32/64 | 48/64 | 32/32 | 0/32 |
| Isolated, Gemma combines | 32/64 | 48/64 | 32/32 | 0/32 |
| Both predictions, code combines | 38/64 | 45/64 | 32/32 | 6/32 |

## Exploratory test of word identity

After locating the errors we [fixed a follow-up](https://github.com/TheIllusionOfLife/open_world_discovery/commit/8c77d43f77576cbc357127f670033a014d0e9fab)
asking whether the written words were the same or different. We
also replaced failure and success with 甲 and 乙, leaving the seeds
and layouts fixed. The [192 new calls](evidence/single44/words.jsonl)
all finished normally, using 8,544 input and 795 output tokens. All
64 exact repeats reproduced the primary answers.

| Vocabulary | Original comparison | Word identity | Original paired updates | Word identity paired updates |
|---|---:|---:|---:|---:|
| Success / failure | 26/32 | 25/32 | 0/32 | 8/32 |
| Red / blue | 32/32 | 30/32 | 32/32 | 16/32 |
| 甲 / 乙 | 19/32 | 22/32 | 0/32 | 0/32 |

The first two numeric columns count correct component responses before
reuse. The last two score both wordings and outcomes with code
combining the judgments. For failure paired with failure, three of
four same-word answers were correct, up from zero. But only one of
four different-word answers was correct, down from three. Across the
original vocabularies [paired success fell](evidence/single44/words.json)
from 32/64 to 24/64. The label substitution used the 32 layouts of
the success/failure problems. It introduced no new logical cases.

A next test could teach the comparison on one vocabulary using
feedback, then remove the examples and test on previously unseen
labels. Compare with equally long practice without informative feedback.
Hold the extraction and combination code fixed so that any change
must come from the model's judgments.

## Evidence and limits

We [fixed the primary runner and criteria](https://github.com/TheIllusionOfLife/open_world_discovery/commit/cac42a3a1bf72f8a1aca1634fdda52c32941678a)
before inference. All [480 primary calls](evidence/single44/learn.jsonl)
finished normally, with 32,416 input and 1,933 output tokens. The
largest combined count was 80 in a 2,048-token context. We sealed
the [decoded answers](evidence/single44/learn.json) before
[scoring](evidence/single44/transfer.json). The independent audit
reconstructs comparisons from the displayed words and earlier logs.

The isolated condition has only eight word pairs. The 64 paired
outcomes reuse responses across histories, layouts and hypotheses.
For one wording and one history, direct evaluation requires two calls,
separate comparisons up to four, and model combination up to two
additional calls. The program extracts the inputs, decodes judgments
and, in two conditions, supplies the combination rule. It is insensitive
to observation order by construction. This study measures an externally
specified update with noiseless observations. Differences in seeds,
wording, context and budget limit attribution. There is no test of
autonomous strategy acquisition or scientific discovery here.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/single44
uv run python single_update.py learn "$root" --replay | diff - "$root/learn.json"
uv run python single_update.py transfer "$root" | diff - "$root/transfer.json"
uv run python single_update_audit.py "$root" | diff - "$root/audit.json"
uv run python single_words.py "$root" --replay | diff - "$root/words.json"
```

For fresh inference, run the pinned local Gemma 4 26B profile on port
18473 or pass `--port` to the inference commands. The follow-up always
uses the checked-in primary requests and combination judgments. To
resume either inference use a fresh directory and add
`--resume path/to/partial.jsonl` to that command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python single_update.py learn "$root" > "$root/learn.json"
uv run python single_update.py transfer "$root" > "$root/transfer.json"
uv run python single_update_audit.py "$root" > "$root/audit.json"
uv run python single_words.py "$root" > "$root/words.json"
```
