# Automated Talent Pipeline Agent

LangGraph + OpenAI agent that evaluates a candidate resume against a job description and produces a final ATS JSON payload with a hiring disposition.

## Project goal

Automate early-stage talent screening:

1. Extract candidate profile and apply knockout rules
2. Compare technical skills and compute a match score (0–100)
3. Route the candidate to Interview, Phone Screen, or Rejection
4. Emit a consolidated ATS payload

## Architecture / LangGraph flow

```
START
  → pre_screening
      ├─ Fail  → rejection
      └─ Pass  → skill_analysis
                    ├─ score > 80      → interview
                    ├─ 50 ≤ score ≤ 80 → phone_screen
                    └─ score < 50      → rejection
  → ats_payload
  → END
```

All disposition nodes (`interview`, `phone_screen`, `rejection`) flow into `ats_payload`, then `END`.

## SharedState fields

`PipelineState` (TypedDict) shared across nodes:


| Field                    | Description                                      |
| ------------------------ | ------------------------------------------------ |
| `resume_text`            | Input resume text                                |
| `job_description`        | Input job description text                       |
| `name`, `email`, `phone` | Extracted candidate contact fields               |
| `years_experience`       | Extracted years of experience                    |
| `skills`                 | Extracted skill list                             |
| `pre_screening_status`   | `"Pass"` or `"Fail"`                             |
| `knockout_reason`        | Reason when pre-screening fails                  |
| `skill_analysis`         | `{matched, missing, additional, score}`          |
| `disposition`            | Reserved placeholder                             |
| `final_disposition`      | `"Interview"`, `"Phone Screen"`, or `"Rejected"` |
| `ats_payload`            | Final JSON-serializable payload                  |




## Nodes


| Node               | Role                                                                                                                                                                |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **pre_screening**  | Uses OpenAI structured output to extract name, email, phone, years of experience, and skills; applies knockout rules (minimum years + required skills from the JD). |
| **skill_analysis** | Uses OpenAI to classify matched / missing / additional skills; score is computed in code as required-skill coverage (`matched / (matched + missing) * 100`).        |
| **interview**      | Sets `final_disposition = "Interview"`.                                                                                                                             |
| **phone_screen**   | Sets `final_disposition = "Phone Screen"`.                                                                                                                          |
| **rejection**      | Sets `final_disposition = "Rejected"`.                                                                                                                              |
| **ats_payload**    | Builds the final JSON payload from candidate fields, skill analysis, and disposition.                                                                               |




## Conditional routing rules

**After pre-screening**

- `pre_screening_status == "Fail"` → `rejection`
- otherwise → `skill_analysis`

**After skill analysis** (uses `skill_analysis.score`)

- `score > 80` → `interview`
- `50 <= score <= 80` → `phone_screen`
- `score < 50` (or missing score) → `rejection`



## Project structure

```
talent-pipeline-agent/
├── main.py                      # CLI entry point
├── app.py                       # Streamlit UI
├── requirements.txt
├── pytest.ini
├── .env.example
├── data/
│   ├── sample_resume.txt
│   └── sample_job_description.txt
├── src/talent_pipeline/
│   ├── config.py                # OpenAI chat model + env loading
│   ├── state.py                 # Shared state + Pydantic models
│   ├── routing.py               # Conditional edge helpers
│   ├── graph.py                 # LangGraph assembly + run_pipeline
│   └── nodes/
│       ├── pre_screening.py
│       ├── skill_analysis.py
│       ├── interview.py
│       ├── phone_screen.py
│       ├── rejection.py
│       └── ats_payload.py
└── tests/
    └── test_routing.py          # Routing path tests
```



## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`:
  - `langgraph`, `langchain`, `langchain-openai`, `langchain-core`
  - `pydantic`, `python-dotenv`
  - `pytest` (for tests)
  - `streamlit` (for the UI)



## Environment setup (`.venv`)

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```



## Configure `OPENAI_API_KEY`

1. Copy the example env file:

```powershell
copy .env.example .env
```

1. Edit `.env` and set your key (optional model override):

```
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

`talent_pipeline.config` loads these via `python-dotenv`. Default model is `gpt-4o-mini` when `OPENAI_MODEL` is unset.

## How to run the application

With the virtual environment activated and `.env` configured:

**UI (Streamlit)**

```powershell
streamlit run app.py
```

Opens a browser form: paste or upload resume and job-description `.txt` files, optionally load the bundled samples, then run the pipeline. Results show disposition, extracted candidate fields, skill analysis, and the ATS JSON payload.

**CLI**

```powershell
python main.py
```

Defaults to `data/sample_resume.txt` and `data/sample_job_description.txt`.

Custom inputs:

```powershell
python main.py --resume path\to\resume.txt --job path\to\job.txt
```



## How to run the tests

```powershell
python -m pytest
```

Tests mock the LLM nodes and do not require an OpenAI API key.

## Expected output example

`main.py` prints the ATS payload as JSON. Shape (values depend on the model and inputs):

```json
{
  "name": "Jane Doe",
  "email": "jane.doe@example.com",
  "phone": "+1-555-0100",
  "years_experience": 6.0,
  "skills": [
    "Python",
    "FastAPI",
    "PostgreSQL",
    "Docker",
    "AWS",
    "LangChain",
    "Git"
  ],
  "skill_analysis": {
    "matched": ["Python", "FastAPI", "PostgreSQL"],
    "missing": [],
    "additional": ["Docker", "AWS", "LangChain", "Git"],
    "score": 100
  },
  "final_disposition": "Interview"
}
```

With the bundled sample resume and JD (6 years experience; required skills Python, FastAPI, PostgreSQL), a typical successful run produces `final_disposition: "Interview"`.

## Testing coverage

`tests/test_routing.py` contains **13 tests** covering:

**4 main routing scenarios (full graph, mocked LLM nodes)**

1. Pre-screening fails → `Rejected`
2. Pass + score > 80 → `Interview`
3. Pass + score 50–80 inclusive → `Phone Screen`
4. Pass + score < 50 → `Rejected`

**Additional coverage**

- Direct unit tests for `route_after_pre_screening` and `route_after_skill_analysis`
- Parametrized score boundary checks (0, 49, 50, 65, 80, 81, 100)


## Future Work

- Support PDF and DOCX resumes.
- Test with real-world CVs.
- Process multiple CVs in one run.
- Support Job Description URLs.
