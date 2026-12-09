--BEGIN;

CREATE TABLE IF NOT EXISTS testlibrary.software_products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    manufacturer_id UUID
        REFERENCES testlibrary.manufacturers(id) ON DELETE RESTRICT,
    software_name VARCHAR(255) NOT NULL,
    software_type VARCHAR(100),
    description TEXT,
    website_url TEXT,
    product_url TEXT,
    supported_platforms JSONB NOT NULL DEFAULT '[]'::JSONB,
    technical_specifications JSONB NOT NULL DEFAULT '{}'::JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS testlibrary.software_measurements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    software_product_id UUID NOT NULL
        REFERENCES testlibrary.software_products(id) ON DELETE CASCADE,
    measurement_id UUID NOT NULL
        REFERENCES testlibrary.measurements(id) ON DELETE RESTRICT,
    capability_level VARCHAR(30) NOT NULL
        CHECK (capability_level IN ('native', 'via_software', 'third_party')),
    output_type VARCHAR(30) NOT NULL
        CHECK (output_type IN ('raw', 'processed', 'derived')),
    verification_status VARCHAR(30) NOT NULL DEFAULT 'unverified'
        CHECK (verification_status IN (
            'unverified', 'manufacturer_documented', 'independently_verified'
        )),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (software_product_id, measurement_id)
);

CREATE INDEX IF NOT EXISTS idx_software_products_name
    ON testlibrary.software_products(software_name);
CREATE INDEX IF NOT EXISTS idx_software_products_manufacturer
    ON testlibrary.software_products(manufacturer_id);
CREATE INDEX IF NOT EXISTS idx_software_measurements_measurement
    ON testlibrary.software_measurements(measurement_id);

--COMMIT;