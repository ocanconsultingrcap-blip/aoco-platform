import uuid
from datetime import date, datetime
from sqlalchemy import (
    String, Numeric, Date, DateTime, ForeignKey, JSON,
    UniqueConstraint, func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base


def pk():
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = pk()
    slug: Mapped[str] = mapped_column(String, unique=True)
    legal_name: Mapped[str | None]
    display_name: Mapped[str]
    organization_type: Mapped[str | None]
    sector: Mapped[str | None]
    website: Mapped[str | None]
    # Identifiants IATI de l'editeur : seuls rapprochements automatiques autorises
    iati_publisher_ids: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class OrganizationAlias(Base):
    __tablename__ = "organization_aliases"

    id: Mapped[uuid.UUID] = pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE")
    )
    alias: Mapped[str]
    alias_type: Mapped[str] = mapped_column(String, default="name")
    confidence: Mapped[float] = mapped_column(Numeric(3, 2), default=1.00)


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[uuid.UUID] = pk()
    source_type: Mapped[str]
    publisher: Mapped[str]
    title: Mapped[str | None]
    url: Mapped[str | None]
    accessed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    content_hash: Mapped[str | None]
    reliability: Mapped[str] = mapped_column(String, default="primary")


class Event(Base):
    __tablename__ = "events"

    id: Mapped[uuid.UUID] = pk()
    event_type: Mapped[str]
    external_id: Mapped[str | None]
    title: Mapped[str]
    amount: Mapped[float | None] = mapped_column(Numeric(18, 2))
    currency: Mapped[str | None] = mapped_column(String(3))
    amount_status: Mapped[str] = mapped_column(String, default="not_published")
    event_date: Mapped[date | None]
    country_code: Mapped[str | None] = mapped_column(String(2))
    sector: Mapped[str | None]
    status: Mapped[str] = mapped_column(String, default="pending_review")
    verification_status: Mapped[str] = mapped_column(String, default="unverified")
    confidence: Mapped[float] = mapped_column(Numeric(3, 2), default=0.50)
    source_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sources.id"))
    organization_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("organizations.id")
    )
    raw_payload: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        UniqueConstraint("source_id", "external_id"),
    )


class EventCountryAllocation(Base):
    __tablename__ = "event_country_allocations"

    id: Mapped[uuid.UUID] = pk()
    event_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE")
    )
    country_code: Mapped[str] = mapped_column(String(2))
    allocation_method: Mapped[str] = mapped_column(String, default="unknown")
    allocated_amount: Mapped[float | None] = mapped_column(Numeric(18, 2))


class EventVersion(Base):
    __tablename__ = "event_versions"

    id: Mapped[uuid.UUID] = pk()
    event_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE")
    )
    version: Mapped[int]
    payload: Mapped[dict] = mapped_column(JSON)
    changed_by: Mapped[str | None]
    change_reason: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint("event_id", "version"),
    )


class CollectionRun(Base):
    __tablename__ = "collection_runs"

    id: Mapped[uuid.UUID] = pk()
    source_type: Mapped[str]
    country_code: Mapped[str | None] = mapped_column(String(2))
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    finished_at: Mapped[datetime | None]
    status: Mapped[str] = mapped_column(String, default="running")
    records_fetched: Mapped[int] = mapped_column(default=0)
    records_created: Mapped[int] = mapped_column(default=0)
    records_updated: Mapped[int] = mapped_column(default=0)
    records_rejected: Mapped[int] = mapped_column(default=0)
    error_message: Mapped[str | None]
