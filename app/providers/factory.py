from app.core.config import Settings
from app.providers.base import EnrichmentProvider, OutboundProvider, PeopleProvider
from app.providers.mock import MockEnrichmentProvider, MockOutboundProvider, MockPeopleProvider
from app.providers.slack import SlackOutboundProvider


def get_enrichment_provider(settings: Settings) -> EnrichmentProvider:
    """Provider-agnostic enrichment resolver factory."""

    return MockEnrichmentProvider()


def get_people_provider(settings: Settings) -> PeopleProvider:
    """Provider-agnostic buying committee provider factory."""

    return MockPeopleProvider()


def get_outbound_provider(settings: Settings) -> OutboundProvider:
    """Return Slack provider when credentials are configured, otherwise no-op mock."""

    if settings.slack_bot_token:
        return SlackOutboundProvider(token=settings.slack_bot_token, channel=settings.slack_channel)
    return MockOutboundProvider()
