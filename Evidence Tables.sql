--BEGIN;

CREATE TABLE IF NOT EXISTS testlibrary.device_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID NOT NULL
        REFERENCES testlibrary.research_sources(id) ON DELETE RESTRICT,
    research_run_id UUID NOT NULL
        REFERENCES testlibrary.research_runs(id) ON DELETE RESTRICT,

    -- Each claim is attached to exactly one device-related target.
    manufacturer_id UUID
        REFERENCES testlibrary.manufacturers(id) ON DELETE RESTRICT,
    device_model_id UUID
        REFERENCES testlibrary.device_models(id) ON DELETE RESTRICT,
    device_measurement_id UUID
        REFERENCES testlibrary.device_measurements(id) ON DELETE RESTRICT,

    claim_title VARCHAR(500) NOT NULL,
    claim_description TEXT NOT NULL,
    evidence_excerpt TEXT,
    evidence_direction VARCHAR(20) NOT NULL DEFAULT 'supports'
        CHECK (evidence_direction IN ('supports', 'contradicts', 'neutral')),
    verification_status VARCHAR(30) NOT NULL DEFAULT 'unreviewed'
        CHECK (verification_status IN ('unreviewed', 'reviewed', 'accepted', 'rejected')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_device_evidence_single_target
        CHECK (num_nonnulls(manufacturer_id, device_model_id, device_measurement_id) = 1)
);

CREATE TABLE IF NOT EXISTS testlibrary.software_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    software_product_id UUID NOT NULL
        REFERENCES testlibrary.software_products(id) ON DELETE RESTRICT,
    source_id UUID NOT NULL
        REFERENCES testlibrary.research_sources(id) ON DELETE RESTRICT,
    research_run_id UUID NOT NULL
        REFERENCES testlibrary.research_runs(id) ON DELETE RESTRICT,
    claim_title VARCHAR(500) NOT NULL,
    claim_description TEXT NOT NULL,
    evidence_excerpt TEXT,
    evidence_direction VARCHAR(20) NOT NULL DEFAULT 'supports'
        CHECK (evidence_direction IN ('supports', 'contradicts', 'neutral')),
    verification_status VARCHAR(30) NOT NULL DEFAULT 'unreviewed'
        CHECK (verification_status IN ('unreviewed', 'reviewed', 'accepted', 'rejected')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_device_evidence_source
    ON testlibrary.device_evidence(source_id);
CREATE INDEX IF NOT EXISTS idx_device_evidence_run
    ON testlibrary.device_evidence(research_run_id);
CREATE INDEX IF NOT EXISTS idx_device_evidence_manufacturer
    ON testlibrary.device_evidence(manufacturer_id);
CREATE INDEX IF NOT EXISTS idx_device_evidence_device
    ON testlibrary.device_evidence(device_model_id);
CREATE INDEX IF NOT EXISTS idx_device_evidence_device_measurement
    ON testlibrary.device_evidence(device_measurement_id);
CREATE INDEX IF NOT EXISTS idx_device_evidence_verification
    ON testlibrary.device_evidence(verification_status);

CREATE INDEX IF NOT EXISTS idx_software_evidence_product
    ON testlibrary.software_evidence(software_product_id);
CREATE INDEX IF NOT EXISTS idx_software_evidence_source
    ON testlibrary.software_evidence(source_id);
CREATE INDEX IF NOT EXISTS idx_software_evidence_run
    ON testlibrary.software_evidence(research_run_id);
CREATE INDEX IF NOT EXISTS idx_software_evidence_verification
    ON testlibrary.software_evidence(verification_status);

--COMMIT;