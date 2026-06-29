from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PageHitIn(BaseModel):
    """Inbound tracking event from server-side website instrumentation."""

    ip_address: str = Field(..., examples=["203.0.113.10"])
    path: str = Field(..., examples=["/pricing/enterprise"])
    user_agent: str | None = None
    session_id: str | None = None
    occurred_at: datetime | None = None
    referrer: str | None = None


class HealthResponse(BaseModel):
    status: Literal["ok"]


class CompanyResolution(BaseModel):
    company_name: str
    company_domain: str
    industry: str | None = None
    employee_count: int | None = None
    confidence: float = Field(ge=0.0, le=1.0)


class ContactRecord(BaseModel):
    full_name: str
    title: str
    email: str | None = None
    linkedin_url: str | None = None
    seniority: str | None = None


class BuyingCommittee(BaseModel):
    company_domain: str
    contacts: list[ContactRecord]


class BuyingSignal(BaseModel):
    company_domain: str
    company_name: str
    score: float
    urgency: Literal["low", "medium", "high", "critical"]
    likely_pain_point: str
    evidence: list[str]
    recommended_exec_titles: list[str]
    recommended_email_subject: str
    recommended_email_body: str
    slack_summary: str


class PageHitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ip_address: str
    path: str
    session_id: str | None
    occurred_at: datetime
