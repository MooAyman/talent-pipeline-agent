"""Phone screen node placeholder (Phase 1 wiring only)."""

from __future__ import annotations

from talent_pipeline.state import PipelineState


def phone_screen_node(state: PipelineState) -> dict:
    """Set final disposition (Phase 1 wiring)."""
    return {"final_disposition": "Phone Screen"}

