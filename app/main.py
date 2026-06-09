"""Application entrypoint."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.journeys import router as journeys_router
from app.config.logging import configure_logging
from app.config.settings import get_settings
from app.dependencies import get_flight_events_client

settings = get_settings()
configure_logging(settings.log_level)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "Starting %s v%s | upstream=%s log_level=%s",
        settings.app_name,
        settings.app_version,
        settings.events_api_url,
        settings.log_level,
    )
    yield
    logger.info("Shutting down %s", settings.app_name)
    await get_flight_events_client().close()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url=None,
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(journeys_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
