from datetime import datetime

from pydantic import BaseModel

from app.domain.entities import FlightEvent


class FlightEventSchema(BaseModel):
    """Parses a single item from GET /flight-events."""

    flight_number: str
    departure_city: str
    arrival_city: str
    departure_datetime: datetime
    arrival_datetime: datetime

    def to_entity(self) -> FlightEvent:
        """Converts this schema to a FlightEvent domain entity.

        Output:
            FlightEvent instance.
        """
        return FlightEvent(
            flight_number=self.flight_number,
            departure_city=self.departure_city,
            arrival_city=self.arrival_city,
            departure_datetime=self.departure_datetime,
            arrival_datetime=self.arrival_datetime,
        )
