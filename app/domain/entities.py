"""Domain entities."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class FlightEvent:
    """Represents a single flight instance on a specific date.

    Attributes:
        flight_number: Unique flight identifier.
        departure_city: IATA origin city code.
        arrival_city: IATA destination city code.
        departure_datetime: Departure date and time (UTC, tz-aware).
        arrival_datetime: Arrival date and time (UTC, tz-aware).
    """

    flight_number: str
    departure_city: str
    arrival_city: str
    departure_datetime: datetime
    arrival_datetime: datetime


@dataclass
class Journey:
    """Sequence of one or more FlightEvents connecting an origin to a destination.

    Attributes:
        events: Ordered list of flight events forming the journey.
    """

    events: list[FlightEvent]

    @property
    def connections(self) -> int:
        """Returns the number of flight segments in this journey."""
        return len(self.events)
