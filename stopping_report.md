# Asking whether to continue helped Gemma choose an experiment

On ambiguous evidence, Gemma 4 26B chose an experiment that could
distinguish the two hypotheses **55.86%** of the time when first asked
whether to continue. A single menu offering three experiments and the
option to stop yielded **6.25%**. Both policies stopped every time
the first observation was decisive.

The split policy missed the [prespecified](stopping_protocol.md) 80%
useful selection threshold. Only **5.60%** of ambiguous paths passed
the full test of choosing a useful experiment, identifying the right
hypothesis under both possible results and stopping after each.

## The first decision

Both hypotheses predicted failure, and failure was observed. The
observation therefore left both hypotheses possible. The
[single menu](evidence/stopping40/learn.jsonl#L7) led Gemma to pick B,
stop. Asked separately, it [chose to continue](evidence/stopping40/learn.jsonl#L1-L4)
in all four binary layouts. On the [matching experiment menu](evidence/stopping40/learn.jsonl#L15)
it selected A, the only experiment for which X predicted failure and Y
predicted success. On six of the eight menus for this same display,
however, it chose an experiment where both predictions agreed.

| Decision rule | Useful when ambiguous | Stop when decisive | Balanced accuracy |
|---|---:|---:|---:|
| Single menu | 4/64 (6.25%) | 128/128 (100%) | 53.13% |
| Separate stop and selection | 143/256 (55.86%) | 512/512 (100%) | 77.93% |
| Program acts on prior judgment | 416/576 (72.22%) | 1,120/1,152 (97.22%) | 84.72% |

Balanced accuracy weights the two columns equally. The split policy
gained 24.80 percentage points, above the required ten. Each column
also had to reach 80%. The last row is a diagnostic. Code asked the
same selector for an experiment only when a [study 38](deferral_report.md)
judgment retained both hypotheses. That gives the program control over
when to act.

We crossed eight ambiguous and sixteen decisive displays with two
directions of the distinguishing experiment and four menu rotations.
The split policy adds four binary layouts and the program uses nine
archived judgments per display. The single menu replicated all 192
[study 39](memory_action_report.md) choices. Paired with the split
policy across the four layouts, 132 ambiguous choices became useful
and five lost usefulness. No decisive stop changed.

* On ambiguous displays the binary decision continued 24/32 times.
  Swapping the meanings of A and B and their display order gave 7, 6,
  7 and 4 continuations out of eight. Each layout stopped 16/16 times
  on decisive evidence.
* Asked to select an experiment on every ambiguous menu, including
  those skipped by the policy, Gemma picked a useful one on 49/64.
  The split policy stopped early on 64/256 paths and picked a redundant
  experiment on 49/256. The single menu stopped early on 59/64.
* All eight missed continuations used color words. Useful selection
  with the split policy was 84/128 for success and failure and 59/128
  for red and blue. The single menu scored 1/32 and 3/32 respectively.

## What happened after the experiment?

For each informative selection we replayed both observations using
the [original two-observation judgments](evidence/memory39/learn.json).
A pair passed the update test only if Gemma retained X alone when X
was true and Y alone when Y was true, using the same answer layout.
We then asked it whether to stop given both observations and its
updated judgment. Completion also required stopping on both branches.
Each column includes initial failures in its denominator.

| Decision rule | Selected and updated both correctly | Also stopped on both |
|---|---:|---:|
| Single menu | 3/192 (1.56%) | 5/768 (0.65%) |
| Separate stop and selection | 80/768 (10.42%) | 172/3,072 (5.60%) |
| Program acts on prior judgment | 239/1,728 (13.83%) | 509/6,912 (7.36%) |

The first column crosses each initial path with three update layouts.
The second also crosses four final decision layouts. Even perfect
stopping would leave the split policy at 10.42% with these selections
and updates.

A post hoc [count of paired judgments](evidence/stopping40/audit.json)
helps locate the failure. Across all eight ambiguous displays, two
experiment directions and three update layouts, only **9/48** pairs
were right on both outcomes. In **32/48** the model gave the same
answer even when the result reversed. The remaining seven pairs
changed answers but failed at least one branch. This comparison uses
every informative menu direction once per display and layout, including
those the model never selected.

## Does displaying the updated judgment explain the final decision?

After scoring the main comparison we [specified a follow-up](https://github.com/TheIllusionOfLife/open_world_discovery/commit/8b05fe213304c3c189fb5d0582b04e71f2f49ad3)
that removes only the updated judgment line. Both observations stay
visible. Earlier judgments still count toward completion. This check
covers all feasible histories, including redundant experiments and
branches that the policies skipped. Each history receives the same
weight for each of the three update layouts and four binary layouts.

| Required second decision | Judgment visible | Judgment hidden | Gains / losses from hiding |
|---|---:|---:|---:|
| Stop | 670/1,152 (58.16%) | 675/1,152 (58.59%) | 117 / 112 |
| Continue | 180/192 (93.75%) | 177/192 (92.19%) | 9 / 12 |

Hiding the judgment changed many decisions in both directions. The
net change in split completion was small, from 172 to 180 out of
3,072 (5.60% to 5.86%). Single-menu completion stayed at 0.65% and
program-controlled completion rose from 7.36% to 7.99%. This
[exploratory result](evidence/stopping40/note.json) leaves the primary
decision unchanged. All [448 additional calls](evidence/stopping40/note.jsonl)
parsed and finished normally, using 44,800 input and 1,796 output tokens.

## Evidence and limits

The [primary protocol and runner](https://github.com/TheIllusionOfLife/open_world_discovery/commit/7f94f5ed26d1a44e2a074b5603af486172258a9b)
preceded inference. The [primary transcript](evidence/stopping40/learn.jsonl)
contains 96 binary decisions on the first observation, 192 single menus,
192 experiment selections and 868 second decisions. All 1,348 responses
parsed and stopped normally. Gemma used 141,700 input and 5,465 output
tokens, with at most 123 combined in a 2,048-token window. Inference
was interrupted after 17 and 833 responses. Both saved prefixes matched
the final log byte for byte. The [sealed responses](evidence/stopping40/learn.json)
were scored [separately](evidence/stopping40/transfer.json). The
[audit](stopping_audit.py) reconstructs policies from the displayed
options and recorded answers.

The 24 displays repeat six logical cases with two vocabularies and
two hypothesis orders. Identical decisions are reused across branches.
The denominators describe dependent combinations of prompts and
layouts. The split policy changes instructions and available answers
and uses another call when continuing. The comparison cannot isolate
which change mattered. This is a one-measurement test with explicit
predictions and noiseless observations. No third observation was
collected, and open-world learning remains untested.

A next test could hold the informative measurement fixed, reverse
only its result and ask which prediction conflicts with the observation
before requesting a surviving hypothesis. Score both branches together
and include redundant measurements to check that the model preserves
earlier evidence.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/stopping40
uv run python stopping.py learn "$root" --replay | diff - "$root/learn.json"
uv run python stopping.py transfer "$root" | diff - "$root/transfer.json"
uv run python stopping_audit.py "$root" | diff - "$root/audit.json"
uv run python stopping_note.py "$root" --replay | diff - "$root/note.json"
```

For fresh inference, run the pinned local Gemma 4 26B profile on port
18473. The exploratory command always compares against the checked-in
primary archive. After interruption use a new directory and append
`--resume path/to/partial.jsonl` to the corresponding inference command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python stopping.py learn "$root" > "$root/learn.json"
uv run python stopping.py transfer "$root" > "$root/transfer.json"
uv run python stopping_audit.py "$root" > "$root/audit.json"
uv run python stopping_note.py "$root" > "$root/note.json"
```
