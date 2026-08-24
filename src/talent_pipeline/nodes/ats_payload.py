"""ATS payload node (Phase 1 wiring)."""

from __future__ import annotations

from talent_pipeline.state import PipelineState


def ats_payload_node(state: PipelineState) -> dict:
    """Consolidate state fields into a JSON-serializable ATS payload."""
    payload = {
        "name": state.get("name"),
        "email": state.get("email"),
        "phone": state.get("phone"),
        "years_experience": state.get("years_experience"),
        "skills": state.get("skills") or [],
        "skill_analysis": state.get("skill_analysis"),
        "final_disposition": state.get("final_disposition"),
    }
    return {"ats_payload": payload}

