
BEGIN;

-- 1. Research sources
CREATE TABLE IF NOT EXISTS testlibrary.research_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    title TEXT NOT NULL,

    source_type VARCHAR(50) NOT NULL
        CHECK (source_type IN (
            'manufacturer_manual',
            'manufacturer_website',
            'product_specification',
            'research_paper',
            'clinical_study',
            'regulatory_database',
            'independent_review',
            'vendor_listing',
            'other'
        )),

    publisher VARCHAR(255),
    author TEXT,
    source_url TEXT,
    doi VARCHAR(255),
    publication_date DATE,
    access_date DATE DEFAULT CURRENT_DATE,

    description TEXT,
    source_identifier TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Evidence records
CREATE TABLE IF NOT EXISTS testlibrary.device_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    source_id UUID NOT NULL
        REFERENCES testlibrary.research_sources(id),

    -- Evidence can refer to one specific database entity.
    manufacturer_id UUID
        REFERENCES testlibrary.manufacturers(id),

    device_model_id UUID
        REFERENCES testlibrary.device_models(id),

    device_measurement_id UUID
        REFERENCES testlibrary.device_measurements(id),

    sensor_id UUID
        REFERENCES testlibrary.device_sensors(id),

    data_interface_id UUID
        REFERENCES testlibrary.device_data_interfaces(id),

    test_id UUID
        REFERENCES testlibrary.tests(id),

    measurement_id UUID
        REFERENCES testlibrary.measurements(id),

    -- What the source says
    claim_title VARCHAR(500) NOT NULL,
    claim_description TEXT NOT NULL,

    evidence_excerpt TEXT,
    page_number VARCHAR(50),
    section_reference TEXT,

    evidence_direction VARCHAR(20) NOT NULL DEFAULT 'supports'
        CHECK (evidence_direction IN (
            'supports',
            'contradicts',
            'neutral'
        )),

    evidence_strength VARCHAR(20) DEFAULT 'not_assessed'
        CHECK (evidence_strength IN (
            'strong',
            'moderate',
            'limited',
            'not_assessed'
        )),

    verification_status VARCHAR(30) DEFAULT 'unreviewed'
        CHECK (verification_status IN (
            'unreviewed',
            'reviewed',
            'accepted',
            'rejected'
        )),

    reviewer_notes TEXT,
    reviewed_by VARCHAR(255),
    reviewed_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    -- Require exactly one evidence target.
    CONSTRAINT chk_evidence_single_target CHECK (
        num_nonnulls(
            manufacturer_id,
            device_model_id,
            device_measurement_id,
            sensor_id,
            data_interface_id,
            test_id,
            measurement_id
        ) = 1
    )
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_sources_type
    ON testlibrary.research_sources(source_type);

CREATE INDEX IF NOT EXISTS idx_evidence_source
    ON testlibrary.device_evidence(source_id);

CREATE INDEX IF NOT EXISTS idx_evidence_device
    ON testlibrary.device_evidence(device_model_id);

CREATE INDEX IF NOT EXISTS idx_evidence_device_measurement
    ON testlibrary.device_evidence(device_measurement_id);

CREATE INDEX IF NOT EXISTS idx_evidence_interface
    ON testlibrary.device_evidence(data_interface_id);

CREATE INDEX IF NOT EXISTS idx_evidence_test
    ON testlibrary.device_evidence(test_id);

CREATE INDEX IF NOT EXISTS idx_evidence_measurement
    ON testlibrary.device_evidence(measurement_id);

CREATE INDEX IF NOT EXISTS idx_evidence_verification
    ON testlibrary.device_evidence(verification_status);

COMMIT;