"""LangGraph assembly for the talent pipeline (Phase 1)."""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from talent_pipeline.nodes.pre_screening import pre_screening_node
from talent_pipeline.nodes.interview import interview_node
from talent_pipeline.nodes.phone_screen import phone_screen_node
from talent_pipeline.nodes.rejection import rejection_node
from talent_pipeline.nodes.ats_payload import ats_payload_node
from talent_pipeline.nodes.skill_analysis import skill_analysis_node
from talent_pipeline.routing import route_after_pre_screening, route_after_skill_analysis
from talent_pipeline.state import PipelineState


def build_graph():
    """Build and compile the Phase 1 pipeline graph."""
    graph = StateGraph(PipelineState)

    graph.add_node("pre_screening", pre_screening_node)
    graph.add_node("interview", interview_node)
    graph.add_node("phone_screen", phone_screen_node)
    graph.add_node("rejection", rejection_node)
    graph.add_node("ats_payload", ats_payload_node)
    graph.add_node("skill_analysis", skill_analysis_node)

    graph.add_edge(START, "pre_screening")
    graph.add_conditional_edges(
        "pre_screening",
        route_after_pre_screening,
        {
            "rejection": "rejection",
            "skill_analysis": "skill_analysis",
        },
    )
    graph.add_conditional_edges(
        "skill_analysis",
        route_after_skill_analysis,
        {
            "interview": "interview",
            "phone_screen": "phone_screen",
            "rejection": "rejection",
        },
    )
    graph.add_edge("rejection", "ats_payload")
    graph.add_edge("interview", "ats_payload")
    graph.add_edge("phone_screen", "ats_payload")
    graph.add_edge("ats_payload", END)

    return graph.compile()


def run_pipeline(resume_text: str, job_description: str) -> dict:
    """Invoke the compiled graph with resume and job description text."""
    app = build_graph()
    final_state = app.invoke(
        {
            "resume_text": resume_text,
            "job_description": job_description,
        }
    )
    return final_state.get("ats_payload", final_state)
