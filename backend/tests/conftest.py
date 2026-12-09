"""Fixtures : base SQLite en memoire, app FastAPI isolee, jetons de test."""
import os

os.environ.setdefault("AOCO_VIEWER_TOKENS", "test-viewer")
os.environ.setdefault("AOCO_EDITOR_TOKENS", "test-editor")
os.environ.setdefault("AOCO_ADMIN_TOKENS", "test-admin")

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401
from app.api.routes import router as public_router
from app.api.routes_review import router as review_router
from app.db import Base, get_db


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session):
    app = FastAPI()
    app.include_router(public_router, prefix="/api")
    app.include_router(review_router, prefix="/api")

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def seed(db_session):
    """Une organisation, une source, trois evenements (publie, en attente, sans montant)."""
    from datetime import date

    from app.models import Event, Organization, Source

    org = Organization(slug="fao", display_name="FAO", sector="Agro")
    src = Source(source_type="iati", publisher="IATI Registry", url="https://iatistandard.org")
    db_session.add_all([org, src])
    db_session.flush()

    ev_publie = Event(
        event_type="financing", external_id="XI-IATI-fao-001",
        title="Appui agricole", amount=1500000, currency="USD",
        amount_status="published", event_date=date(2026, 11, 17),
        country_code="BJ", status="published", verification_status="verified",
        source_id=src.id, organization_id=org.id,
    )
    ev_attente = Event(
        event_type="financing", external_id="XI-IATI-fao-002",
        title="Nouvelle activite en revue", amount=None, currency=None,
        amount_status="not_published", country_code="TG",
        status="pending_review", source_id=src.id, organization_id=org.id,
    )
    ev_publie_sans_montant = Event(
        event_type="financing", external_id="XI-IATI-fao-003",
        title="Activite sans montant publié", amount=None,
        amount_status="not_published", country_code="SN",
        status="published", verification_status="partially_verified",
        source_id=src.id, organization_id=org.id,
    )
    db_session.add_all([ev_publie, ev_attente, ev_publie_sans_montant])
    db_session.commit()

    return {"org": org, "source": src, "events": [ev_publie, ev_attente, ev_publie_sans_montant]}
