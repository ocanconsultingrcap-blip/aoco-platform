-- AOCO - schema initial (PostgreSQL)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug VARCHAR UNIQUE NOT NULL,
    legal_name VARCHAR,
    display_name VARCHAR NOT NULL,
    organization_type VARCHAR,
    sector VARCHAR,
    website VARCHAR,
    iati_publisher_ids JSONB,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS organization_aliases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    alias VARCHAR NOT NULL,
    alias_type VARCHAR DEFAULT 'name',
    confidence NUMERIC(3,2) DEFAULT 1.00
);

CREATE TABLE IF NOT EXISTS sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type VARCHAR NOT NULL,
    publisher VARCHAR NOT NULL,
    title VARCHAR,
    url VARCHAR,
    accessed_at TIMESTAMPTZ DEFAULT now(),
    content_hash VARCHAR,
    reliability VARCHAR DEFAULT 'primary'
);

CREATE TABLE IF NOT EXISTS events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type VARCHAR NOT NULL,
    external_id VARCHAR,
    title VARCHAR NOT NULL,
    amount NUMERIC(18,2),
    currency VARCHAR(3),
    amount_status VARCHAR DEFAULT 'not_published',
    event_date DATE,
    country_code VARCHAR(2),
    sector VARCHAR,
    status VARCHAR DEFAULT 'pending_review',
    verification_status VARCHAR DEFAULT 'unverified',
    confidence NUMERIC(3,2) DEFAULT 0.50,
    source_id UUID NOT NULL REFERENCES sources(id),
    organization_id UUID REFERENCES organizations(id),
    raw_payload JSONB,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    CONSTRAINT uq_events_source_external UNIQUE (source_id, external_id)
);

CREATE INDEX IF NOT EXISTS idx_events_external_id ON events (external_id);
CREATE INDEX IF NOT EXISTS idx_events_status ON events (status);
CREATE INDEX IF NOT EXISTS idx_events_country ON events (country_code);

CREATE TABLE IF NOT EXISTS event_country_allocations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    country_code VARCHAR(2) NOT NULL,
    allocation_method VARCHAR DEFAULT 'unknown',
    allocated_amount NUMERIC(18,2)
);

CREATE TABLE IF NOT EXISTS event_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    version INT NOT NULL,
    payload JSONB NOT NULL,
    changed_by VARCHAR,
    change_reason VARCHAR,
    created_at TIMESTAMPTZ DEFAULT now(),
    CONSTRAINT uq_event_versions UNIQUE (event_id, version)
);

CREATE TABLE IF NOT EXISTS collection_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type VARCHAR NOT NULL,
    country_code VARCHAR(2),
    started_at TIMESTAMPTZ DEFAULT now(),
    finished_at TIMESTAMPTZ,
    status VARCHAR DEFAULT 'running',
    records_fetched INT DEFAULT 0,
    records_created INT DEFAULT 0,
    records_updated INT DEFAULT 0,
    records_rejected INT DEFAULT 0,
    error_message VARCHAR
);

CREATE TABLE IF NOT EXISTS audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor VARCHAR,
    action VARCHAR NOT NULL,
    entity_type VARCHAR,
    entity_id UUID,
    payload JSONB,
    created_at TIMESTAMPTZ DEFAULT now()
);
