# Gemma 4 26B on MLX and Ollama

The [comparison protocol](mlx_protocol.md) reuses the original panels on the same Apple M2 Pro. See the [MLX recordings](evidence/gemma26-mlx/) and [Ollama report](replication_report.md). These observations compare two configurations of the same model family. They cannot isolate the effect of a particular inference engine.

## Did a peer improve the frozen method?

The initial MLX method predicted 75.75% of unseen target bits correctly. The method learned with a different-history peer reached 75.50%, tying both private reflection and replay. The primary contrast favored different over matching experience by 1.25 percentage points. This came entirely from one block in which both arms declined.

| Test condition | MLX accuracy | MLX information (bits) | Ollama accuracy |
|---|---:|---:|---:|
| Initial | 75.75% | 1.696 | 71.50% |
| Private reflection | 75.50% | 1.714 | 71.25% |
| Peer with memory reset | 74.25% | 1.696 | 72.25% |
| Same practice tasks | 74.25% | 1.696 | 71.50% |
| Different practice tasks | 75.50% | 1.714 | 71.50% |
| Replayed advice | 75.50% | 1.714 | 71.50% |
| Initial plus raw records | 78.50% | 1.787 | 74.50% |
| Seeded random | 80.00% | 1.748 | 80.00% |
| Balanced split | 78.00% | 1.996 | 78.00% |

On MLX, 19/150 development trials changed the ordered pair and 9/150 changed the set of experiments. Ollama changed 47 and 42 respectively. Of 50 MLX proposals, five won, 42 tied and three lost. All five wins came in episode two of block 101 and all gained only one of 24 development predictions. In that block, initial test accuracy was 67.50%. Different and matching peer histories fell to 66.25% and 60.00%.

The [five paired differences](evidence/gemma26-mlx/results.json) were 0, +6.25, 0, 0 and 0 percentage points (sample SD 2.80, two-sided sign p = 1 with one non-tie). Between these two arms only two of 50 test tasks had different probe sequences. Neither backend passed the original peer criterion. Raw records improved over the MLX initial method in four blocks and declined in one, averaging +2.75 points. This control retained the underlying records at test time. The performance gain could reflect context, including presentation effects, and does not demonstrate a transferable procedure.

## Did the known instruction work?

The fixed panel contains eight underlying menus presented with counterbalanced labels, display and schema orders under three instructions. All 192 prompts, seeds and allowed letter sequences match the Ollama recording.

| Instruction | MLX optimal | Ollama optimal | MLX mean regret (bits) |
|---|---:|---:|---:|
| Initial goal | 4/64 | 2/64 | 0.282 |
| Abstract information principle | 6/64 | 0/64 | 0.261 |
| Count both outcomes and minimize imbalance | 12/64 | 12/64 | 0.197 |

The concrete instruction cut MLX regret by 0.085 bits but missed the 32/64 required optimal choices. MLX selected the first displayed option 121/192 times, compared with 82/192 on Ollama. Changing only the display altered 76/96 MLX choices. Changing only the enum order altered 3/96. The two configurations agreed on 107/192 choices. The MLX decoder constrains the answer to one quoted letter without optional whitespace. Differences could reflect quantization, tokenization, numerical effects or the decoder.

## Did private feedback produce portable scoring rules?

The [procedure study](procedure_protocol.md) supplies counts to an interpreter and asks the model to write a scoring expression. Higher information indicates better discrimination of candidate laws. Correct predictions also depend on which laws disagree on the unseen targets.

| MLX condition | Valid rules | Information (bits) | Accuracy | Accuracy over all true laws |
|---|---:|---:|---:|---:|
| No rewards | 11/12 | 1.571 | 74.24% | 74.12% |
| Private feedback | 6/12 | 1.628 | 75.29% | 75.11% |
| Matching advice | 4/12 | 1.673 | 75.55% | 75.31% |
| Complementary advice | 6/12 | 1.603 | 75.52% | 74.83% |
| First available | — | 1.696 | 76.20% | 75.94% |
| Balanced split | — | 1.988 | 74.22% | 74.43% |

| MLX paired contrast | Mean bits ± sample SD | Wins / ties / losses | Two-sided sign p | Accuracy change (points) |
|---|---:|---:|---:|---:|
| Private vs no rewards | +0.056 ± 0.348 | 5 / 3 / 4 | 1.000 | +1.06 |
| Complementary vs matching | −0.070 ± 0.176 | 2 / 3 / 7 | 0.180 | −0.03 |
| Complementary vs private | −0.025 ± 0.185 | 2 / 5 / 5 | 0.453 | +0.23 |

The private comparison exceeded the 0.05-bit threshold and had positive mean accuracy, but required nine wins. The [Ollama result](replication_report.md) reached nine with +0.189 bits. Neither social contrast passed on MLX. The unit is a block of 64 transfer tasks. Averaging over the eight possible true laws checks sensitivity without adding blocks.

Only one rewarded MLX rule matched the balanced-split ranking over all possible splits with one to eight survivors. Two unrewarded rules also matched. The rewarded rule came from block 8, which contributed +0.707 bits to that block's contrast. The other eleven blocks averaged −0.003 bits. This is a post-hoc diagnostic of concentration, with all blocks retained in the primary result.

**Output validity matters.** Fifteen of 48 MLX rules reached the token cap and six more failed the arithmetic grammar. Ollama had seven capped and three other invalid rules. The prespecified first-available fallback outperformed all learned conditions on MLX prediction accuracy. In the six pairs where both private and unrewarded expressions were valid, the mean information difference was −0.089 bits. Selecting by validity can bias this estimate. A useful next experiment would constrain the arithmetic syntax identically across configurations and vary the hidden objective to test whether rewards change what the model learns.

## Timings on the M2 Pro

| Panel | Calls | MLX seconds | Ollama seconds |
|---|---:|---:|---:|
| Peer-learning pilot | 1,640 | 1,882.12 | 1,406.44 |
| Fixed calibration | 192 | 214.31 | 136.48 |
| Arithmetic rules | 96 | 215.46 | 126.69 |
| Total | 1,928 | 2,311.89 | 1,669.61 |

MLX took 38.5% longer in the sum of measured call durations. Loading the MLX model took a separate 4.25 seconds after checksum verification. The first synchronized call is included. Ollama times come from the previous run's server response durations. There is no separate comparable cold-start measurement. The runs occurred at different times. The two configurations used 335,485 vs 335,157 input tokens and 14,229 vs 14,310 output tokens respectively.

The cleanest speed comparison uses the 192 fixed prompts. Both configurations processed 34,176 input tokens. MLX returned 768 tokens and Ollama returned 772. MLX was slower on all 192 paired calls with a median of 1.113 seconds against 0.714. Short constrained responses dominate this workload. The result does not predict throughput on long completions.

### Secondary cache check

A [separate MLX pass](evidence/gemma26-mlx/cached.jsonl) over the same prompts built three instruction prefixes and reused 16,821 input tokens. Timing includes building the prefixes. Elapsed call time fell from 214.31 to 144.12 seconds (32.8% less), still above Ollama's 136.48. Cached MLX was faster than uncached MLX on 189/192 calls.

The two MLX passes agreed on 178/192 choices. With concrete instructions the optimum was chosen 10/64 times with the cache versus 12/64 originally. Different evaluation paths can change numerical results, but this experiment does not establish why these 14 choices differed. The cached pass is excluded from the learning analysis. Keep cache policy fixed within a study.

**Decision.** Use Ollama for this short-response workload on this machine. Interpret the earlier private-feedback result as sensitive to the tested configuration. Neither system established an advantage from access to a peer with different experience. These panels do not test Blueprint A.

[Full results and timing](evidence/gemma26-mlx/summary.json) · [Offline replay and live inference](mlx_protocol.md#reproduction)
