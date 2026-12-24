from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    s = get_settings()
    return {
        "status": "ok",
        "supabase_configured": bool(s.supabase_url and s.supabase_service_key),
        "detector_weights_found": s.weights_path.exists(),
    }
