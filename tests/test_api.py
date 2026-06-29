from __future__ import annotations

from httpx import ASGITransport, AsyncClient

from app.main import app


async def test_health() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_page_hit_ingest() -> None:
    payload = {
        "ip_address": "203.0.113.10",
        "path": "/pricing/enterprise",
        "user_agent": "pytest",
        "session_id": "abc-123",
    }
    headers = {"x-webhook-secret": "change-me"}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/v1/events/page-hit", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data is not None
    assert "company_domain" in data
    assert "slack_summary" in data
