from fastapi import APIRouter
from sqlalchemy import text
from app.core.database import AsyncSessionLocal
from app.core.config import get_settings
import time

router = APIRouter()
settings = get_settings()
_start_time = time.time()


@router.get("/health", tags=["Health"])
async def health_check():
    """
    Liveness + readiness probe.
    Returns DB connectivity status and uptime.
    """
    db_ok = False
    db_error = None
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
        db_ok = True
    except Exception as exc:
        db_error = str(exc)

    uptime_seconds = round(time.time() - _start_time, 1)

    status = "ok" if db_ok else "degraded"
    return {
        "status": status,
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "uptime_seconds": uptime_seconds,
        "database": "connected" if db_ok else f"error: {db_error}",
    }
