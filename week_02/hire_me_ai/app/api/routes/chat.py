import os
import sqlite3
from ipaddress import ip_address as parse_ip

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

from app.clients.groq_client import ChatbotNotConfigured, is_configured
from app.core.rate_limit import check_rate_limit
from app.schemas.chat import ChatRequest
from app.services.chat_service import ask_candidate
from app.services.resume_service import ProfileUnavailable, load_resume_text
from supabase_client import log_chat

router = APIRouter()


def get_client_ip(http_request: Request) -> str | None:
    value = http_request.client.host if http_request.client else None
    if os.getenv("RENDER") == "true":
        forwarded = http_request.headers.get("x-forwarded-for", "")
        value = http_request.headers.get("cf-connecting-ip") or forwarded.split(",")[0] or value
    try:
        ip = parse_ip((value or "").strip())
        return str(getattr(ip, "ipv4_mapped", None) or ip)
    except ValueError:
        return None


@router.post("/chat")
async def chat(request: ChatRequest, http_request: Request):
    if not is_configured():
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not configured on the server yet.",
        )

    ip_address = get_client_ip(http_request)
    try:
        allowed, retry_after = await run_in_threadpool(check_rate_limit, ip_address or "unknown")
    except sqlite3.Error as exc:
        raise HTTPException(status_code=503, detail="Chat temporarily unavailable.") from exc
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=(
                "Error 429: This IP address has used all 20 questions in the last 24 hours. "
                "You can ask again 24 hours after the oldest counted question. "
                f"Try again in {retry_after} seconds."
            ),
            headers={"Retry-After": str(retry_after)},
        )

    # Cache se aata hai — har sawal par PDF dobara nahi padhi jaati.
    try:
        resume_text = await run_in_threadpool(load_resume_text)
    except ProfileUnavailable as exc:
        raise HTTPException(status_code=503, detail="Profile temporarily unavailable.") from exc
    user_agent = http_request.headers.get("user-agent")

    async def stream_and_log():
        chunks = []
        try:
            async for chunk in ask_candidate(request.question, resume_text, request.history):
                chunks.append(chunk)
                yield chunk
        except ChatbotNotConfigured:
            yield "Sorry, the chatbot is not configured on the server yet."
            return
        except Exception:
            # Beech me stream toot jaye to visitor ko khaali screen
            # ki jagah saaf message mile.
            if not chunks:
                yield "Sorry, something went wrong. Please try again in a moment."
            return

        if not chunks:
            yield "Sorry, I couldn't get an answer. Please try again."
            return

        # DB insert ek blocking call hai, threadpool mein daala taaki
        # server ka event loop block na ho. Logging fail ho to bhi
        # jawab visitor tak pahunch chuka hota hai.
        await run_in_threadpool(
            log_chat,
            question=request.question,
            answer="".join(chunks),
            ip_address=ip_address,
            user_agent=user_agent,
        )

    return StreamingResponse(stream_and_log(), media_type="text/plain")
