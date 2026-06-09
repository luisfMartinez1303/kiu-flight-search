"""Health check endpoint."""
from __future__ import annotations

import logging

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.config.settings import get_settings

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health", status_code=status.HTTP_200_OK, summary="Liveness probe")
async def health() -> JSONResponse:
    """Liveness probe.

    Output:
        JSON {status, service, version}, HTTP 200 on success, HTTP 500 on failure.
    """
    try:
        settings = get_settings()
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": "ok",
                "service": settings.app_name,
                "version": settings.app_version,
            },
        )
    except Exception:
        logger.exception("Health check failed")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status": "error"},
        )
