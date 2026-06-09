import logging

import httpx

from app.cache.ttl_cache import TTLCache
from app.domain.entities import FlightEvent
from app.schemas.flight_event import FlightEventSchema

logger = logging.getLogger(__name__)


class FlightEventsClient:
    """Fetches flight events from the upstream API.

    Input:
        base_url: Base URL of the upstream service.
        timeout: HTTP request timeout in seconds.
        cache_ttl: Seconds to keep the event list in memory before re-fetching.
    """

    def __init__(self, base_url: str, timeout: float, cache_ttl: int) -> None:
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout)
        self._cache: TTLCache[list[FlightEvent]] = TTLCache(cache_ttl)

    async def list_all(self) -> list[FlightEvent]:
        """Returns all available flight events, using cache when valid.

        Output:
            List of FlightEvent instances.
        Raises:
            httpx.HTTPStatusError: Upstream returned a 4xx/5xx status.
            httpx.RequestError: Network or connection failure.
            Exception: Response could not be parsed.
        """
        cached = self._cache.get()
        if cached is not None:
            logger.info("Cache hit: returning %d cached events", len(cached))
            return cached

        try:
            response = await self._client.get("/flight-events")
            response.raise_for_status()
            raw = response.json()
            events = [FlightEventSchema.model_validate(item).to_entity() for item in raw]
            self._cache.set(events)
            logger.info("Fetched %d flight events from upstream", len(events))
            return events
        except httpx.HTTPStatusError as exc:
            logger.error(
                "Upstream HTTP error: status=%s url=%s",
                exc.response.status_code,
                exc.request.url,
            )
            raise
        except httpx.RequestError as exc:
            logger.error("Upstream request failed: %s", exc)
            raise
        except Exception:
            logger.exception("Failed to parse flight events response")
            raise

    async def close(self) -> None:
        """Closes the underlying HTTP client and releases connections."""
        try:
            await self._client.aclose()
            logger.debug("HTTP client closed")
        except Exception:
            logger.exception("Error closing HTTP client")
