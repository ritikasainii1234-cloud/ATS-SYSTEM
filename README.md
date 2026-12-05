# ATS Resume Scorer

A web app that checks how well your resume matches a job description, the way an ATS (Applicant Tracking System) would, and tells you what to fix.

I built this to understand why resumes get rejected before a human even reads them.

## What it does

- Upload your resume (PDF or DOCX) and paste a job description (optional)
- Get an ATS score out of 100
- See a score breakdown: keywords, content, formatting, skill validation and ATS compatibility
- See which keywords from the job description are missing in your resume
- Get feedback on what to improve
- Download the report as a PDF
- Past analyses are saved in your account (history)

## Tech stack

- **Frontend:** Streamlit
- **Backend:** FastAPI
- **NLP:** spaCy, Sentence Transformers
- **LLM:** Groq API (to read the resume and job description into structured data)
- **Login + database:** Supabase
- **PDF report:** Jinja2 + WeasyPrint

## How the score is calculated

| Part | Points |
|------|--------|
| Keywords | 25 |
| Content | 25 |
| Formatting | 20 |
| Skill validation | 15 |
| ATS compatibility | 15 |

When a job description is given, the match is 60% keyword match and 40% meaning-based (semantic) match.

## Project structure

```
backend/     FastAPI app, scoring logic, API routes
frontend/    Streamlit app (pages and components)
requirements.txt
```

## How to run

**1. Clone and set up**

```bash
git clone <your-repo-url>
cd <repo-folder>
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

**2. Add your keys**

Create a `.env` file in the main folder:

```
GROQ_API_KEY=your_groq_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_service_key
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_JWT_SECRET=your_supabase_jwt_secret
```

Don't upload this file to GitHub.

**3. PDF export on Windows**

WeasyPrint needs some extra libraries on Windows. Install MSYS2 and then:

```
C:\msys64\usr\bin\bash.exe -lc "pacman -S --noconfirm mingw-w64-x86_64-pango"
setx WEASYPRINT_DLL_DIRECTORIES "C:\msys64\mingw64\bin"
```

Open a new terminal after this. On Linux this is not needed if you install `libpango` and `libcairo`.

**4. Start the backend**

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

**5. Start the frontend** (new terminal)

```bash
streamlit run frontend/streamlit_app.py
```

Open http://localhost:8501

API docs are at http://localhost:8000/docs

## Problems I ran into

- A stray line of text in one Python file crashed the whole analysis with a syntax error.
- The Groq model I started with (`llama-3.3-70b-versatile`) was shut down, so I moved to `openai/gpt-oss-120b`.
- `python-magic` crashed Python on Windows, so I detect the file type from the file's first bytes instead.
- WeasyPrint couldn't load on Windows until I installed the GTK libraries.

## Future work

- Support more resume formats and scanned PDFs (OCR)
- Resume rewriting suggestions
- Deploy online

