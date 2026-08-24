"""Conditional routing helpers for the talent pipeline graph."""

from __future__ import annotations

from talent_pipeline.state import PipelineState


def route_after_pre_screening(state: PipelineState) -> str:
    """Route to rejection on Fail; otherwise continue to skill analysis."""
    status = state.get("pre_screening_status")
    if status == "Fail":
        return "rejection"
    return "skill_analysis"


def route_after_skill_analysis(state: PipelineState) -> str:
    """Route after technical skill analysis based on `skill_analysis.score`."""
    skill_analysis = state.get("skill_analysis") or {}
    score = skill_analysis.get("score")
    if score is None:
        # If we don't have a score, default to rejection.
        return "rejection"

    if score > 80:
        return "interview"
    if 50 <= score <= 80:
        return "phone_screen"
    return "rejection"
