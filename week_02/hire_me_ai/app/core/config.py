import os

from dotenv import load_dotenv

load_dotenv()

# Chatbot ke liye zaroori. Key missing ho to app crash nahi hoga —
# /health par dikhega aur /chat saaf 503 dega.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Per-IP rate limit (public endpoint hai, Groq quota bachana hai).
# Env se badal sakte ho bina code chhue.
RATE_LIMIT_MAX_REQUESTS = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "20"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "600"))
