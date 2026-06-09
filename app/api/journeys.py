"""Journeys search endpoint."""
from __future__ import annotations

import logging
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from app.dependencies import get_flight_events_client, get_journey_finder
from app.schemas.journey import JourneyOut
from app.services.flight_events_client import FlightEventsClient
from app.services.journey_finder import JourneyFinder

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/journeys", tags=["journeys"])


@router.get("/search", status_code=status.HTTP_200_OK, summary="Search flight journeys")
async def search_journeys(
    search_date: date = Query(..., alias="date"),
    from_city: str = Query(..., alias="from", min_length=3, max_length=3, pattern="^[A-Z]{3}$"),
    to_city: str = Query(..., alias="to", min_length=3, max_length=3, pattern="^[A-Z]{3}$"),
    client: FlightEventsClient = Depends(get_flight_events_client),
    finder: JourneyFinder = Depends(get_journey_finder),
) -> JSONResponse:
    """Returns all available journeys for a given date, origin and destination.

    Input:
        date: Departure date of the first flight in UTC (YYYY-MM-DD).
        from: IATA origin city code (3 uppercase letters).
        to: IATA destination city code (3 uppercase letters).
    Output:
        JSON list of journeys ordered by number of segments. HTTP 200.
        Empty list if no journeys are found.
    Raises:
        HTTP 422: Invalid query parameters.
        HTTP 502: Upstream flight-events API unavailable.
        HTTP 500: Unexpected internal error.
    """
    logger.info("Search request: from=%s to=%s date=%s", from_city, to_city, search_date)

    try:
        events = await client.list_all()
    except Exception:
        logger.exception("Failed to fetch events from upstream")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Upstream service unavailable",
        ) from None

    try:
        journeys = finder.find(
            events=events,
            search_date=search_date,
            from_city=from_city,
            to_city=to_city,
        )
        result = [JourneyOut.from_journey(j) for j in journeys]
        logger.info(
            "Search result: from=%s to=%s date=%s journeys=%d",
            from_city, to_city, search_date, len(journeys),
        )
        return JSONResponse(content=[r.model_dump(by_alias=True) for r in result])
    except Exception:
        logger.exception("Journey search failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error",
        ) from None
