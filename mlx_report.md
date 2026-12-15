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
