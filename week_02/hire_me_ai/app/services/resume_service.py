"""Resume knowledge loader.

Pehle har sawal par PDF dobara padhi jaati thi aur ek alag LLM call se
JSON me parse hoti thi — matlab har sawal = 2 Groq calls, slow jawab,
aur parsing me guardrails (React basic hai, AWS par deploy nahi hai,
location, relocation) ghum ho jaate the kyunki schema me woh fields
the hi nahi.

Ab resume text ek baar load hokar cache ho jata hai aur seedha prompt
me jaata hai. PDF badlo to server restart karna hoga.
"""

from functools import lru_cache
from pathlib import Path

from app.services.pdf_service import read_pdf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESUME_PATH = PROJECT_ROOT / "data" / "Mohd_Saif_Main_00.pdf"


@lru_cache(maxsize=1)
def load_resume_text() -> str:
    text = read_pdf(RESUME_PATH).strip()
    if not text:
        raise RuntimeError(f"Resume PDF se koi text nahi mila: {RESUME_PATH}")
    return text
