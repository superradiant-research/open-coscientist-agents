"""Exercise the optional dashboard without opening any saved research."""
from pathlib import Path

import pytest

from coscientist import global_state
from coscientist.models import RESEARCH_MODELS


def test_viewer_pages(monkeypatch):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    app = Path(__file__).resolve().parents[1] / "app"
    monkeypatch.syspath_prepend(str(app))
    monkeypatch.setattr(global_state.CoscientistState, "list_all_goals", lambda: [])
    for key in ("OPENAI_API_KEY", "GOOGLE_API_KEY", "ANTHROPIC_API_KEY", "TAVILY_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    viewer = AppTest.from_file(str(app / "tournament_viewer.py")).run(timeout=30)
    assert not viewer.exception
    assert viewer.selectbox[0].options == list(RESEARCH_MODELS)
    for page in viewer.sidebar.selectbox[0].options[1:]:
        viewer.sidebar.selectbox[0].select(page).run(timeout=15)
        assert not viewer.exception, page
