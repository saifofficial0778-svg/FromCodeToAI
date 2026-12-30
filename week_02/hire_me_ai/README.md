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
       - per-IP rate limit (20 questions per rolling 24 hours)
       - resume text cached per file version (data/Mohd_Saif_Main_00.pdf)
       - Groq streaming completion, answers only from the resume
       - chat logged to Supabase (optional, never blocks the answer)
  -> streamed plain-text answer
```

The chatbot reads candidate facts from `data/Mohd_Saif_Main_00.pdf`. Replace
it with a text-based PDF. Each process notices a changed file size or modification
time on the next request. To update Render, a new deployment must include the file.

Sheikhu separates the visitor's question and the PDF from the system rules.
The portfolio's starter questions use project overviews. A question naming a
project keeps its full details. General and comparison questions use the full
profile. If the numbered project format changes, the selector falls back to
all available facts.

Visitors can ask in any language. Sheikhu answers in English. The server checks
complete sentences and list items locally before streaming them. It retries once
if the opening fails the language check. After streaming starts, it keeps the
verified text and stops at any failed check so the answer is never repeated.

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

## Endpoints

- `GET /` — simple "backend is running" message
- `GET /health` — status + what is configured
- `POST /chat` accepts a question of 1–500 characters and streams an English answer.
  The optional `history` field is an array of up to four completed
  `{ "question": "...", "answer": "..." }` pairs in chronological order.
  Each prior question is limited to 500 characters and each answer to 1,200.
  The model uses these pairs to interpret follow-ups. Only the profile supplies
  facts about Saif. The server keeps no conversation state between requests.
  Optional Supabase logging still records each current exchange separately.
  Clearing the chat in the browser leaves those logs unchanged.

## Chat quota

The server admits 20 chat requests per IP in a rolling 24-hour window.
Rejected requests return HTTP 429 with Retry-After and consume no slot.
SQLite stores IPs and timestamps in .chat-quota.sqlite3 and removes expired rows
on the next request. Workers must share this file. Replacing an ephemeral disk
resets the counts. Chat history and the quota are independent.

## Tests

```bash
uv run --with pytest --with httpx pytest
```

## Notes

- The rate limiter is in-memory (sliding window per IP), which is
  correct for a single server instance. For multiple instances, move
  the counter to Redis so every instance shares one count.
- CORS allows localhost dev ports and the portfolio's Vercel domains.
