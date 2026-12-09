from pydantic import BaseModel, Field


class ReviewDecision(BaseModel):
    decision: str = Field(description="approve | reject | request_changes | mark_disputed")
    reason: str = Field(min_length=1)
    amount: float | None = None
    organization_id: str | None = None


class OrganizationOut(BaseModel):
    id: str
    slug: str
    display_name: str
    sector: str | None
    metrics: dict


class EventOut(BaseModel):
    id: str
    event_type: str
    title: str
    amount: float | None
    currency: str | None
    amount_status: str
    country_code: str | None
    sector: str | None
    status: str
    verification_status: str
    source: dict
