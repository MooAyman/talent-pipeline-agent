""" Structured Pydantic models and Shared pipeline state. """

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class CandidateProfile(BaseModel):
    """Structured candidate fields extracted from a resume."""

    name: str = Field(description="Full name of the candidate")
    email: str = Field(description="Email address")
    phone: str = Field(description="Phone number")
    years_experience: float = Field(
        description="Total years of relevant professional experience"
    )
    skills: list[str] = Field(
        default_factory=list,
        description="List of technical and professional skills",
    )


class PreScreeningResult(BaseModel):
    """LLM structured output for ingestion and pre-screening."""

    candidate: CandidateProfile
    pre_screening_status: Literal["Pass", "Fail"] = Field(
        description="Pass if knockout rules are met; Fail otherwise"
    )
    knockout_reason: Optional[str] = Field(
        default=None,
        description="Short explanation when status is Fail; null when Pass",
    )


class SkillAnalysis(BaseModel):
    """Skill comparison between candidate and job requirements."""

    matched: list[str] = Field(
        default_factory=list,
        description="Required job skills the candidate has",
    )
    missing: list[str] = Field(
        default_factory=list,
        description="Required job skills the candidate lacks",
    )
    additional: list[str] = Field(
        default_factory=list,
        description="Candidate skills not required by the job",
    )
    score: int = Field(
        # only use greater than or equal to 0, less than or equal to 100
        ge=0,
        le=100,
        description="Match score from 0 to 100 based on required-skill coverage",
    )


class SkillComparisonResult(BaseModel):
    """LLM structured output for skill matching (score computed in code not in LLM)."""

    matched: list[str] = Field(
        default_factory=list,
        description="Required job skills present on the candidate profile",
    )
    missing: list[str] = Field(
        default_factory=list,
        description="Required job skills absent from the candidate profile",
    )
    additional: list[str] = Field(
        default_factory=list,
        description="Candidate skills that are not required by the job",
    )







class PipelineState(TypedDict, total=False):
    """Shared LangGraph state passed between nodes."""

    resume_text: str
    job_description: str

    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    years_experience: Optional[float]
    skills: list[str]

    pre_screening_status: Optional[Literal["Pass", "Fail"]]
    knockout_reason: Optional[str]

    skill_analysis: Optional[dict]

    final_disposition: Optional[str]
    ats_payload: Optional[dict]
