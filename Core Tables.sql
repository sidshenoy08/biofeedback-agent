--BEGIN;

--CREATE EXTENSION IF NOT EXISTS pgcrypto;
--CREATE SCHEMA IF NOT EXISTS testlibrary;

CREATE TABLE IF NOT EXISTS testlibrary.manufacturers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    website TEXT,
    headquarters_country VARCHAR(100),
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS testlibrary.measurements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    data_type VARCHAR(30) NOT NULL
        CHECK (data_type IN ('numeric', 'categorical', 'waveform', 'event', 'derived')),
    canonical_unit VARCHAR(50),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_measurements_name
    ON testlibrary.measurements(name);

--COMMIT;