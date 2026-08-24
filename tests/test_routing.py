"""Tests for talent pipeline conditional routing paths."""

from __future__ import annotations

import pytest

from talent_pipeline.graph import build_graph
from talent_pipeline.routing import route_after_pre_screening, route_after_skill_analysis


# --- Routing helpers (no OpenAI) ---


def test_route_after_pre_screening_fail():
    assert route_after_pre_screening({"pre_screening_status": "Fail"}) == "rejection"


def test_route_after_pre_screening_pass():
    assert route_after_pre_screening({"pre_screening_status": "Pass"}) == "skill_analysis"


@pytest.mark.parametrize(
    "score,expected",
    [
        (81, "interview"),
        (100, "interview"),
        (80, "phone_screen"),
        (50, "phone_screen"),
        (65, "phone_screen"),
        (49, "rejection"),
        (0, "rejection"),
    ],
)
def test_route_after_skill_analysis(score: int, expected: str):
    state = {"skill_analysis": {"score": score}}
    assert route_after_skill_analysis(state) == expected


# --- Full graph paths with mocked LLM nodes ---


def _pass_pre_screening(_state: dict) -> dict:
    return {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1-555-0100",
        "years_experience": 6.0,
        "skills": ["Python", "FastAPI", "PostgreSQL"],
        "pre_screening_status": "Pass",
        "knockout_reason": None,
    }


def _fail_pre_screening(_state: dict) -> dict:
    return {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1-555-0100",
        "years_experience": 2.0,
        "skills": ["Python"],
        "pre_screening_status": "Fail",
        "knockout_reason": "Below minimum years of experience",
    }


def _skill_analysis_with_score(score: int):
    def _node(_state: dict) -> dict:
        return {
            "skill_analysis": {
                "matched": ["Python"],
                "missing": [],
                "additional": [],
                "score": score,
            }
        }

    return _node


def _run_graph(monkeypatch, pre_screening, skill_analysis) -> dict:
    monkeypatch.setattr("talent_pipeline.graph.pre_screening_node", pre_screening)
    monkeypatch.setattr("talent_pipeline.graph.skill_analysis_node", skill_analysis)
    app = build_graph()
    return app.invoke(
        {
            "resume_text": "resume",
            "job_description": "job",
        }
    )


def test_prescreen_fail_routes_to_rejected(monkeypatch):
    def skill_should_not_run(_state):
        raise AssertionError("skill_analysis must not run when pre-screening fails")

    state = _run_graph(monkeypatch, _fail_pre_screening, skill_should_not_run)

    assert state["final_disposition"] == "Rejected"
    assert state["ats_payload"]["final_disposition"] == "Rejected"


def test_prescreen_pass_score_above_80_routes_to_interview(monkeypatch):
    state = _run_graph(monkeypatch, _pass_pre_screening, _skill_analysis_with_score(90))

    assert state["final_disposition"] == "Interview"
    assert state["ats_payload"]["final_disposition"] == "Interview"


def test_prescreen_pass_score_50_to_80_routes_to_phone_screen(monkeypatch):
    state = _run_graph(monkeypatch, _pass_pre_screening, _skill_analysis_with_score(65))

    assert state["final_disposition"] == "Phone Screen"
    assert state["ats_payload"]["final_disposition"] == "Phone Screen"


def test_prescreen_pass_score_below_50_routes_to_rejected(monkeypatch):
    state = _run_graph(monkeypatch, _pass_pre_screening, _skill_analysis_with_score(30))

    assert state["final_disposition"] == "Rejected"
    assert state["ats_payload"]["final_disposition"] == "Rejected"
