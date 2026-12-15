# Why building a fresh CoScientist graph takes about half the time

**Verification note · 14 December 2026 · Apple M1 Pro**

The original measurement of 35.48 to 18.30 milliseconds holds up. Two further experiments found **49.47% and 50.41% less time** to build the edges of a fresh 256-node graph. Both favored the revised code in 40 of 40 comparisons. The saving is about 17–19 milliseconds per build. Neither experiment measured model inference, search, embedding requests or a complete research run.

![A fresh 256-node graph took 36.85 ms before the change and 18.13 ms afterward. Edge writes dropped from 65,280 to 32,640.](../assets/proximity-speedup.png)

The bars show the median time for each version. The footer shows the median percentage saved within each pair of trials. The small grids illustrate the loop on eight nodes. Each colored square represents a write, and the blank diagonal excludes self-pairs. The counts beside the grids come from the full 256-node benchmark.

## What the code stopped doing

A similarity graph is undirected. If the old loop visited A and B, it wrote the edge A–B. Later it visited B and A and updated the same edge a second time. The graph looked correct either way, so counting final edges alone missed the redundant work.

The [revised loop](../coscientist/proximity_agent.py) starts at column `i + 1` within a single batch. Every pair gets one write. For 256 nodes the original loop made 256 × 255 = 65,280 calls to `add_edge`. The new loop makes 32,640. Both versions still compute a full cosine matrix and take quadratic time for a fresh graph.

A second change passes one set of vectors to [scikit-learn’s cosine similarity function](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html) when comparing a batch with itself. This lets the implementation reuse normalized vectors. To distinguish the two effects, I exchanged only the insertion loops between the pinned revisions in memory and timed all four combinations in balanced order.

| Fresh 256-node build | Median ms | Calls to add_edge |
|---|---:|---:|
| July implementation | 36.85 | 65,280 |
| Revised cosine calculation alone | 37.39 | 65,280 |
| Revised insertion loop alone | 17.18 | 32,640 |
| Both changes as shipped | 18.13 | 32,640 |

**The loop change alone reproduced the gain.** Reusing normalized vectors showed no additional benefit at this size. These timings do not establish that reuse is harmful in other workloads.

## When the benefit shrinks

For *k* connected nodes and *m* additions, both versions must write *km* edges between the two groups. The saving applies only to pairs within the new batch, or *m(m − 1)/2* writes. Adding a single node saves zero writes.

| Existing + new | Old → updated, median ms | Median paired reduction | 95% interval | Faster pairs |
|---|---:|---:|---:|---:|
| 0 + 4 | 0.408 → 0.309 | 28.78% | −54.88 to 65.19% | 21/40 |
| 24 + 2 | 0.442 → 0.382 | 15.58% | 7.63 to 20.05% | 37/40 |
| 0 + 24 | 0.735 → 0.427 | 42.06% | 10.48 to 57.27% | 40/40 |
| 0 + 128 | 9.358 → 6.167 | 34.38% | 33.60 to 36.37% | 40/40 |
| 0 + 256 | 36.850 → 18.127 | 50.41% | 49.53 to 52.08% | 40/40 |

The framework starts with four proposals and normally generates two more at a time. The four-node result was sensitive to which version ran first and is inconclusive. Adding two to 24 saved just one write, from 50 to 49. The measured gap of 0.06 ms includes setup inside the method and should not be attributed entirely to that one write.

An independent subagent used four warm-up pairs and alternated old-first and new-first across 40 measured pairs. Its fresh 256-node medians were 34.65 and 17.69 ms, with a paired reduction of 49.47% (95% interval 47.74–50.31%). Reversing execution order gave nearly identical reductions of 49.47% and 49.44%. Adding four to 20 saved 16.33%, while adding four to 252 saved 4.74% (29/40 wins). These are separate runs on the same machine.

## Reproducing the chart

The [plotting script](../benchmarks/plot_proximity.py) reads the [saved samples](../benchmarks/proximity-results.json) and calculates the medians and paired reduction directly. From the repository root in an environment with Pillow 10 or newer and Helvetica Neue or DejaVu Sans, run `python -m benchmarks.plot_proximity chart.png`. Choose a new filename for each export.

## Correctness and reproduction

A second subagent instrumented edge writes and compared adjacency, attributes and pruned edges across incremental stages, including zero, repeated and opposite vectors. The largest absolute weight difference was 4.44 × 10⁻¹⁶. Floating-point rounding can matter at an exact pruning threshold. Outside the timed path, the revised pruning helper drops custom graph-wide metadata, and an empty graph now reports mean similarity zero instead of NaN.

Run `python -m benchmarks.verify_proximity` from the repository root with project dependencies installed and both commits available. The [benchmark](../benchmarks/verify_proximity.py) loads the graph modules from `a20b018` and `ed8c5e0` in one interpreter. The [raw results](../benchmarks/proximity-results.json) include nanosecond samples, execution order, version information and write counts for the table and loop experiment. The independent subagent reported summary statistics separately.

The harness uses Python 3.13.12, NumPy 2.5.5, NetworkX 3.7 and scikit-learn 1.10.0. It generates 256-dimensional normal vectors with seed 42, limits numerical libraries to one thread, and verifies adjacency within 10⁻¹² before timing. Each trial starts from a fresh fixture. Preparing existing edges and inserting nodes are outside the timer. Garbage collection runs before each round and is disabled during it. Every version occupies each execution position equally often.

The percentage is the median of 40 individual values of `100 × (1 − updated time / old time)`. It can differ from the reduction calculated using the two column medians. Intervals use the 2.5th and 97.5th percentiles of 10,000 bootstrap resamples of paired reductions. They describe variation within one session. A claim about overall research time would require timing comparable complete runs.
