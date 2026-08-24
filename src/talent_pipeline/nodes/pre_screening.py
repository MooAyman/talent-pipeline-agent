"""Initial ingestion and pre-screening node (OpenAI structured output)."""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from talent_pipeline.config import get_chat_model
from talent_pipeline.state import PipelineState, PreScreeningResult

SYSTEM_PROMPT = """You are an ATS pre-screening assistant.

Extract candidate fields from the resume, then apply knockout rules
derived from the job description.

Knockout rules (simple and clear):
1. Minimum years of experience: if the JD states a minimum (e.g. "5+ years",
   "at least 3 years"), the candidate's years_experience must meet or exceed it.
   If no minimum is stated, treat this rule as passed.
2. Explicitly required skills: skills the JD marks as required / must-have /
   non-negotiable. The candidate must have each of those skills
   (case-insensitive, allow close synonyms like "JS" ≈ "JavaScript").
   Soft preferences or "nice to have" skills do NOT count as knockouts.

Set pre_screening_status to "Pass" only if both rules pass; otherwise "Fail".
When Fail, set knockout_reason to a short explanation. When Pass, set it to null.
"""


def pre_screening_node(state: PipelineState) -> dict:
    """Extract candidate profile and run knockout pre-screening via OpenAI."""
    resume_text = state.get("resume_text", "")
    job_description = state.get("job_description", "")

    llm = get_chat_model().with_structured_output(PreScreeningResult)
    result: PreScreeningResult = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"## Resume\n{resume_text}\n\n"
                    f"## Job Description\n{job_description}"
                )
            ),
        ]
    )

    candidate = result.candidate
    return {
        "name": candidate.name,
        "email": candidate.email,
        "phone": candidate.phone,
        "years_experience": candidate.years_experience,
        "skills": candidate.skills,
        "pre_screening_status": result.pre_screening_status,
        "knockout_reason": result.knockout_reason,
    }
