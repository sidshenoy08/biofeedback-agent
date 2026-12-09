--BEGIN;

CREATE TABLE IF NOT EXISTS testlibrary.device_models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    manufacturer_id UUID NOT NULL
        REFERENCES testlibrary.manufacturers(id) ON DELETE RESTRICT,
    model_name VARCHAR(255) NOT NULL,
    model_number VARCHAR(150),
    description TEXT,
    intended_use TEXT,
    regulatory_status VARCHAR(50) NOT NULL DEFAULT 'unknown'
        CHECK (regulatory_status IN (
            'unknown', 'research_only', 'wellness', 'medical_device', 'other'
        )),
    regulatory_details TEXT,
    product_url TEXT,
    is_discontinued BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (manufacturer_id, model_number)
);

CREATE TABLE IF NOT EXISTS testlibrary.device_measurements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_model_id UUID NOT NULL
        REFERENCES testlibrary.device_models(id) ON DELETE CASCADE,
    measurement_id UUID NOT NULL
        REFERENCES testlibrary.measurements(id) ON DELETE RESTRICT,
    capability_level VARCHAR(30) NOT NULL
        CHECK (capability_level IN ('native', 'via_software', 'third_party')),
    output_type VARCHAR(30) NOT NULL
        CHECK (output_type IN ('raw', 'processed', 'derived')),
    measurement_notes TEXT,
    verification_status VARCHAR(30) NOT NULL DEFAULT 'unverified'
        CHECK (verification_status IN (
            'unverified', 'manufacturer_documented', 'independently_verified'
        )),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (device_model_id, measurement_id)
);

CREATE INDEX IF NOT EXISTS idx_device_models_manufacturer
    ON testlibrary.device_models(manufacturer_id);
CREATE INDEX IF NOT EXISTS idx_device_models_name
    ON testlibrary.device_models(model_name);
CREATE INDEX IF NOT EXISTS idx_device_measurements_device
    ON testlibrary.device_measurements(device_model_id);
CREATE INDEX IF NOT EXISTS idx_device_measurements_measurement
    ON testlibrary.device_measurements(measurement_id);

--COMMIT;