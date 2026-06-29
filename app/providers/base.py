from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.schemas import BuyingCommittee, CompanyResolution


class EnrichmentProvider(ABC):
    """Resolves anonymous IPs into likely company identities."""

    @abstractmethod
    async def resolve_company_from_ip(self, ip_address: str) -> CompanyResolution | None:
        raise NotImplementedError


class PeopleProvider(ABC):
    """Returns likely buying committee contacts for a company."""

    @abstractmethod
    async def get_buying_committee(self, company_domain: str) -> BuyingCommittee:
        raise NotImplementedError


class OutboundProvider(ABC):
    """Delivers generated outbound summaries to sales channels."""

    @abstractmethod
    async def send_signal(self, text: str) -> None:
        raise NotImplementedError
