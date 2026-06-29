from __future__ import annotations

from crewai.flow.flow import Flow, start
from pydantic import BaseModel, Field

from app.models.schemas import BuyingCommittee, BuyingSignal, CompanyResolution
from app.services.scoring import build_signal


class DarkFunnelState(BaseModel):
    """State shared across the production flow."""

    company_name: str = Field(default="")
    company_domain: str = Field(default="")
    visit_count_48h: int = Field(default=0)
    total_minutes_estimate: float = Field(default=0.0)
    paths: list[str] = Field(default_factory=list)
    signal: BuyingSignal | None = None


class DarkFunnelFlow(Flow[DarkFunnelState]):
    """CrewAI Flow wrapper around account signal generation.

    We use a Flow here because you explicitly asked for a CrewAI-based production pattern.
    The first version keeps deterministic scoring local and provider-agnostic so you can
    plug in real enrichment, contact, and LLM message-generation vendors later.
    """

    def __init__(
        self,
        resolution: CompanyResolution,
        committee: BuyingCommittee,
        paths: list[str],
        visit_count_48h: int,
        total_minutes_estimate: float,
    ) -> None:
        super().__init__()
        self._resolution = resolution
        self._committee = committee
        self._paths = paths
        self._visit_count_48h = visit_count_48h
        self._total_minutes_estimate = total_minutes_estimate

    @start()
    def create_signal(self) -> BuyingSignal:
        self.state.company_name = self._resolution.company_name
        self.state.company_domain = self._resolution.company_domain
        self.state.visit_count_48h = self._visit_count_48h
        self.state.total_minutes_estimate = self._total_minutes_estimate
        self.state.paths = self._paths
        signal = build_signal(
            resolution=self._resolution,
            committee=self._committee,
            paths=self._paths,
            visit_count_48h=self._visit_count_48h,
            total_minutes_estimate=self._total_minutes_estimate,
        )
        self.state.signal = signal
        return signal


async def run_dark_funnel_flow(
    resolution: CompanyResolution,
    committee: BuyingCommittee,
    paths: list[str],
    visit_count_48h: int,
    total_minutes_estimate: float,
) -> BuyingSignal:
    """Execute the CrewAI Flow and return the account-level buying signal."""

    flow = DarkFunnelFlow(
        resolution=resolution,
        committee=committee,
        paths=paths,
        visit_count_48h=visit_count_48h,
        total_minutes_estimate=total_minutes_estimate,
    )
    result = flow.kickoff()
    if isinstance(result, BuyingSignal):
        return result
    if flow.state.signal is None:
        raise RuntimeError("Dark funnel flow did not produce a signal.")
    return flow.state.signal
