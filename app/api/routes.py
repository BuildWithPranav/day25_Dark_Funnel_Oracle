from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.schemas import BuyingSignal, HealthResponse, PageHitIn
from app.providers.factory import get_enrichment_provider, get_outbound_provider, get_people_provider
from app.services.oracle import DarkFunnelOracleService

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post("/v1/events/page-hit", response_model=BuyingSignal | None)
async def ingest_page_hit(
    payload: PageHitIn,
    x_webhook_secret: str = Header(default=""),
    session: AsyncSession = Depends(get_db_session),
) -> BuyingSignal | None:
    settings = get_settings()
    if x_webhook_secret != settings.webhook_secret:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook secret")

    service = DarkFunnelOracleService(
        session=session,
        enrichment_provider=get_enrichment_provider(settings),
        people_provider=get_people_provider(settings),
        outbound_provider=get_outbound_provider(settings),
    )
    return await service.ingest_page_hit(payload)
