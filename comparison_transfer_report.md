# Feedback helped on held-out comparisons, with 47 of 64 layouts complete

Gemma 4 26B wrote a note after reviewing its earlier success/failure
judgments. With correct answers shown during review, it got all eight
questions right in **47/64** held-out layouts (73.44%). With the answers
hidden, it completed **18/64** (28.13%). Without a note it completed
**4/64** (6.25%). The [prespecified test](comparison_transfer_protocol.md)
required at least 52 complete layouts and a net gain of at least seven
against each control. The gains passed. The absolute score fell five
layouts short.

## What the model saw

[Study 44](single_update_report.md) recorded six errors in 32 isolated
comparisons of 失敗 and 成功. Both review conditions saw the same
predictions, observations, question types and previous answers, errors
included. The last column showed the correct answer or 不明. Compare
the [first pair of reviews](evidence/transfer45/learn.jsonl#L1-L2).
Four orders varied the presentation of the same records. The examples
still carried enough information to work out the answer without feedback.
The two conditions used equal output budgets but differed in input length
(446 versus 430 tokens).

The model wrote [short notes](evidence/transfer45/learn.json) with fixed
weights. A new process tested one prediction and one observation per
call, passing only the note from the review. For example, asked whether
閉鎖 contradicted 閉鎖, Gemma [said yes without a note](evidence/transfer45/transfer.jsonl#L448).
In the same layout [all six accepted notes](evidence/transfer45/transfer.jsonl#L442-L447)
elicited the correct answer, including both written without correct
answers. This example illustrates why a practice control matters.

## Held-out results

For each pair of labels, we crossed the four prediction and observation
combinations with two questions (match and conflict). A complete layout
requires all eight answers correct. Each cell below gives **complete
layouts out of 16** followed by individual correct answers out of 128.
These totals cross four review orders with four answer layouts.

| Pair held out during review | Feedback | Practice | No note |
|---|---:|---:|---:|
| 欠席 / 出席 | 16 (128) | 10 (122) | 4 (116) |
| 閉鎖 / 開放 | 16 (128) | 6 (106) | 0 (88) |
| 杉 / 桜 | 11 (121) | 2 (109) | 0 (104) |
| ヌタ / ホミ | 4 (104) | 0 (89) | 0 (92) |
| **Total** | **47 (481)** | **18 (426)** | **4 (400)** |

Feedback gained 29 layouts and lost none relative to practice, with
46 possible gains. It gained 43 and lost none relative to no note, with
60 possible gains. The 93.95% individual accuracy with feedback masks
a concentration of 24 of its 31 errors on ヌタ / ホミ. The words were
held out of review only. Familiarity in pretraining is unknown.

On the original 失敗 / 成功 vocabulary, feedback completed 13/16
layouts (125/128 individual responses), practice 6/16 (114/128) and
no note 0/16 (104/128). All 32 distinct bare responses reproduced
the original choices. Each was counted four times to match review orders.

## How much did the length rule matter?

The [primary run](evidence/transfer45/transfer.json) used no note when a
response exceeded 100 characters. All four feedback notes qualified.
The second and fourth practice notes had [101](evidence/transfer45/learn.jsonl#L3)
and [106](evidence/transfer45/learn.jsonl#L7) characters. Both were
replaced with the shared bare responses. No review order was dropped.

| Review order | Feedback /16 | Practice /16 | No note /16 |
|---|---:|---:|---:|
| First | 13 | 9 | 1 |
| Second | 13 | 1 | 1 |
| Third | 9 | 7 | 1 |
| Fourth | 12 | 1 | 1 |

The orders with two accepted notes gave 22/32 versus 16/32. The other
two accounted for 23 of the 29 net gains. This split conditions on the
model's outputs and is descriptive.

After [archiving the primary result](https://github.com/TheIllusionOfLife/open_world_discovery/commit/a6b5592c85b400d551569a3af4596030578d6061),
we [fixed an exploratory check](https://github.com/TheIllusionOfLife/open_world_discovery/commit/de20b68f3c777bf90ce57d371d02664379ccab6e)
that restored both overlength notes verbatim. All earlier responses
were preserved. The [practice total rose to 26/64](evidence/transfer45/length.json).
Feedback gained 23 layouts and lost two against this control, leaving
a net gap of **21/64** (32.81 percentage points). The absolute
threshold still failed. Restoring the notes narrowed the gap by eight
layouts. This estimate comes from the same four orders.

| Restored practice note | Complete layouts /16 | Correct answers /128 | A | B | Capped |
|---|---:|---:|---:|---:|---:|
| 101 characters | 10 | 121 | 65 | 63 | 0 |
| 106 characters | 0 | 66 | 118 | 5 | 5 |

The two notes had opposite effects on individual accuracy relative to
the bare 100/128. In aggregate, practice accuracy fell from 426/512 to
413/512 even as more layouts passed. The longer note contained
the expression `AかつBのときC`. The answer key required
A and B equally often.
One note cannot establish what caused the preference for A.

The [320 additional calls](evidence/transfer45/length.jsonl) used 36,512
input and 1,369 output tokens. Seven reached the 12-token limit,
including [this response](evidence/transfer45/length.jsonl#L19).
Five involved held-out words and two used the source words. They
all counted as failures even though each began with a valid choice.

## Consequences for hypothesis updates

Code kept each hypothesis when both observations were compatible with
it. We required agreement across the two question wordings. In informative
histories the outcome must switch the surviving hypothesis when the
result is reversed. With redundant evidence, a decisive first observation
should stay decisive and an ambiguous one should retain both candidates.

| Held-out replay | Both possible outcomes | Preserve decisive evidence | Keep both when ambiguous |
|---|---:|---:|---:|
| Feedback | 376/512 | 796/1024 | 440/512 |
| Practice | 144/512 | 428/1024 | 300/512 |
| No note | 32/512 | 224/1024 | 200/512 |

Each complete layout implies exactly eight passed pairs. A mistake
prevents all eight because both outcomes together need every comparison.
The [audit](comparison_transfer_audit.py) counts directly from printed
comparisons. A [test](test_comparison_transfer_audit.py) verifies the
equivalence against history replay for all 256 binary response patterns.
The 512 pairs give no independent confirmation of the primary result.

## Evidence and limits

We [fixed the protocol and runner](https://github.com/TheIllusionOfLife/open_world_discovery/commit/c6d8c1281dc6af0524e20535edfa327a6786a5a8)
before inference. The [audit](evidence/transfer45/audit.json) counted
eight review calls (3,504 input and 517 output tokens) and 1,120
[transfer calls](evidence/transfer45/transfer.jsonl) (114,112 input
and 4,515 output tokens). The largest combined counts were 511 and
119 in a 2,048-token window. The inference runner stopped after 75
transfer responses. We resumed on the same pinned model and runtime
and verified the saved prefix byte for byte. All recorded calls ended
normally and all choices were valid.

There are only four new word pairs and four review orders. The test
shares identical prompts, including the bare baseline, across orders.
Only six distinct notes entered the primary evaluation. The program
selected the comparisons and combined the answers. Improvement with
these notes leaves open whether the model learned a reusable method,
was prompted to use an existing skill, or could independently choose a
useful experiment. No new scientific finding was sought in this task.

A next test could compare correct feedback with the same answer column
permuted across examples, keeping the number of yes and no tokens
fixed. Include hidden answers and the bare prompt again, allow enough
space for each note, and rotate the answer symbols independently of
the words in the note. Use new word pairs and report both complete
layouts and the frequency of choosing each symbol.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/transfer45
uv run python comparison_transfer.py learn "$root" --replay | diff - "$root/learn.json"
uv run python comparison_transfer.py transfer "$root" --replay | diff - "$root/transfer.json"
uv run python comparison_transfer_audit.py "$root" | diff - "$root/audit.json"
uv run python comparison_length.py "$root" --replay | diff - "$root/length.json"
```

For fresh inference, serve the pinned Gemma 4 26B profile on port 18473
or set `--port` on inference commands. The exploratory command always
uses the checked-in primary study. To resume an interrupted stage use
a fresh directory and pass `--resume path/to/partial.jsonl`. Copy the
completed review files there first when resuming transfer.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python comparison_transfer.py learn "$root" > "$root/learn.json"
uv run python comparison_transfer.py transfer "$root" > "$root/transfer.json"
uv run python comparison_transfer_audit.py "$root" > "$root/audit.json"
uv run python comparison_length.py "$root" > "$root/length.json"
```
