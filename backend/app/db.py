"""Supabase client (lazy, cached)."""
from __future__ import annotations

from functools import lru_cache

from fastapi import HTTPException
from supabase import Client, create_client

from app.config import get_settings


@lru_cache
def _client() -> Client:
    s = get_settings()
    if not s.supabase_url or not s.supabase_service_key:
        raise RuntimeError("SUPABASE_URL / SUPABASE_SERVICE_KEY are not set (see backend/.env.example)")
    return create_client(s.supabase_url, s.supabase_service_key)


def get_db() -> Client:
    """FastAPI dependency."""
    try:
        return _client()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
