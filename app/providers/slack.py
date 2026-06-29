from __future__ import annotations

from slack_sdk.web.async_client import AsyncWebClient

from app.providers.base import OutboundProvider


class SlackOutboundProvider(OutboundProvider):
    """Sends buying signals to a Slack channel for SDR follow-up."""

    def __init__(self, token: str, channel: str) -> None:
        self._channel = channel
        self._client = AsyncWebClient(token=token)

    async def send_signal(self, text: str) -> None:
        await self._client.chat_postMessage(channel=self._channel, text=text)
