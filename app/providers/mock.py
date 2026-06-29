from __future__ import annotations

import hashlib

from app.models.schemas import BuyingCommittee, CompanyResolution, ContactRecord
from app.providers.base import EnrichmentProvider, OutboundProvider, PeopleProvider


class MockEnrichmentProvider(EnrichmentProvider):
    """Deterministic mock resolver for local dev and tests."""

    async def resolve_company_from_ip(self, ip_address: str) -> CompanyResolution | None:
        digest = hashlib.sha256(ip_address.encode("utf-8")).hexdigest()
        bucket = int(digest[:2], 16)
        companies = [
            ("Stripe", "stripe.com", "Fintech", 8000),
            ("Cloudflare", "cloudflare.com", "Infrastructure", 3500),
            ("Datadog", "datadoghq.com", "Observability", 6500),
            ("Snowflake", "snowflake.com", "Data Platform", 7500),
        ]
        name, domain, industry, size = companies[bucket % len(companies)]
        return CompanyResolution(
            company_name=name,
            company_domain=domain,
            industry=industry,
            employee_count=size,
            confidence=0.74,
        )


class MockPeopleProvider(PeopleProvider):
    """Returns plausible executive contacts for the account."""

    async def get_buying_committee(self, company_domain: str) -> BuyingCommittee:
        company = company_domain.split(".")[0].title()
        contacts = [
            ContactRecord(
                full_name=f"Alex {company}",
                title="VP Engineering",
                email=f"alex@{company_domain}",
                linkedin_url=f"https://www.linkedin.com/in/alex-{company.lower()}",
                seniority="vp",
            ),
            ContactRecord(
                full_name=f"Jordan {company}",
                title="CTO",
                email=f"jordan@{company_domain}",
                linkedin_url=f"https://www.linkedin.com/in/jordan-{company.lower()}",
                seniority="c_level",
            ),
            ContactRecord(
                full_name=f"Taylor {company}",
                title="Head of Procurement",
                email=f"taylor@{company_domain}",
                linkedin_url=f"https://www.linkedin.com/in/taylor-{company.lower()}",
                seniority="director",
            ),
        ]
        return BuyingCommittee(company_domain=company_domain, contacts=contacts)


class MockOutboundProvider(OutboundProvider):
    """No-op outbound channel for local development."""

    async def send_signal(self, text: str) -> None:
        return None
