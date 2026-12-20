# Hire Me AI — Portfolio Chatbot Backend

FastAPI backend for the AI chatbot on Mohd Saif's portfolio. A visitor
asks a question about the candidate; the backend answers from the
resume knowledge file using Groq (streaming), and logs the chat to
Supabase.

## How it works

```
Portfolio (React, Vercel)
  -> POST /chat  { "question": "..." }
  -> FastAPI
       - per-IP rate limit (default 20 questions / 10 minutes)
       - resume text loaded once and cached (data/Mohd_Saif_Main_00.pdf)
       - Groq streaming completion, answers only from the resume
       - chat logged to Supabase (optional, never blocks the answer)
  -> streamed plain-text answer
```

The resume PDF is the chatbot's only knowledge source, including its
positioning notes and guardrails. To update what the chatbot knows,
replace `data/Mohd_Saif_Main_00.pdf` and restart/redeploy the backend.

## Run locally

```bash
uv sync
cp .env.example .env   # fill in GROQ_API_KEY (Supabase is optional)
uv run uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/health — it reports whether the
chatbot and logging are configured (never the secret values).

## Environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | Yes | Groq API key for answers |
| `GROQ_MODEL` | No | Defaults to `llama-3.3-70b-versatile` |
| `SUPABASE_URL` / `SUPABASE_KEY` | No | Chat logging; skipped if missing |
| `RATE_LIMIT_MAX_REQUESTS` | No | Per-IP limit, default 20 |
| `RATE_LIMIT_WINDOW_SECONDS` | No | Rate-limit window, default 600 |

## Endpoints

- `GET /` — simple "backend is running" message
- `GET /health` — status + what is configured
- `POST /chat` — `{ "question": "..." }` (1–500 chars), streams the answer

## Tests

```bash
uv run --with pytest --with httpx pytest
```

## Notes

- The rate limiter is in-memory (sliding window per IP), which is
  correct for a single server instance. For multiple instances, move
  the counter to Redis so every instance shares one count.
- CORS allows localhost dev ports and the portfolio's Vercel domains.
