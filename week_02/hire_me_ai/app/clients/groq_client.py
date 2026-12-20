"""Groq client — lazy banta hai, import par nahi.

Pehle client import hote hi ban jata tha, to API key missing hone par
poora server start hi nahi hota tha. Ab key na ho to /chat saaf 503
deta hai aur baaki app (health check waghera) chalta rehta hai.
"""

from groq import AsyncGroq

from app.core.config import GROQ_API_KEY

_client: AsyncGroq | None = None


class ChatbotNotConfigured(RuntimeError):
    pass


def get_client() -> AsyncGroq:
    global _client
    if not GROQ_API_KEY:
        raise ChatbotNotConfigured(
            "GROQ_API_KEY is not set. Add it to the environment (.env locally, "
            "hosting dashboard in production)."
        )
    if _client is None:
        _client = AsyncGroq(api_key=GROQ_API_KEY)
    return _client


def is_configured() -> bool:
    return bool(GROQ_API_KEY)
