"""Repository ports (interfaces)."""
from __future__ import annotations

from typing import Protocol

from app.domain.entities import FlightEvent


class FlightEventRepository(Protocol):
    """Contract for any flight event data source."""

    async def list_all(self) -> list[FlightEvent]:
        """Returns all available flight events.

        Output:
            List of FlightEvent instances.
        """
        ...
