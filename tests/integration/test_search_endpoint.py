from datetime import UTC, datetime
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.dependencies import get_flight_events_client
from app.domain.entities import FlightEvent
from app.main import app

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


class TestSearchJourneysEndpoint:
    def setup_method(self) -> None:
        self._client = TestClient(app)

    def teardown_method(self) -> None:
        app.dependency_overrides.clear()

    def _mock_upstream(self, events: list[FlightEvent]) -> None:
        mock = AsyncMock()
        mock.list_all.return_value = events
        app.dependency_overrides[get_flight_events_client] = lambda: mock

    def test_returns_direct_journey(self) -> None:
        self._mock_upstream([
            make_flight(
                "IB100", "BUE", "MAD",
                datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
                datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
            )
        ])
        response = self._client.get("/journeys/search?date=2024-09-12&from=BUE&to=MAD")
        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["connections"] == 1
        assert body[0]["path"][0]["from"] == "BUE"
        assert body[0]["path"][0]["to"] == "MAD"
        assert body[0]["path"][0]["flight_number"] == "IB100"

    def test_returns_journey_with_connection(self) -> None:
        self._mock_upstream([
            make_flight(
                "IB100", "BUE", "MAD",
                datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
                datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
            ),
            make_flight(
                "IB200", "MAD", "PMI",
                datetime(2024, 9, 13, 2, 0, tzinfo=UTC),
                datetime(2024, 9, 13, 3, 0, tzinfo=UTC),
            ),
        ])
        response = self._client.get("/journeys/search?date=2024-09-12&from=BUE&to=PMI")
        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["connections"] == 2

    def test_returns_empty_list_when_no_results(self) -> None:
        self._mock_upstream([])
        response = self._client.get("/journeys/search?date=2024-09-12&from=BUE&to=MAD")
        assert response.status_code == 200
        assert response.json() == []

    def test_upstream_failure_returns_502(self) -> None:
        mock = AsyncMock()
        mock.list_all.side_effect = Exception("upstream down")
        app.dependency_overrides[get_flight_events_client] = lambda: mock
        response = self._client.get("/journeys/search?date=2024-09-12&from=BUE&to=MAD")
        assert response.status_code == 502

    def test_invalid_date_returns_422(self) -> None:
        response = self._client.get("/journeys/search?date=not-a-date&from=BUE&to=MAD")
        assert response.status_code == 422

    def test_invalid_city_code_returns_422(self) -> None:
        response = self._client.get("/journeys/search?date=2024-09-12&from=bu&to=MAD")
        assert response.status_code == 422

    def test_departure_time_format_is_correct(self) -> None:
        self._mock_upstream([
            make_flight(
                "IB100", "BUE", "MAD",
                datetime(2024, 9, 12, 12, 0, tzinfo=UTC),
                datetime(2024, 9, 13, 0, 0, tzinfo=UTC),
            )
        ])
        response = self._client.get("/journeys/search?date=2024-09-12&from=BUE&to=MAD")
        path = response.json()[0]["path"][0]
        assert path["departure_time"] == "2024-09-12 12:00"
        assert path["arrival_time"] == "2024-09-13 00:00"
