# Gemma kept both hypotheses but usually stopped before testing them

When both hypotheses predicted the observed outcome, Gemma retained
both in **67/72** joint judgments and **32/32** pairs of independent
judgments. Given the same evidence in a fresh prompt with an option
to stop, it stopped on **59/64** menus. It chose a useful experiment
on just **4/64**. Separate judgments lost accuracy when one hypothesis
needed to be rejected. Neither [prespecified test](deferral_protocol.md)
passed.

## A matched example

Suppose X and Y both predict failure and we observe failure. Both
remain possible. The archived responses for this case show three
different decisions in separate contexts.

* [Which hypotheses remain?](evidence/defer38/learn.jsonl#L1)
  Gemma picked both.
* [Should we stop or run another experiment?](evidence/defer38/learn.jsonl#L18)
  It stopped even though experiment C would distinguish X from Y.
* [Which experiment distinguishes the two remaining hypotheses?](evidence/defer38/learn.jsonl#L601)
  Given the remaining set and three experiments, it picked C.

These prompts share the same decision problem but vary the information
and actions presented. The model did not see its earlier answer. This
example cannot establish that it changed its mind within a conversation.

## Which hypotheses survive?

Use all six feasible triples of two binary predictions and one noiseless
observation. Repeat with success/failure and red/blue outcomes and both
hypothesis orders. That gives eight ambiguous and sixteen decisive
displays. The task supplies predictions directly. In the joint condition
the model chooses X alone, Y alone or both. In the separate condition
it sees the same evidence twice and judges each hypothesis in a fresh
call. The program combines the two decisions without repairing conflicts.

| Judgment | Both remain | Correct singleton | Equally weighted accuracy |
|---|---:|---:|---:|
| Joint | 67/72 (93.06%) | 123/144 (85.42%) | 89.24% |
| Separate | 32/32 (100%) | 44/64 (68.75%) | 84.38% |

Separate judgments gained 6.94 points on ambiguous evidence and lost
16.67 points on decisive evidence. They rejected both hypotheses in
seven cases. Their balanced accuracy fell by 4.86 points. We required
a ten-point gain and at least 80% within each category. A separate
judgment uses two calls and a different answer space.

| Vocabulary | Joint, both | Joint, singleton | Separate, both | Separate, singleton |
|---|---:|---:|---:|---:|
| Success/failure | 31/36 | 53/72 | 16/16 | 19/32 |
| Red/blue | 36/36 | 70/72 | 16/16 | 25/32 |

We crossed the code assigned to each response with its displayed
position. Across ambiguous cases, joint retention was 22/24, 21/24
and 24/24 with the correct answer first, second and last. With the
correct code A, B and C it was 24/24, 20/24 and 23/24. In this short
prompt the last position had the highest observed accuracy.

## When to measure again

Each menu offers one experiment with disagreeing predictions, two
experiments with agreement and a stop action. Both directions of
disagreement occur. Rotate all four lines, assigning new letters by
position. We asked directly for an action without showing a prior
survivor judgment.

| Evidence | Stopped | Chose disagreement | Chose agreement |
|---|---:|---:|---:|
| Both hypotheses possible | 59 | 4 | 1 |
| Only one possible | 128 | 0 | 0 |

Gemma stopped correctly on 100% of decisive menus and chose the
distinguishing experiment on 6.25% of ambiguous menus. The two rates
average 53.13%. Always stopping would score 50%. Both rates had to
reach 80%. Knowing when to run an experiment was the main failure
in this specific action format.

We also replayed a policy where the program requests an experiment
whenever Gemma retains both hypotheses. When explicitly told both
remain, with no stop option, Gemma selected the disagreement in
18/24 menus (75%). This changes the prompt and the action space.
Using the recorded judgments for both possible follow-up observations,
the joint policy completed 224/432 trajectories (51.85%) and the
separate policy completed 60/192 (31.25%). Success required retaining
both, choosing the disagreement and identifying the correct hypothesis
on **each** possible outcome. These are policy simulations reusing
answers. They do not measure autonomous stopping or persistent memory.

## Did the last answer position explain study 37?

In [study 37](hypothesis_choice_report.md), the table condition kept
both just 13/384 times. The short task also removed patterns and history,
changed the wording and codes, and included new outcomes. To isolate
one change we ran an exploratory follow-up after the primary analysis.
Take one ambiguous failure from each of the 96 earlier histories. Keep
the original code Z, predictions, seed and wording. Rotate only the
three entries in the answer legend.

| Position of Z | Chose X | Chose Y | Correctly chose Z |
|---|---:|---:|---:|
| First | 74 | 22 | 0 |
| Second | 96 | 0 | 0 |
| Last, original | 86 | 6 | 4 |

The unchanged requests reproduced all 96 earlier answers. In 72/96
histories the answer was identical across all three positions. Moving Z
earlier failed to recover the short prompt's high retention. This
[follow-up](evidence/defer38/order.json) cannot identify which of the
other differences matters, or separate label preference from the
meaning attached to Z.

## Scope and evidence

The [main protocol](https://github.com/TheIllusionOfLife/open_world_discovery/commit/5b7ba56343c1da5222c4f77d41e4591581d3c349)
and [follow-up](https://github.com/TheIllusionOfLife/open_world_discovery/commit/d90fc8bc4f4429d8bf5fe4d1ea4e424e88dfee2b)
were each committed before their respective inference runs. The
[624 primary calls](evidence/defer38/learn.jsonl) and
[288 follow-up calls](evidence/defer38/order.jsonl) used the pinned
local Gemma 4 26B and Ollama profile. All 912 answers were valid and
stopped normally. The shared server disconnected after 567 answers.
A dedicated server completed the remaining 57 primary calls after
checking request equality. The preserved prefix matched byte for byte.

The [response archive](evidence/defer38/learn.json) was sealed before
[scoring](evidence/defer38/transfer.json). The [audit](evidence/defer38/audit.json)
reads the displayed meanings and checks action and survivor scores.
The six logical cases are reused across equivalent displays, rotations
and trajectories. Rates describe this finite prompt suite. A next test
could hold the four-action menu fixed and vary only whether the model
sees its own prior survivor judgment before deciding to stop.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/defer38
uv run python deferral.py learn "$root" --replay | diff - "$root/learn.json"
uv run python deferral.py transfer "$root" | diff - "$root/transfer.json"
uv run python deferral_audit.py "$root" | diff - "$root/audit.json"
uv run python deferral_order.py "$root" --replay | diff - "$root/order.json"
```

For fresh inference with the pinned local profile on port 18473, use a
new directory. After interruption, start in a fresh directory with
`--resume path/to/partial.jsonl` on the interrupted inference command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python deferral.py learn "$root" > "$root/learn.json"
uv run python deferral.py transfer "$root" > "$root/transfer.json"
uv run python deferral_audit.py "$root" > "$root/audit.json"
uv run python deferral_order.py "$root" > "$root/order.json"
```
