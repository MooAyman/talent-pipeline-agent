"""Rejection node placeholder (Phase 1)."""

from __future__ import annotations

from talent_pipeline.state import PipelineState


def rejection_node(state: PipelineState) -> dict:
    """Set final disposition (Phase 1 wiring)."""
    # `knockout_reason` is already set by the pre-screening node; keep it optional.
    update: dict = {"final_disposition": "Rejected"}
    if state.get("knockout_reason"):
        update["knockout_reason"] = state["knockout_reason"]
    return update
