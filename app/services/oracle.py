from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.flows.dark_funnel_flow import run_dark_funnel_flow
from app.models.schemas import BuyingSignal, PageHitIn
from app.providers.base import EnrichmentProvider, OutboundProvider, PeopleProvider
from app.services.repository import OracleRepository


class DarkFunnelOracleService:
    """Application service that ingests page hits and produces account-level sales signals."""

    def __init__(
        self,
        session: AsyncSession,
        enrichment_provider: EnrichmentProvider,
        people_provider: PeopleProvider,
        outbound_provider: OutboundProvider,
    ) -> None:
        self._session = session
        self._repo = OracleRepository(session)
        self._enrichment_provider = enrichment_provider
        self._people_provider = people_provider
        self._outbound_provider = outbound_provider

    async def ingest_page_hit(self, payload: PageHitIn) -> BuyingSignal | None:
        await self._repo.create_page_hit(payload)
        resolution = await self._enrichment_provider.resolve_company_from_ip(payload.ip_address)
        if resolution is None:
            await self._session.commit()
            return None

        visit = await self._repo.upsert_company_visit(
            company_name=resolution.company_name,
            company_domain=resolution.company_domain,
            industry=resolution.industry,
            employee_count=resolution.employee_count,
            latest_path=payload.path,
            confidence=resolution.confidence,
            minutes_to_add=3.5,
        )
        paths = await self._repo.get_recent_paths_by_company(resolution.company_domain)
        committee = await self._people_provider.get_buying_committee(resolution.company_domain)
        signal = await run_dark_funnel_flow(
            resolution=resolution,
            committee=committee,
            paths=paths,
            visit_count_48h=visit.visit_count_48h,
            total_minutes_estimate=visit.total_minutes_estimate,
        )
        await self._repo.save_signal(
            {
                "company_domain": signal.company_domain,
                "company_name": signal.company_name,
                "urgency": signal.urgency,
                "score": signal.score,
                "likely_pain_point": signal.likely_pain_point,
                "evidence": "\n".join(signal.evidence),
                "outbound_subject": signal.recommended_email_subject,
                "outbound_body": signal.recommended_email_body,
                "slack_summary": signal.slack_summary,
            }
        )
        await self._outbound_provider.send_signal(
            text=f"{signal.slack_summary}\nSubject: {signal.recommended_email_subject}\n{signal.recommended_email_body}"
        )
        await self._session.commit()
        return signal
