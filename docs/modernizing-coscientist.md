# What changed when Open CoScientist moved to current models?

**Engineering note · 14 December 2026**

Open CoScientist Agents · July 2025 baseline `a20b018` · Updated implementation `ed8c5e0`

## Abstract

The most consequential change in this upgrade was deciding which work the system should repeat. A new research question deserves a search. A saved report on an unchanged question usually does not. In an offline expansion test, the updated system dispatched one report job where the original code would have dispatched four. A separate optimization cut median graph construction time by 48%. Neither measurement establishes that the hypotheses improved.

## From a research proposal to a testable workflow

The [original Co-Scientist paper](https://arxiv.org/abs/2502.18864v1) proposed spending additional inference time on competing ideas, criticism and refinement. The [July 2025 implementation](https://github.com/superradiant-research/open-coscientist-agents/tree/a20b018300da57a26578f8e7442b890193950afa) used Gemini 2.5 Pro, Claude Sonnet 4 and o3. A tournament selected promising ideas for further review. That design remains useful when a scientist wants several plausible explanations for one observation.

By late 2026, researchers were also asking whether an agent could deliver work another person could check. The October 2026 [SCI-AGENT-EXAM preprint](https://arxiv.org/abs/2610.32441) pairs executable work with written explanations across 120 tasks in 11 fields. This distinction matters for CoScientist. An Elo rating measures which proposal a judge preferred among the candidates it saw. A reproducible prediction requires a separate test against evidence that the judge never saw.

## Engineering changes

The updated generation, reflection and evolution agents draw from [Gemini 4 Carbon](https://aistudio.google.com/models/carbon), [Claude Sonnet 5.5](https://platform.claude.com/docs/en/models/sonnet-5-5/overview) and [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra). Sonnet plans the review, supervises work and writes the report. [Gemini 3.6 Flash](https://aistudio.google.com/docs/models/gemini-3.6-flash) judges matches and summarizes the tournament. Holding the judging model fixed reduces one source of variation but leaves its preferences in every round.

The API contracts have diverged. For example, Sonnet 5.5 rejects temperature settings, and an answer can arrive as several content blocks. Agents now read the text from those blocks. The separate [GPT Researcher](https://pypi.org/project/gpt-researcher/0.17.0/) streaming path concatenates raw content. I chose OpenAI Chat Completions for that path, with Luna for fast calls, Sol for synthesis and Astra for strategic work. This concentrates retrieval-related inference on one provider. The research agents retain all three.

The dashboard can open before credentials are present. Each run reuses its clients. A review waits for both the causal analysis and the evidence search, and a resumed attempt records its outcome separately. Existing checkpoints survive conversation resets and repeated launches.

## Measurements

Tests ran on an Apple Silicon Mac with Python 3.13.12. The graph benchmark used the same installed dependencies for both revisions. It timed edge construction after allocating 256 synthetic vectors of dimension 256, with NumPy seed 42. Each result is the median of ten trials after one warm-up.

| Operation | July code | Updated code |
|---|---:|---:|
| Graph construction | 35.48 ms | 18.30 ms |
| Edge insertions for 256 nodes | 65,280 | 32,640 |
| Report jobs for one expansion fixture | 4 inferred | 1 observed |

The graph now inserts each undirected pair once. Both versions produced 32,640 edges. A smaller incremental test checked every weight against cosine similarity. The expansion fixture started with a saved report for A and received proposals A, B and B. The old loop would visit the saved A plus all three proposals. The updated loop requests only B. Identical wording is the deduplication criterion, so paraphrases can still cause repeat searches.

Seven offline tests covered client construction, structured replies, literature expansion, graph updates, both generation modes and the eight dashboard pages. Each simulated run advanced four proposals through nine matches and returned a report. The benchmark is reproducible with `python -m benchmarks.proximity` from the checkout. For the baseline, use the same benchmark file with the July source and placeholder provider keys to satisfy its import-time checks.

## What remains unmeasured

Provider calls and search results were simulated. The tests establish local execution, leaving account access, live latency, cost and scientific quality unmeasured. Network calls may dominate elapsed time even when local graph construction takes half as long.

A useful next experiment would freeze a literature corpus at a cutoff date, hide later observations and give both systems the same questions and spending limit. Before revealing the outcomes, independent reviewers would score whether each top-ranked prediction specifies a measurable result. The primary outcome would be the fraction of those predictions confirmed by the withheld evidence, reported alongside cost per confirmed prediction.
