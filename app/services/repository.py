from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import PageHitIn
from app.models.tables import BuyingSignalRecord, CompanyVisit, PageHit


class OracleRepository:
    """Persistence layer for tracking visits, aggregations, and generated signals."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_page_hit(self, payload: PageHitIn) -> PageHit:
        hit = PageHit(
            ip_address=payload.ip_address,
            path=payload.path,
            user_agent=payload.user_agent,
            session_id=payload.session_id,
            referrer=payload.referrer,
            occurred_at=payload.occurred_at or datetime.utcnow(),
        )
        self.session.add(hit)
        await self.session.flush()
        return hit

    async def upsert_company_visit(
        self,
        company_name: str,
        company_domain: str,
        industry: str | None,
        employee_count: int | None,
        latest_path: str,
        confidence: float,
        minutes_to_add: float,
    ) -> CompanyVisit:
        query: Select[tuple[CompanyVisit]] = select(CompanyVisit).where(
            CompanyVisit.company_domain == company_domain,
        )
        result = await self.session.execute(query)
        visit = result.scalar_one_or_none()
        if visit is None:
            visit = CompanyVisit(
                company_name=company_name,
                company_domain=company_domain,
                industry=industry,
                employee_count=employee_count,
                latest_path=latest_path,
                visit_count_48h=1,
                total_minutes_estimate=minutes_to_add,
                confidence=confidence,
            )
            self.session.add(visit)
        else:
            visit.latest_path = latest_path
            visit.visit_count_48h += 1
            visit.total_minutes_estimate += minutes_to_add
            visit.confidence = max(visit.confidence, confidence)
        await self.session.flush()
        return visit

    async def get_recent_paths_by_company(self, company_domain: str, limit: int = 10) -> list[str]:
        cutoff = datetime.utcnow() - timedelta(hours=48)
        stmt = (
            select(PageHit.path)
            .where(PageHit.occurred_at >= cutoff)
            .order_by(PageHit.occurred_at.asc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def save_signal(self, signal_data: dict[str, str | float]) -> BuyingSignalRecord:
        record = BuyingSignalRecord(**signal_data)
        self.session.add(record)
        await self.session.flush()
        return record

    async def count_hits(self) -> int:
        result = await self.session.execute(select(func.count(PageHit.id)))
        return int(result.scalar_one())
