# Can feedback on comparisons transfer to unfamiliar labels?

[Study 44](single_update_report.md) found correct updates on every
red/blue pair but none on success/failure. Test the incremental value
of revealing correct answers during review. Freeze before inference.
Model weights stay fixed. Only a model-written note can persist.

## Matched review

Reuse all 32 archived [isolated calls](evidence/single44/learn.jsonl)
on 失敗 and 成功. Show the prediction, observation, question type
(match or conflict) and the model's decoded yes/no response, including
six errors. In feedback show the correct response. In practice replace
that last field with 不明. The evidence itself still permits reasoning
about the correct answer. These are the same earlier responses reviewed
in a batch. There is no adaptive sequence of new training attempts.

Use four seeded permutations shared across arms. Alternate which arm
runs first. Ask for a general note without examples. Each arm gets
one greedy request per order with the same seed and 192 output
tokens. Collapse whitespace. Use no note on a capped response or
if it exceeds 100 characters or contains a training or target label.
Report any exclusions. No editing, retries or selection. Seal all
eight notes with a checksum before opening a fresh transfer process.

## Transfer

Hold out four label pairs from practice and note writing, 欠席/出席,
閉鎖/開放, 杉/桜 and ヌタ/ホミ. These are new to this exercise.
We make no claim about pretraining. Recheck the training vocabulary
separately. Give each fresh call one comparison and at most the
frozen note. No practice rows or other responses are available.

For each vocabulary collect all four predicted and observed word
combinations, two question polarities and four crossed mappings of
letters and printed positions from study 44. Keep seeds fixed across
conditions within vocabulary. Interleave conditions within each
shuffled item. Include a bare prompt. Reuse identical notes and bare
calls across orders. There are 160 requests per distinct note including
the empty note. Use the pinned local Gemma 4 26B and Ollama profile,
2,048 context tokens and 12 output tokens for each choice. Preserve
all responses. Invalid and capped choices fail. Resume only by replaying
a complete prefix into a fresh directory.

## Primary criterion

A complete layout requires eight correct decisions, both question
polarities on all four word combinations. There are 64 matched cells
per condition across four practice orders, four new vocabularies and
four layouts. Require feedback to complete at least 80% and gain at
least ten percentage points each over practice and bare. Report gains
and losses and the available headroom. Separate results for individual
answers, retained source performance and each new vocabulary.

Replay the same program intersection rule from study 44 using one
copy of the binary histories per vocabulary. A paired update requires
the correct singleton under each possible distinguishing result and
both wordings. Check decisive and ambiguous retention after redundant
observations too. Each complete layout implies eight successful
replayed pairs and vice versa because both outcomes jointly require
all four comparisons. Report this equivalence explicitly. The 512
replayed pairs are dependent. Practice orders, repeated responses and
equivalent histories do not constitute independent replications.
