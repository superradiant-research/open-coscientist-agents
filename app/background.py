import asyncio
import json
from time import time_ns

from portalocker import Lock
from portalocker.exceptions import AlreadyLocked

from coscientist.framework import CoscientistConfig, CoscientistFramework
from coscientist.global_state import CoscientistState, CoscientistStateManager


def _lock(goal):
    directory = CoscientistState.goal_directory(goal)
    directory.parent.mkdir(parents=True, exist_ok=True)
    return Lock(directory.with_suffix(".lock"), mode="a", timeout=0, fail_when_locked=True)


def coscientist_process_target(goal: str, resume: bool = False):
    """Keep attempts separate so a prior error cannot mask a successful resume."""
    with _lock(goal):
        if resume:
            state = CoscientistState.load_latest(goal=goal)
            if state is None:
                raise ValueError("No saved checkpoint")
        else:
            state = CoscientistState(goal=goal)
            state.save()  # Even a failure during setup can be resumed.
        directory = CoscientistState.goal_directory(goal)
        result = directory / f"attempt-{time_ns()}.json"
        try:
            config = CoscientistConfig()
            system = CoscientistFramework(config, CoscientistStateManager(state))
            asyncio.run(system.run())
            status = "done"
        except Exception as exc:
            status = f"error: {exc}"
        with result.open("x", encoding="utf-8") as stream:
            json.dump(status, stream)


def check_coscientist_status(goal: str) -> str:
    directory = CoscientistState.goal_directory(goal)
    if not directory.exists():
        return "idle"
    try:
        with _lock(goal):
            latest = max(directory.glob("attempt-*.json"), default=None)
            if latest is not None:
                return json.loads(latest.read_text(encoding="utf-8"))
            return "idle"
    except AlreadyLocked:
        return "running"


def get_coscientist_results(goal: str) -> tuple[str, str]:
    """Gets the results from a completed Coscientist run."""
    state = CoscientistState.load_latest(goal=goal)
    if state and state.final_report and state.meta_reviews:
        # These are TypedDicts, access by key.
        final_report_text = state.final_report.get(
            "result", "Final report not generated."
        )
        meta_review_text = state.meta_reviews[-1].get(
            "result", "Meta review not generated."
        )
        return final_report_text, meta_review_text
    return "Results not found.", "Results not found."
