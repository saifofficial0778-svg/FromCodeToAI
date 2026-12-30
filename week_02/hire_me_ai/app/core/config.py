import os

from dotenv import load_dotenv

load_dotenv()

# Chatbot ke liye zaroori. Key missing ho to app crash nahi hoga —
# /health par dikhega aur /chat saaf 503 dega.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
