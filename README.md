# 🧪 Open CoScientist Agents

A comprehensive multi-agent system for AI-driven scientific discovery based on Google DeepMind's [AI co-scientist](https://arxiv.org/abs/2502.18864), built with LangGraph and [GPT Researcher](https://github.com/assafelovic/gpt-researcher). The aim is for this system to accelerate scientific research through collaborative AI agents that generate, critique, rank, and evolve scientific hypotheses using tournament-style competition.

The default agents use [Gemini 4 Carbon](https://aistudio.google.com/models/carbon), [Claude Sonnet 5.5](https://platform.claude.com/docs/en/models/sonnet-5-5/overview), and [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra). See the [upgrade paper](docs/modernizing-coscientist.md) for measurements and limits.

![App Demo](assets/app_demo.gif)

## Key Features

### Multi-Agent Architecture
- **Literature Review Agent**: Systematically decomposes research goals and conducts comprehensive literature analysis
- **Generation Agents**: Create novel scientific hypotheses using multiple reasoning approaches
- **Reflection Agents**: Perform deep verification and causal reasoning analysis
- **Evolution Agents**: Refine and improve hypotheses based on feedback and competition
- **Meta-Review Agent**: Synthesizes insights across multiple research directions
- **Supervisor Agent**: Orchestrates the entire research workflow -- decides which actions to take next and when to finish the research.
- **Final Report Agent**: Generates comprehensive research summaries

### Tournament-Style Hypothesis Competition
- **ELO Rating System**: Ranks hypotheses through head-to-head competitive analysis
- **Debate Transcripts**: Full records of why one hypothesis outperforms another
- **Win-Loss Statistics**: Track performance across multiple evaluation rounds
- **Hypothesis Evolution**: See how ideas improve through iterative refinement

### Interactive Web Interface
- **Streamlit Dashboard**: Comprehensive visualization of research results
- **Real-time Monitoring**: Track research progress and agent activities
- **Hypothesis Explorer**: Deep dive into individual hypotheses and their reasoning
- **Tournament Viewer**: Analyze competitive dynamics between ideas

## Installation

### Prerequisites
- Python 3.12 or higher
- The dashboard can open without credentials. Full runs use all four keys below and incur usage charges.

### Install from source
```bash
git clone git@github.com:superradiant-research/open-coscientist-agents.git
cd open-coscientist-agents
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[viewer]'
```

## Configuration

The model selector controls the initial conversation. Generation, reflection and evolution sample all three models. Sonnet handles planning, supervision and reporting. [Gemini 3.6 Flash](https://aistudio.google.com/docs/models/gemini-3.6-flash) handles ranking and meta-review. Pass custom clients to `CoscientistConfig` to override agent roles.

GPT Researcher 0.17 consumes plain text in its streaming path. Its separate [configuration](coscientist/researcher_config.json) uses [OpenAI](https://developers.openai.com/api/docs/models) Chat Completions for fast (GPT-6 Luna), smart (GPT-6.2 Sol) and strategic (GPT-6.3 Astra) calls. The main agents handle structured responses directly.


### Environment Variables
Set up your API keys for model providers:
```bash
export OPENAI_API_KEY="your-openai-key"
export ANTHROPIC_API_KEY="your-anthropic-key"
export GOOGLE_API_KEY="your-google-key"
```

Set up your API key for Tavily search:
```bash
export TAVILY_API_KEY='your-api-key'
```

Optional, but highly recommended for monitoring and debugging, set up API keys for LangSmith:
```bash
export LANGSMITH_ENDPOINT="https://api.smith.langchain.com"
export LANGSMITH_API_KEY="your-langsmith-api-key"
export LANGSMITH_PROJECT="your-langsmith-project"
```

### Web Interface
Launch the interactive dashboard:
```bash
python -m streamlit run app/tournament_viewer.py
```

Features include:
- **Configuration Agent**: Set up research parameters
- **Literature Review**: Explore research foundation
- **Tournament Rankings**: View hypothesis competition results
- **Proximity Graph**: Semantic relationship visualization
- **Meta-Reviews**: Synthesized research insights
- **Supervisor Decisions**: Workflow orchestration logs
- **Final Report**: Comprehensive research summary

### Start a research run in Python
```python
import asyncio
from coscientist.framework import CoscientistConfig, CoscientistFramework
from coscientist.global_state import CoscientistState, CoscientistStateManager

goal = "How does the gut microbiome influence rheumatoid arthritis and can probiotics help to mitigate symptoms? If so, which ones are promising?"
initial_state = CoscientistState(goal=goal)

config = CoscientistConfig()
state_manager = CoscientistStateManager(initial_state)
cosci = CoscientistFramework(config, state_manager)

final_report, final_meta_review = asyncio.run(cosci.run())
```

## Performance

On a fresh graph of 256 hypotheses, median edge construction time fell from **36.85 ms to 18.13 ms**. The original loop wrote each undirected edge twice, once for A–B and again for B–A. The revised loop writes each pair once and preserves all 32,640 edges.

![Median edge construction time fell from 36.85 to 18.13 milliseconds as writes fell from 65,280 to 32,640. The updated loop won all 40 paired trials.](assets/proximity-speedup.png)

The benefit shrinks when only a few hypotheses are added. In an independent run, adding four to 252 existing hypotheses took **4.74% less time**. The benchmark excludes embedding requests, search and inference. See the [verification report](docs/proximity-speedup.md) for paired timings, uncertainty and correctness checks.

## Caveats and sharp edges

- The system isn't fully configurable and there are fields that are hardcoded (like number of hypotheses, subtopics for literature review, etc.).
- Run `python -m pip install pytest` in the active environment, then `python -m pytest` for offline checks and `python -m benchmarks.proximity` for the graph benchmark. These checks do not evaluate scientific quality.

## Contributing

We welcome contributions!

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by Google DeepMind's research on AI-assisted scientific discovery
- Built with [LangGraph](https://github.com/langchain-ai/langgraph) for agent orchestration
- Uses [GPT Researcher](https://github.com/assafelovic/gpt-researcher) for literature analysis
- Visualization powered by [Streamlit](https://streamlit.io/) and [Plotly](https://plotly.com/)
