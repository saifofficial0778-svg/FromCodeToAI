"""Supabase chat logging — optional hai.

Pehle client import hote hi ban jata tha, to SUPABASE_URL/KEY missing
hone par poora chatbot server crash ho jata tha. Ab logging configure
na ho to bas log nahi hoga, chatbot jawab deta rahega.
"""

import os

from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client

        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        print(f"Supabase logging disabled: {e}")
        supabase = None


def logging_enabled() -> bool:
    return supabase is not None


def log_chat(question: str, answer: str, visitor_name: str = None,
             visitor_email: str = None, ip_address: str = None,
             user_agent: str = None):
    if supabase is None:
        return
    try:
        supabase.table("chat_logs").insert({
            "question": question,
            "answer": answer,
            "visitor_name": visitor_name,
            "visitor_email": visitor_email,
            "ip_address": ip_address,
            "user_agent": user_agent,
        }).execute()
    except Exception as e:
        # Logging fail hone se chatbot ka response block nahi hona chahiye
        print(f"Failed to log chat: {e}")
