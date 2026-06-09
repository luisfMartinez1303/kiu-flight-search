from __future__ import annotations

from pydantic import BaseModel, Field

from app.domain.entities import Journey


class PathItemOut(BaseModel):
    """Single flight segment in a journey response."""

    flight_number: str
    from_city: str = Field(serialization_alias="from")
    to_city: str = Field(serialization_alias="to")
    departure_time: str
    arrival_time: str


class JourneyOut(BaseModel):
    """Journey response item."""

    connections: int
    path: list[PathItemOut]

    @classmethod
    def from_journey(cls, journey: Journey) -> JourneyOut:
        """Maps a Journey domain entity to JourneyOut."""
        return cls(
            connections=journey.connections,
            path=[
                PathItemOut(
                    flight_number=e.flight_number,
                    from_city=e.departure_city,
                    to_city=e.arrival_city,
                    departure_time=e.departure_datetime.strftime("%Y-%m-%d %H:%M"),
                    arrival_time=e.arrival_datetime.strftime("%Y-%m-%d %H:%M"),
                )
                for e in journey.events
            ],
        )
