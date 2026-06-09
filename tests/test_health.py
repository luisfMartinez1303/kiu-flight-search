"""Tests for the health endpoint."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


class TestHealthEndpoint:
    """Validates GET /health behavior."""

    def setup_method(self) -> None:
        self._client = TestClient(app)

    def test_returns_200_with_status_ok(self) -> None:
        response = self._client.get("/health")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "ok"
        assert "service" in body
        assert "version" in body
