"""Unit tests for JourneyFinder."""
from __future__ import annotations

from datetime import UTC, date, datetime

from app.domain.entities import FlightEvent
from app.services.journey_finder import JourneyFinder

UTC = UTC


def make_flight(
    number: str,
    from_city: str,
    to_city: str,
    dep: datetime,
    arr: datetime,
) -> FlightEvent:
    return FlightEvent(
        flight_number=number,
        departure_city=from_city,
        arrival_city=to_city,
        departure_datetime=dep,
        arrival_datetime=arr,
    )


class TestJourneyFinder:
    def setup_method(self) -> None:
        self.finder = JourneyFinder()

    def test_direct_journey_found(self) -> None:
        flight = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
        )
        result = self.finder.find([flight], date(2024, 9, 12), "BUE", "MAD")
        assert len(result) == 1
        assert result[0].connections == 1
        assert result[0].events[0].flight_number == "IB100"

    def test_journey_with_connection_found(self) -> None:
        e1 = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
        )
        e2 = make_flight(
            "IB200", "MAD", "PMI",
            datetime(2024, 9, 13, 2, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 3, 0, tzinfo=UTC),
        )
        result = self.finder.find([e1, e2], date(2024, 9, 12), "BUE", "PMI")
        assert len(result) == 1
        assert result[0].connections == 2
        assert result[0].events[0].flight_number == "IB100"
        assert result[0].events[1].flight_number == "IB200"

    def test_direct_and_connection_both_returned(self) -> None:
        direct = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
        )
        e1_via = make_flight(
            "IB200", "BUE", "SCL",
            datetime(2024, 9, 12, 8, 0, tzinfo=UTC),
            datetime(2024, 9, 12, 11, 0, tzinfo=UTC),
        )
        e2_via = make_flight(
            "IB300", "SCL", "MAD",
            datetime(2024, 9, 12, 13, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 2, 0, tzinfo=UTC),
        )
        result = self.finder.find([direct, e1_via, e2_via], date(2024, 9, 12), "BUE", "MAD")
        assert len(result) == 2
        assert sorted(j.connections for j in result) == [1, 2]

    def test_connection_over_4h_discarded(self) -> None:
        e1 = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
        )
        e2 = make_flight(
            "IB200", "MAD", "PMI",
            datetime(2024, 9, 13, 5, 0, tzinfo=UTC),  # 5h wait, exceeds 4h
            datetime(2024, 9, 13, 6, 0, tzinfo=UTC),
        )
        result = self.finder.find([e1, e2], date(2024, 9, 12), "BUE", "PMI")
        assert result == []

    def test_connection_exactly_4h_is_valid(self) -> None:
        e1 = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
        )
        e2 = make_flight(
            "IB200", "MAD", "PMI",
            datetime(2024, 9, 13, 4, 0, tzinfo=UTC),  # exactly 4h
            datetime(2024, 9, 13, 5, 0, tzinfo=UTC),
        )
        result = self.finder.find([e1, e2], date(2024, 9, 12), "BUE", "PMI")
        assert len(result) == 1

    def test_negative_connection_discarded(self) -> None:
        e1 = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
        )
        e2 = make_flight(
            "IB200", "MAD", "PMI",
            datetime(2024, 9, 12, 23, 0, tzinfo=UTC),  # departs before e1 arrives
            datetime(2024, 9, 13, 0, 30, tzinfo=UTC),
        )
        result = self.finder.find([e1, e2], date(2024, 9, 12), "BUE", "PMI")
        assert result == []

    def test_total_duration_over_24h_discarded(self) -> None:
        e1 = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 0, 0, tzinfo=UTC),
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
        )
        e2 = make_flight(
            "IB200", "MAD", "PMI",
            datetime(2024, 9, 12, 13, 0, tzinfo=UTC),  # 1h connection, valid
            datetime(2024, 9, 13, 1, 0, tzinfo=UTC),   # 25h total, exceeds 24h
        )
        result = self.finder.find([e1, e2], date(2024, 9, 12), "BUE", "PMI")
        assert result == []

    def test_flight_on_wrong_date_discarded(self) -> None:
        flight = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 13, 12, 0, tzinfo=UTC),  # 13th, not 12th
            datetime(2024, 9, 14, 0, 0, tzinfo=UTC),
        )
        result = self.finder.find([flight], date(2024, 9, 12), "BUE", "MAD")
        assert result == []

    def test_city_mismatch_returns_empty(self) -> None:
        flight = make_flight(
            "IB100", "SCL", "MAD",
            datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
        )
        result = self.finder.find([flight], date(2024, 9, 12), "BUE", "MAD")
        assert result == []

    def test_no_events_returns_empty(self) -> None:
        result = self.finder.find([], date(2024, 9, 12), "BUE", "MAD")
        assert result == []

    def test_cross_midnight_uses_departure_date(self) -> None:
        """Flight departs at 23:00 on the 12th and arrives on the 13th."""
        flight = make_flight(
            "IB100", "BUE", "MAD",
            datetime(2024, 9, 12, 23, 0, tzinfo=UTC),
            datetime(2024, 9, 13, 11, 0, tzinfo=UTC),
        )
        result = self.finder.find([flight], date(2024, 9, 12), "BUE", "MAD")
        assert len(result) == 1
