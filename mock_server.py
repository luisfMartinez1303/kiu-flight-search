"""Mock server simulating the upstream flight-events API.

Exposes GET /flight-events with hardcoded events for local development.
Run on port 8001:
    uvicorn mock_server:app --port 8001

The main service must point to this server:
    EVENTS_API_URL=http://localhost:8001 uvicorn app.main:app --reload
"""
import uvicorn
from fastapi import FastAPI

app = FastAPI(title="Flight Events Mock", version="0.1.0", docs_url="/docs")

# ---------------------------------------------------------------------------
# Hardcoded flight events
# Designed to cover all business rule scenarios:
#
#   BUE → MAD  (direct)                                search: BUE→MAD  2024-09-12
#   BUE → SCL → MAD  (connection 2h, valid)            search: BUE→MAD  2024-09-12
#   BUE → MAD → PMI  (connection 2h, valid)            search: BUE→PMI  2024-09-12
#   BUE → MAD → PMI  via IB500 (connection 6h, DISCARDED)
# ---------------------------------------------------------------------------
FLIGHT_EVENTS = [
    {
        "flight_number": "IB100",
        "departure_city": "BUE",
        "arrival_city": "MAD",
        "departure_datetime": "2024-09-12T12:00:00Z",
        "arrival_datetime": "2024-09-13T00:00:00Z",
    },
    {
        "flight_number": "IB200",
        "departure_city": "MAD",
        "arrival_city": "PMI",
        "departure_datetime": "2024-09-13T02:00:00Z",
        "arrival_datetime": "2024-09-13T03:00:00Z",
    },
    {
        "flight_number": "IB300",
        "departure_city": "BUE",
        "arrival_city": "SCL",
        "departure_datetime": "2024-09-12T08:00:00Z",
        "arrival_datetime": "2024-09-12T11:00:00Z",
    },
    {
        "flight_number": "IB400",
        "departure_city": "SCL",
        "arrival_city": "MAD",
        "departure_datetime": "2024-09-12T13:00:00Z",
        "arrival_datetime": "2024-09-13T02:00:00Z",
    },
    {
        "flight_number": "IB500",
        "departure_city": "MAD",
        "arrival_city": "PMI",
        "departure_datetime": "2024-09-13T06:00:00Z",
        "arrival_datetime": "2024-09-13T07:00:00Z",
    },
]


@app.get("/flight-events", summary="Returns all available flight events")
def get_flight_events() -> list[dict]:
    """Returns all hardcoded flight events.

    Output:
        List of flight event objects matching the upstream API contract.
    """
    return FLIGHT_EVENTS


if __name__ == "__main__":
    uvicorn.run("mock_server:app", host="127.0.0.1", port=8001, reload=True)
