# ATS Resume Scorer

An AI-powered web app that scores how well a resume matches a job description, the way an Applicant Tracking System (ATS) would, and tells you exactly what to fix.

Upload a resume (PDF / DOCX), optionally paste a job description, and get:

- an **ATS score out of 100** with a breakdown by category,
- **keyword and semantic match** against the job description, with the missing keywords listed,
- **skill validation**: which skills on your resume are actually backed up by your projects and experience,
- **detailed, prioritised feedback** on formatting, content and ATS compatibility,
- a downloadable **PDF report**, and a **history** of past analyses saved to your account.

Built with **FastAPI + Streamlit**, using **spaCy** and **Sentence Transformers** for NLP and the **Groq API** (open-weight LLM) for structured resume / JD parsing.

---

## How it works

```
Resume (PDF/DOCX) ──► text extraction ──► Groq LLM parses it into structured JSON
                                           (skills, experience, projects, education ...)
                                                      │
Job description (optional) ──► Groq parses it ────────┤
                                                      ▼
            rule-based scoring + spaCy + Sentence-Transformer embeddings
                                                      │
                                                      ▼
        ATS score · component scores · missing keywords · feedback · PDF report
```

### Score breakdown (out of 100)

| Component          | Max points |
|--------------------|-----------:|
| Keywords           | 25 |
| Content quality    | 25 |
| Formatting         | 20 |
| Skill validation   | 15 |
| ATS compatibility  | 15 |

When a job description is provided, the JD match combines **keyword overlap (60%)** and **semantic similarity (40%)**. Weights live in `backend/core/config.py`.

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI, Uvicorn |
| NLP | spaCy (`en_core_web_md`), Sentence Transformers (`all-MiniLM-L6-v2`), RapidFuzz |
| LLM | Groq API (default model: `openai/gpt-oss-120b`, configurable) |
| Auth + DB | Supabase (email/password and Google OAuth) |
| File parsing | pdfplumber, PyPDF2, python-docx |
| PDF reports | Jinja2 + WeasyPrint |

---

## Project structure

```
ai-resume-ats/
├── backend/
│   ├── main.py               FastAPI app + model loading at startup
│   ├── api/                  routes.py (endpoints), auth.py (Supabase JWT check)
│   ├── core/config.py        settings, score weights, limits
│   ├── database/             Supabase REST client (history)
│   ├── models/schemas.py     Pydantic request/response models
│   ├── services/             parsing, scoring, JD matching, feedback, PDF export
│   ├── templates/            HTML templates for the PDF report
│   └── utils/                helpers, matching utilities
├── frontend/
│   ├── streamlit_app.py      Streamlit entry point
│   ├── views/                pages (landing, scorer, history, resources)
│   ├── components/           dashboard, feedback, JD comparison widgets
│   └── services/             API client + Supabase auth client
├── test_pipeline.py          run the analysis directly, no server/login (debugging)
└── requirements.txt
```

---

## Setup

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd ai-resume-ats
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

### 3. Install WeasyPrint's system libraries (needed for PDF export)

**Windows** (WeasyPrint needs GTK/Pango DLLs, which Windows doesn't ship):

```powershell
winget install MSYS2.MSYS2
C:\msys64\usr\bin\bash.exe -lc "pacman -S --noconfirm mingw-w64-x86_64-pango"
setx WEASYPRINT_DLL_DIRECTORIES "C:\msys64\mingw64\bin"
```

Open a **new** terminal afterwards and check: `python -c "import weasyprint; print(weasyprint.__version__)"`.

**Debian / Ubuntu**

```bash
sudo apt install -y libcairo2 libpango-1.0-0 libpangoft2-1.0-0 libffi-dev
```

**Fedora**

```bash
sudo dnf install -y cairo pango gdk-pixbuf2 libffi
```

### 4. Configure environment variables

Create a `.env` file in the project root (it is git-ignored, never commit it):

```env
GROQ_API_KEY=your_groq_key
# optional: override the Groq model (default: openai/gpt-oss-120b)
# GROQ_MODEL=openai/gpt-oss-120b

SUPABASE_URL=https://xxxx.supabase.co
SUPABASE_KEY=service_role_key          # backend: DB writes
SUPABASE_ANON_KEY=anon_public_key      # frontend: auth
SUPABASE_JWT_SECRET=jwt_secret         # backend: verify access tokens
```

- **Groq key:** [console.groq.com](https://console.groq.com)
- **Supabase keys:** Project Settings → API. Create an `analyses` table for the history feature (columns: `id`, `user_id`, `filename`, `ats_score`, `keyword_match`, `missing_keywords`, `created_at`, `analysis_result` as JSON).
- **Google sign-in (optional):** enable the Google provider in the Supabase dashboard.

The frontend reads these from the environment first, then falls back to `frontend/.streamlit/secrets.toml`. Without a `secrets.toml` it talks to the backend at `http://localhost:8000`.

### 5. Run it

Backend (project root, terminal 1):

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Wait for `Application startup complete.`. The first start takes 20-60 s while the models load.

Frontend (project root, terminal 2):

```bash
streamlit run frontend/streamlit_app.py
```

- App: http://localhost:8501
- API docs (Swagger): http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

---

## API

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/v1/health` | server + model status |
| POST | `/api/v1/analyze-resume` | analyse a resume (multipart: `resume`, optional `job_description`) |
| POST | `/api/v1/generate-pdf` | build the PDF report from an analysis |
| GET | `/api/v1/history` | list saved analyses |
| GET | `/api/v1/history/{id}/pdf` | PDF for a saved analysis |
| DELETE | `/api/v1/history/{id}` | delete a saved analysis |

All endpoints except health require a Supabase access token (`Authorization: Bearer <token>`).

Limits: resume files up to **5 MB** (PDF, DOCX); the first 5,000 characters of the resume and JD are used for semantic matching.

---

## Troubleshooting

| Symptom | Cause / fix |
|---------|-------------|
| "The backend took too long to respond" and nothing in the terminal | Python crashed hard or hung. Run `python test_pipeline.py <resume.pdf>` to see which step stops. |
| `Analysis pipeline failed: invalid syntax (...)` | A stray line in a `.py` file. Check the file named in the error, then save it and restart the backend. |
| Groq `404 model_not_found` | The configured model was retired by Groq. Set `GROQ_MODEL` in `.env` to a current model (see Groq's deprecations page). |
| `GROQ_API_KEY environment variable not set` | `.env` is missing or not in the project root. |
| PDF export returns 500 / `cannot load library 'libgobject-2.0-0'` | WeasyPrint's GTK libraries are missing, see Setup step 3. |
| Analysis feels slow | First request warms up models; each analysis makes 1-2 Groq calls (a few seconds each). |
| Resume saved but not shown in history | The Supabase `analyses` table or keys are not set up. |

---

