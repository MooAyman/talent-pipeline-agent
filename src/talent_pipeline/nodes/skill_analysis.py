"""Technical skill analysis node (OpenAI structured comparison)."""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from talent_pipeline.config import get_chat_model
from talent_pipeline.state import PipelineState, SkillAnalysis, SkillComparisonResult

SYSTEM_PROMPT = """You are an ATS technical skill analyst.

Compare the candidate's skills to the job's required skills.

Rules:
1. Identify required / must-have / non-negotiable skills from the job description.
   Ignore "nice to have" / preferred skills when building the required set.
2. matched: required skills the candidate has (case-insensitive; allow close
   synonyms, e.g. "JS" ≈ "JavaScript", "Postgres" ≈ "PostgreSQL").
3. missing: required skills the candidate does not have.
4. additional: candidate skills that are not in the required set.
5. Every required skill must appear in exactly one of matched or missing.
6. Do not invent skills that are not implied by the inputs.
"""


def _compute_score(matched: list[str], missing: list[str]) -> int:
    """Coverage of required skills: matched / (matched + missing) * 100."""
    required_count = len(matched) + len(missing)
    if required_count == 0:
        return 0
    return round(100 * len(matched) / required_count)


def skill_analysis_node(state: PipelineState) -> dict:
    """Compare candidate skills vs job requirements; update skill_analysis."""
    candidate_skills = state.get("skills") or []
    job_description = state.get("job_description", "")

    llm = get_chat_model().with_structured_output(SkillComparisonResult)
    comparison: SkillComparisonResult = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"## Candidate skills\n{candidate_skills}\n\n"
                    f"## Job description\n{job_description}"
                )
            ),
        ]
    )

    analysis = SkillAnalysis(
        matched=comparison.matched,
        missing=comparison.missing,
        additional=comparison.additional,
        score=_compute_score(comparison.matched, comparison.missing),
    )
    return {"skill_analysis": analysis.model_dump()}
