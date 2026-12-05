import sys
import time

t0 = time.perf_counter()


def lap(msg):
    print(f"[{time.perf_counter() - t0:6.1f}s] {msg}", flush=True)


if len(sys.argv) < 2:
    print("Usage: python test_pipeline.py <resume.pdf> [job description text]")
    sys.exit(1)

path = sys.argv[1]
jd = sys.argv[2] if len(sys.argv) > 2 else ""

lap("importing backend config / env ...")
from backend.core.config import GROQ_API_KEY, SENTENCE_TRANSFORMER_MODEL, SPACY_MODEL_PRIMARY
print("   GROQ_API_KEY set:", bool(GROQ_API_KEY))

lap("importing spacy + loading model ...")
import spacy
try:
    nlp = spacy.load(SPACY_MODEL_PRIMARY)
except OSError:
    nlp = spacy.load("en_core_web_sm")
lap("spacy loaded")

lap("loading sentence-transformer ...")
from sentence_transformers import SentenceTransformer
embedder = SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)
lap("embedder loaded")

lap(f"reading + parsing file: {path}")
from backend.services.resume_parser import parse_resume_file
with open(path, "rb") as f:
    data = f.read()
text, meta = parse_resume_file(data, path)
lap(f"file parsed: {len(text)} chars, type={meta['file_type']}")

lap("running analyze_full_resume (Groq + scoring) ...")
from backend.services.resume_analyzer import analyze_full_resume
result = analyze_full_resume(resume_text=text, nlp=nlp, embedder=embedder, job_description=jd)
lap(f"DONE. ATS score = {result['ats_score']}")
print("component scores:", result["component_scores"])
print("issues:", result["issues_summary"])
