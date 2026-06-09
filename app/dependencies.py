"""Dependency injection factories."""
from __future__ import annotations

from functools import lru_cache

from app.config.settings import get_settings
from app.services.flight_events_client import FlightEventsClient
from app.services.journey_finder import JourneyFinder


@lru_cache(maxsize=1)
def get_flight_events_client() -> FlightEventsClient:
    """Returns the singleton FlightEventsClient.

    Output:
        FlightEventsClient instance.
    """
    settings = get_settings()
    return FlightEventsClient(
        base_url=settings.events_api_url,
        timeout=settings.http_timeout_seconds,
        cache_ttl=settings.cache_ttl_seconds,
    )


def get_journey_finder() -> JourneyFinder:
    """Returns a JourneyFinder instance.

    Output:
        JourneyFinder instance.
    """
    return JourneyFinder()
