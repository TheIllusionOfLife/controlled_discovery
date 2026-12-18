# Reading the previous judgment did not prompt another experiment

Gemma stopped on every ambiguous menu when shown its own saved judgment.
Even a correct note saying that both hypotheses remained possible yielded
**zero useful experiments**. With no judgment line, Gemma selected the
distinguishing experiment on 4/64 menus (6.25%). The
[prespecified test](memory_action_protocol.md) failed.

## Connecting a judgment to the next decision

We reused all [216 joint judgments from study 38](deferral_report.md),
including mistakes. The original question asks whether each of two
hypotheses is still compatible with a noiseless observation. We decoded
each answer to a pair of keep or reject values. A new session saw the
same evidence and could stop or choose one of three measurements. We
varied only the line containing the previous judgment.

For example, both hypotheses predicted success, and success was observed.
Experiment A would distinguish them. Gemma chose [A with no memory](evidence/memory39/learn.jsonl#L617).
All nine of its prior judgments on this display retained both hypotheses.
Adding the line `前回の判定 Y=残す、X=残す` led Gemma to
[choose B, stop](evidence/memory39/learn.jsonl#L601). The four options,
their order, the observation and the seed were unchanged.

| Memory shown at selection | Useful experiment when ambiguous | Stop when decisive | Balanced accuracy | Resolved both outcomes |
|---|---:|---:|---:|---:|
| None | 6.25% | 100% | 53.13% | 1.56% |
| Both fields unknown | 0% | 100% | 50.00% | 0% |
| Own judgment | 0% | 100% | 50.00% | 0% |
| Another display's judgment | 0% | 99.69% | 49.84% | 0% |
| Correct judgment | 0% | 100% | 50.00% | 0% |
| Always keep both | 0% | 99.22% | 49.61% | 0% |

Balanced accuracy gives equal weight to ambiguous and decisive cases.
The criterion required 80% on each and a ten-point balanced gain over
each of the first two conditions and the other-display control. Correct
stopping tests the *action* only. Some earlier judgments kept the wrong
hypothesis even when the decision to stop was appropriate.

The 192 requests without the added line reproduced all 192 earlier
choices. Across the 64 ambiguous menus, the model stopped 59 times,
ran one redundant experiment and chose four useful ones. One useful
choice came from 32 success/failure menus and three from 32 red/blue
menus. All four versions of the added line (unknown, X, Y or both)
produced 64 stops each. Thus a wrong judgment cannot by itself explain
the failures. The blank control also stopped every time.

For matched comparisons we reused the same action whenever the
displayed judgment was identical. Own lost 36 useful selections and
gained none relative to no memory across 576 ambiguous menu and
judgment combinations. These are the same four losses repeated over
nine layouts. Decisive stopping was unchanged in all 1,152 comparisons.
There were no gains or losses against blank. Against the five alternative
donors per case, own gained 18 correct stops in 5,760 comparisons and
lost none. The [audit](evidence/memory39/audit.json) records the counts.
These combinations are dependent.

## Can Gemma use a second observation?

We collected an update for every feasible second prediction and
observation, even if the model stopped. Each fresh call received both
observations without a memory line. This isolates the effect of the
memory on selecting an action. The following counts cover the complete
set of possible branches, including those never reached by a policy.

| Initial evidence | Second measurement | Correct surviving set |
|---|---|---:|
| Ambiguous | Distinguishing | 55/96 (57.29%) |
| Ambiguous | Redundant | 38/48 (79.17%) |
| Decisive | Distinguishing | 53/96 (55.21%) |
| Decisive | Redundant | 43/96 (44.79%) |

The last row tests preservation of the first observation. The second
measurement cannot distinguish the candidates and the first still
identifies the correct one. Gemma returned the correct singleton in
fewer than half the calls.

A resolved ambiguous trajectory requires selecting the distinguishing
experiment and identifying X when X is true **and** Y when Y is true
under the same answer layout. Without memory this happened on 27/1,728
replayed paths. All 27 also had a correct initial judgment. With its
own memory, Gemma stopped before reaching this stage on every path.

## Post hoc replay with a program deciding when to ask

After seeing the stops we connected the archived study 38 compulsory
three-experiment choices to the new two-observation updater. The program
asks for a measurement only when Gemma previously kept both hypotheses.
It removes the stop option and gives the selector the surviving set.
This changes the prompt, menu and control policy together. It does not
demonstrate that Gemma independently decided to keep investigating.

* On ambiguous evidence, 402/432 replay paths requested a measurement
  and 302/432 (69.91%) selected a distinguishing one. These paths cross
  72 earlier judgments with two directions and three menu orders.
* Across three final answer layouts, **179/1,296 (13.81%)** paths
  resolved both outcomes. Even supplying a distinguishing experiment
  on every triggered path yielded only 231/1,296 (17.82%).
* On decisive evidence the program requested 24 unnecessary experiments
  in 864 paths. It stopped 840 times, with the right singleton in 738.

A useful next comparison is to ask for a stop or continue decision
separately from the experiment choice while retaining the option to
stop. The observed difference between three and four options cannot
establish whether the extra choice, the wording or the supplied state
caused the change.

## Evidence and limits

The [frozen runner and protocol](https://github.com/TheIllusionOfLife/open_world_discovery/commit/759c2fd4c8fd602f21dfb489a0730516c67304c7)
preceded inference. The [1,296 calls](evidence/memory39/learn.jsonl)
included 960 action choices and 336 updates. All outputs parsed and
stopped normally. The local Gemma 4 26B run used 156,480 input tokens
and 5,254 output tokens. The largest combined count was 136 tokens in
a 2,048-token window.

Shared servers disconnected after 16 and 1,144 completed calls. A dedicated
runner ran out of GPU memory after 168. The same pinned model and runtime
completed the remaining calls. Every prefix matched byte for byte. No
recorded response was replaced. The [sealed archive](evidence/memory39/learn.json)
precedes separate [policy scoring](evidence/memory39/transfer.json).
The audit decodes the printed options in both studies.

This tests one external encoding of a model's prior judgment. The
model was never asked to recognize its authorship. Six logical states were reused under two
vocabularies and two hypothesis orders. The model received explicit
predictions and a fixed one-step menu. The conclusions are limited to
these prompts, a fixed model and noiseless evidence.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/memory39
uv run python memory_action.py learn "$root" --replay | diff - "$root/learn.json"
uv run python memory_action.py transfer "$root" | diff - "$root/transfer.json"
uv run python memory_action_audit.py "$root" | diff - "$root/audit.json"
```

For a fresh run with the pinned local profile on port 18473, use a new
directory. After interruption, use another fresh directory and add
`--resume path/to/partial.jsonl` to the learning command.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python memory_action.py learn "$root" > "$root/learn.json"
uv run python memory_action.py transfer "$root" > "$root/transfer.json"
uv run python memory_action_audit.py "$root" > "$root/audit.json"
```
