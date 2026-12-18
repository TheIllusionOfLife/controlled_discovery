# Counterexamples helped repair past errors but yielded one extra correct decision

Gemma produced a rule pair consistent with all six practice cases in
**16 of 32 histories** when shown the contradictions, compared with 11
after private review. On unseen combinations the gain was **one decision
out of 64**. Reporting only the number of errors matched the transfer
score. The [prespecified test](revision_protocol.md) failed.

## What was learned?

We reused the [previous study's](induction_report.md) eight environments
and four splits. A procedure succeeds when it chooses an optimal instrument.
Gemma received six requests per history with the successful procedure
(甲 or 乙) or neither. It wrote one pattern per procedure over three binary
fields. For example, `00*` requires the first two fields to be zero and
ignores the third. We supplied this language and an external checker.

All conditions shared the same initial answer. Gemma made two revisions
per condition. The checker kept the first pair that reproduced every
training outcome. A separate process applied the saved rules to two new
requests per history. Missing rules and ambiguous or absent matches
defaulted to self. All 64 decisions count.

| Feedback during revision | Histories with a saved pair / 32 | Correct / 64 | Accuracy | Mean instrument score |
|---|---:|---:|---:|---:|
| Always self | — | 32 | 50.00% | 72.67% |
| Initial only | 9 | 37 | 57.81% | 72.79% |
| Private review | 11 | 37 | 57.81% | 72.79% |
| Error count | 13 | 38 | 59.38% | 72.83% |
| Count and contradictions | 16 | 38 | 59.38% | 73.04% |
| Shortest consistent rules by search | 32 | 64 | 100.00% | 74.85% |

Contradictions gained one decision and lost none against review. They
gained one and lost one against count. Each comparison yielded a strict
win in only one of eight environments. We required at least seven net
gains and six environment wins against each control. The instrument
score uses [the same eight direct choices](evidence/induction34/transfer.json)
for self and recomputes each tool's score on the actual panel. Different
requests carry different costs, so equal action counts can yield different
instrument scores.

## Where did the repairs go?

| Condition | First fits at initial / revision 1 / revision 2 | Fitting proposals at each step | Correct if each proposal were used directly / 64 |
|---|---|---|---|
| Review | 9 / 2 / 0 | 9 / 11 / 11 | 37 / 37 / 38 |
| Count | 9 / 3 / 1 | 9 / 12 / 13 | 37 / 36 / 36 |
| Contradictions | 9 / 5 / 2 | 9 / 13 / 16 | 37 / 36 / 36 |

Every history that passed at least once had a passing final proposal.
A first pass can still be too specific for transfer. Of the seven new
passing histories with contradictions, only one improved on the initial
fallback.

* In [fold 3, environment 4](evidence/revision35/learn.jsonl#L197-L203),
  the checker flagged two errors in `甲=01*, 乙=*10`. Gemma changed 乙
  to `1*0`. Verification now let the pair through. The unchanged 甲
  rule correctly selected 甲 on the new request `011`.
* In [fold 1, environment 2](evidence/revision35/learn.jsonl#L71-L73),
  Gemma narrowed 甲 from `0**` to `000` and retained `乙=111`.
  This eliminated both contradictions. The pair missed both new
  requests, `001` and `101`. The wider pair `00*` and `1*1` explains
  the same six observations and gets both right.

All four model conditions scored 32/32 on self cases. With contradictions,
Gemma got 6/16 on 甲 and 0/16 on 乙. The initial and review conditions
each got 5 and 0, count got 5 and 1. **None** got both sides right on
any of the 16 paired requests where swapping procedure names changed
the correct answer. The shortest-rule search got all 16 pairs right.

## Post hoc analysis of the missed tools

Half of the 26 misses with contradictions came from absent rules. In
the other 13 the needed tool's pattern specified an exact three-bit
request. We asked what would happen if a program dropped as many fixed
positions as possible while preserving all six outcomes, only where
Gemma had already supplied a verified pair. No test outcomes enter this
choice. The [audit](revision_audit.py) requires a unique shortest such
pair and leaves empty memories empty.

| Condition | No saved pair | Too specific | Correct after program simplification / 64 |
|---|---:|---:|---:|
| Initial | 21 | 6 | 43 |
| Review | 19 | 8 | 45 |
| Count | 16 | 10 | 48 |
| Contradictions | 13 | 13 | 51 |

The **51/64 (79.69%)** result depends on an added search step chosen
after observing the failures. It gives no evidence that Gemma learned
to simplify. This family rewards the shortest consistent rule in every
history. In 24 of 32 histories multiple pairs fit exactly but disagree
on the test. Even choosing uniformly among all fits, using exhaustive
search in every history, averages 48/64. A useful next test would ask
Gemma to remove redundant conditions itself and include environments
where a narrower rule is correct. Additional observations may be needed
to distinguish equally consistent explanations.

## Evidence and limits

The [runner and protocol](https://github.com/TheIllusionOfLife/open_world_discovery/commit/041d9b37e6e2c3277dd24ed07b955e5238cccdb8)
were frozen before inference. The first dedicated server ran out of GPU
memory before returning an answer. The shared local server returned 134
answers before disconnecting. A dedicated server completed the remaining
90 using the same pinned Gemma 4 26B and Ollama profile. The completed
prefix matched byte for byte. No recorded answer was replaced.

All [224 calls](evidence/revision35/learn.jsonl) parsed and none were
truncated. Total usage was 50,720 input and 3,650 output tokens. The
largest input plus output was 287 tokens within a 2,048-token window.
The [verified archive](evidence/revision35/learn.json), [transfer decisions](evidence/revision35/transfer.json)
and [audit](evidence/revision35/audit.json) retain the failed conditions.

This comparison isolates feedback within a supplied rule language and
external execution system. The change from prose notes in study 34
also changed representation, inputs, verification and execution. The
studies cannot attribute a difference to verification alone. The folds
and label swaps are dependent, all from one finite family. We tested
neither weight updates nor independent discovery of the representation.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/revision35
uv run python revision.py learn "$root" --replay | diff - "$root/learn.json"
uv run python revision.py transfer "$root" | diff - "$root/transfer.json"
uv run python revision_audit.py "$root" | diff - "$root/audit.json"
```

For fresh inference, run the pinned local profile on port 18473 and use
a new directory. After a transport interruption, use another new directory
and add `--resume path/to/partial.jsonl` to the learning command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python revision.py learn "$root" > "$root/learn.json"
uv run python revision.py transfer "$root" > "$root/transfer.json"
uv run python revision_audit.py "$root" > "$root/audit.json"
```
