"""Streamlit UI for the Automated Talent Pipeline Agent."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from talent_pipeline.graph import run_pipeline  # noqa: E402

SAMPLE_RESUME = ROOT / "data" / "sample_resume.txt"
SAMPLE_JOB = ROOT / "data" / "sample_job_description.txt"

DISPOSITION_COLORS = {
    "Interview": "#0f7b4c",
    "Phone Screen": "#b45309",
    "Rejected": "#b42318",
}


def _init_state() -> None:
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = ""
    if "job_text" not in st.session_state:
        st.session_state.job_text = ""


def _load_samples() -> None:
    st.session_state.resume_text = SAMPLE_RESUME.read_text(encoding="utf-8")
    st.session_state.job_text = SAMPLE_JOB.read_text(encoding="utf-8")


def _on_resume_upload() -> None:
    uploaded = st.session_state.get("resume_upload")
    if uploaded is not None:
        st.session_state.resume_text = uploaded.getvalue().decode("utf-8")


def _on_job_upload() -> None:
    uploaded = st.session_state.get("job_upload")
    if uploaded is not None:
        st.session_state.job_text = uploaded.getvalue().decode("utf-8")


def _render_disposition(disposition: str | None) -> None:
    label = disposition or "Unknown"
    color = DISPOSITION_COLORS.get(label, "#334155")
    st.markdown(
        f"""
        <div style="
            background:{color};
            color:white;
            padding:0.85rem 1.1rem;
            border-radius:0.6rem;
            font-size:1.25rem;
            font-weight:600;
            margin:0.5rem 0 1rem 0;
        ">
            Final disposition: {label}
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Talent Pipeline Agent",
        page_icon="📋",
        layout="wide",
    )
    _init_state()

    st.title("Automated Talent Pipeline Agent")
    st.caption("Paste a resume and job description. The LangGraph pipeline returns an ATS payload and hiring disposition.")

    left, right = st.columns(2)
    with left:
        st.subheader("Resume")
        st.file_uploader(
            "Upload .txt",
            type=["txt"],
            key="resume_upload",
            on_change=_on_resume_upload,
        )
        st.text_area("Resume text", height=280, key="resume_text", label_visibility="collapsed")

    with right:
        st.subheader("Job description")
        st.file_uploader(
            "Upload .txt",
            type=["txt"],
            key="job_upload",
            on_change=_on_job_upload,
        )
        st.text_area("Job description text", height=280, key="job_text", label_visibility="collapsed")

    actions = st.columns([1, 1, 4])
    with actions[0]:
        st.button("Load samples", use_container_width=True, on_click=_load_samples)
    with actions[1]:
        run_clicked = st.button("Run pipeline", type="primary", use_container_width=True)

    if run_clicked:
        resume = st.session_state.resume_text.strip()
        job = st.session_state.job_text.strip()
        if not resume or not job:
            st.error("Provide both a resume and a job description.")
            return

        with st.spinner("Running pipeline…"):
            try:
                result = run_pipeline(resume_text=resume, job_description=job)
            except Exception as exc:
                st.error(str(exc))
                return

        _render_disposition(result.get("final_disposition"))

        info_cols = st.columns(4)
        info_cols[0].metric("Name", result.get("name") or "—")
        info_cols[1].metric("Email", result.get("email") or "—")
        info_cols[2].metric("Phone", result.get("phone") or "—")
        years = result.get("years_experience")
        info_cols[3].metric("Years of experience", years if years is not None else "—")

        skills = result.get("skills") or []
        st.markdown("**Extracted skills**")
        st.write(", ".join(skills) if skills else "—")

        analysis = result.get("skill_analysis") or {}
        if analysis:
            score = analysis.get("score")
            st.metric("Skill match score", f"{score}/100" if score is not None else "—")
            match_cols = st.columns(3)
            match_cols[0].markdown("**Matched**")
            match_cols[0].write(analysis.get("matched") or [])
            match_cols[1].markdown("**Missing**")
            match_cols[1].write(analysis.get("missing") or [])
            match_cols[2].markdown("**Additional**")
            match_cols[2].write(analysis.get("additional") or [])
        else:
            st.info("No skill analysis (candidate was rejected at pre-screening).")

        with st.expander("ATS payload JSON"):
            st.code(json.dumps(result, indent=2, default=str), language="json")


if __name__ == "__main__":
    main()
