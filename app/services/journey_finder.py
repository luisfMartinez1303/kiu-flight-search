import logging
from collections import defaultdict
from datetime import date

from app.domain.entities import FlightEvent, Journey
from app.domain.rules import MAX_CONNECTION_TIME, MAX_TOTAL_DURATION

logger = logging.getLogger(__name__)


class JourneyFinder:
    """Finds all valid journeys from a flat list of flight events.

    Applies business rules: max 2 segments, max 24h total duration,
    max 4h connection time between segments.
    """

    def find(
        self,
        events: list[FlightEvent],
        search_date: date,
        from_city: str,
        to_city: str,
    ) -> list[Journey]:
        """Returns all journeys matching date, origin and destination.

        Input:
            events: All available flight events.
            search_date: UTC departure date of the first flight.
            from_city: IATA origin city code.
            to_city: IATA destination city code.
        Output:
            List of valid Journey instances.
        Raises:
            Exception: Propagates any unexpected error.
        """
        try:
            index = self._build_index(events)
            candidates = self._get_candidates(events, search_date, from_city)
            journeys = []

            for e1 in candidates:
                if e1.arrival_city == to_city:
                    journeys.append(Journey(events=[e1]))

                for e2 in index.get(e1.arrival_city, []):
                    if e2.arrival_city != to_city:
                        continue
                    connection_time = e2.departure_datetime - e1.arrival_datetime
                    total_duration = e2.arrival_datetime - e1.departure_datetime
                    if (
                        connection_time.total_seconds() > 0
                        and connection_time <= MAX_CONNECTION_TIME
                        and total_duration <= MAX_TOTAL_DURATION
                    ):
                        journeys.append(Journey(events=[e1, e2]))

            logger.info(
                "Search %s->%s on %s: %d journeys found",
                from_city, to_city, search_date, len(journeys),
            )
            return journeys
        except Exception:
            logger.exception("Journey search failed")
            raise

    def _build_index(self, events: list[FlightEvent]) -> dict[str, list[FlightEvent]]:
        """Indexes events by departure city.

        Input:
            events: All available flight events.
        Output:
            Dict mapping departure_city to list of FlightEvent.
        """
        index = defaultdict(list)
        for event in events:
            index[event.departure_city].append(event)
        return index

    def _get_candidates(
        self,
        events: list[FlightEvent],
        search_date: date,
        from_city: str,
    ) -> list[FlightEvent]:
        """Filters events by departure city and departure date.

        Input:
            events: All available flight events.
            search_date: UTC date to filter by.
            from_city: Origin city code.
        Output:
            Filtered list of FlightEvent.
        """
        return [
            e for e in events
            if e.departure_city == from_city
            and e.departure_datetime.date() == search_date
        ]
