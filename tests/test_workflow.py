"""Offline integration checks with structured model replies."""
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, Mock, mock_open

import numpy as np
import pytest
from langchain_core.messages import AIMessage
from sklearn.metrics.pairwise import cosine_similarity

from coscientist import (
    CoscientistConfig,
    CoscientistFramework,
    CoscientistState,
    CoscientistStateManager,
    literature_review_agent as literature,
    reflection_agent as reflection,
)
from coscientist.configuration_agent import ConfigurationChatManager
from coscientist.models import FAST, RESEARCH_MODELS
from coscientist.proximity_agent import ProximityGraph


def reply(text):
    return AIMessage(content=[{"type": "text", "text": text}])


def fixed(text):
    return Mock(invoke=lambda _: reply(text))


def test_models(monkeypatch):
    for name in ("GOOGLE", "OPENAI", "ANTHROPIC", "TAVILY"):
        monkeypatch.setenv(name + "_API_KEY", "offline")
    config = CoscientistConfig()
    assert tuple(config.generation_agent_llms) == RESEARCH_MODELS
    assert config.meta_review_agent_llm.model.endswith(FAST)
    assert config.supervisor_agent_llm is config.final_report_agent_llm
    assert config.reflection_agent_llms is not config.generation_agent_llms
    from gpt_researcher import GPTResearcher
    from gpt_researcher.llm_provider import GenericLLMProvider

    path = Path(literature.__file__).with_name("researcher_config.json")
    cfg = GPTResearcher(query="test", config_path=str(path)).cfg
    for role in ("fast", "smart", "strategic"):
        provider, model = getattr(cfg, role + "_llm").split(":")
        client = GenericLLMProvider.from_provider(provider, model=model, **cfg.llm_kwargs)
        assert client.llm.model_name == model
        assert client.llm.temperature is None


def test_block_chat():
    chat = ConfigurationChatManager(fixed("FINAL GOAL: optics"), "light")
    assert chat.get_refined_goal() == "optics"


def test_expand(monkeypatch):
    worker = AsyncMock(return_value="new report")
    monkeypatch.setattr(literature, "_write_subtopic_report", worker)
    model = fixed("### Subtopic 1\nA\n### Subtopic 2\nB\n### Subtopic 3\nB")
    result = asyncio.run(literature.build_literature_review_agent(model).ainvoke(
        dict(goal="optics", max_subtopics=3, subtopics=["A"], subtopic_reports=["saved"])
    ))
    assert result["subtopics"] == ["A", "B"]
    assert result["subtopic_reports"] == ["saved", "new report"]
    worker.assert_awaited_once_with("B", "optics")


def test_incremental_edges():
    graph = ProximityGraph()
    vectors = np.random.default_rng(8).normal(size=(10, 8))
    for i, vector in enumerate(vectors):
        graph.graph.add_node(i, embedding=vector)
        if i in (0, 3, 9):
            graph.update_edges()
    expected = cosine_similarity(vectors)
    assert graph.graph.number_of_edges() == 45
    for i, j, weight in graph.graph.edges(data="weight"):
        assert weight == pytest.approx(expected[i, j])
    assert len(graph.get_pruned_graph(1.1)) == 10
    assert graph.get_pruned_graph(1.1).number_of_edges() == 0


@pytest.mark.parametrize("mode", ["independent", "collaborative"])
def test_offline_run(monkeypatch, mode):
    research = AsyncMock(return_value="checked")
    with monkeypatch.context() as init:
        init.setattr(Path, "mkdir", Mock())
        init.setattr("builtins.open", mock_open())
        state = CoscientistState("offline optics fixture")
    monkeypatch.setattr(literature, "_write_subtopic_report", AsyncMock(return_value="source"))
    monkeypatch.setattr(reflection, "_write_assumption_research_report", research)
    monkeypatch.setattr(CoscientistFramework, "list_generation_modes", lambda _: [mode])
    monkeypatch.setattr(CoscientistState, "save", lambda _: None)

    def review(prompt):
        if "FINAL EVALUATION:" in prompt:
            return reply("FINAL EVALUATION: PASS")
        if "assumption analyzer" in prompt:
            return reply("1. **Light**\n- Fixed angle")
        return reply("causal explanation")

    config = CoscientistConfig(
        literature_review_agent_llm=fixed("### Subtopic 1\nLight"),
        generation_agent_llms={"test": fixed(
            "#FINAL REPORT#\n# Hypothesis\nRefraction\n# Predictions\n1. Bending\n# Assumptions\n1. Light"
        )},
        reflection_agent_llms={"test": Mock(invoke=review)},
        evolution_agent_llms={},
        meta_review_agent_llm=fixed("WINNER: 1"),
        supervisor_agent_llm=fixed("DECISION: finish\nREASONING: done"),
        final_report_agent_llm=fixed("report"),
        proximity_agent_embedding_model=Mock(embed_query=lambda _: [1.0, 0.0]),
        specialist_fields=["optics"],
    )
    system = CoscientistFramework(config, CoscientistStateManager(state))
    assert asyncio.run(system.run()) == ("report", "WINNER: 1")
    assert research.await_count == 4
    assert len(state.tournament.match_history) == 9
