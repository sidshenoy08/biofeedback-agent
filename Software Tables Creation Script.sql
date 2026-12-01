
-- 1. Software applications and platforms
CREATE TABLE IF NOT EXISTS testlibrary.software_products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    manufacturer_id UUID REFERENCES testlibrary.manufacturers(id),

    software_name VARCHAR(255) NOT NULL,
    software_type VARCHAR(100),
    description TEXT,

    website_url TEXT,
    product_url TEXT,

    supported_platforms JSONB DEFAULT '[]'::jsonb,
    technical_specifications JSONB DEFAULT '{}'::jsonb,

    pricing_model VARCHAR(100),
    pricing_details TEXT,

    regulatory_status VARCHAR(100) DEFAULT 'unknown',

    verification_status VARCHAR(100) DEFAULT 'ai_discovered',

    last_verified_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);


-- 2. Measurements supported by each software product
CREATE TABLE IF NOT EXISTS testlibrary.software_measurements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    software_product_id UUID NOT NULL
        REFERENCES testlibrary.software_products(id) ON DELETE CASCADE,

    measurement_id UUID NOT NULL
        REFERENCES testlibrary.measurements(id),

    capability_level VARCHAR(50),
    output_type VARCHAR(50),

    verification_status VARCHAR(100) DEFAULT 'ai_discovered',
    notes TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE (software_product_id, measurement_id)
);


-- 3. Software integrations, APIs, SDKs, and exports
CREATE TABLE IF NOT EXISTS testlibrary.software_integrations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    software_product_id UUID NOT NULL
        REFERENCES testlibrary.software_products(id) ON DELETE CASCADE,

    integration_type VARCHAR(100) NOT NULL,
    integration_name VARCHAR(255),

    description TEXT,
    available BOOLEAN DEFAULT FALSE,

    documentation_url TEXT,
    supported_formats JSONB DEFAULT '[]'::jsonb,

    verification_status VARCHAR(100) DEFAULT 'ai_discovered',
    notes TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);


-- 4. Evidence specifically associated with software
CREATE TABLE IF NOT EXISTS testlibrary.software_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    software_product_id UUID NOT NULL
        REFERENCES testlibrary.software_products(id) ON DELETE CASCADE,

    source_id UUID REFERENCES testlibrary.research_sources(id),

    claim_title VARCHAR(255),
    claim_description TEXT,
    evidence_excerpt TEXT,

    verification_status VARCHAR(100) DEFAULT 'ai_discovered',
    evidence_strength VARCHAR(100) DEFAULT 'not_assessed',

    created_at TIMESTAMPTZ DEFAULT NOW()
);


-- Indexes for faster searches
CREATE INDEX IF NOT EXISTS idx_software_products_name
    ON testlibrary.software_products(software_name);

CREATE INDEX IF NOT EXISTS idx_software_measurements_measurement
    ON testlibrary.software_measurements(measurement_id);

CREATE INDEX IF NOT EXISTS idx_software_integrations_product
    ON testlibrary.software_integrations(software_product_id);

CREATE INDEX IF NOT EXISTS idx_software_evidence_product
    ON testlibrary.software_evidence(software_product_id);
