from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.chat import router as chat_router
from app.clients.groq_client import is_configured
from supabase_client import logging_enabled

app = FastAPI(title="Hire Me AI — portfolio chatbot backend")

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    # Portfolio ke apne naam — pehle Vercel wala, phir January me
    # lene wala custom domain, taaki dono par chatbot chale.
    "https://mohdsaif.vercel.app",
    "https://mohdsaif.dev",
    "https://www.mohdsaif.dev",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    # Vercel production + preview deployments of the portfolio.
    allow_origin_regex=r"https://my-portfolio[a-z0-9-]*\.vercel\.app",
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    expose_headers=["Retry-After"],
)

app.include_router(chat_router)


@app.get("/")
def home():
    return {"message": "Backend is running"}


@app.get("/health")
def health():
    # Secrets nahi dikhata, sirf ye batata hai ki kya configure hai.
    return {
        "status": "ok",
        "chatbot_configured": is_configured(),
        "logging_enabled": logging_enabled(),
    }
