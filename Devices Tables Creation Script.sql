
BEGIN;

-- 1. Manufacturers
CREATE TABLE IF NOT EXISTS testlibrary.manufacturers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    website TEXT,
    headquarters_country VARCHAR(100),
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Device models
CREATE TABLE IF NOT EXISTS testlibrary.device_models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    manufacturer_id UUID NOT NULL
        REFERENCES testlibrary.manufacturers(id),
    model_name VARCHAR(255) NOT NULL,
    model_number VARCHAR(150),
    description TEXT,
    intended_use TEXT,
    regulatory_status VARCHAR(50) DEFAULT 'unknown'
        CHECK (regulatory_status IN (
            'unknown',
            'research_only',
            'wellness',
            'medical_device',
            'other'
        )),
    regulatory_details TEXT,
    product_url TEXT,
    is_discontinued BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (manufacturer_id, model_number)
);

-- 3. Connect devices to testing categories
CREATE TABLE IF NOT EXISTS testlibrary.device_model_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_model_id UUID NOT NULL
        REFERENCES testlibrary.device_models(id) ON DELETE CASCADE,
    category_id UUID NOT NULL
        REFERENCES testlibrary.test_categories(id),
    notes TEXT,
    UNIQUE (device_model_id, category_id)
);

-- 4. Measurements supported by each device
CREATE TABLE IF NOT EXISTS testlibrary.device_measurements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_model_id UUID NOT NULL
        REFERENCES testlibrary.device_models(id) ON DELETE CASCADE,
    measurement_id UUID NOT NULL
        REFERENCES testlibrary.measurements(id),
    capability_level VARCHAR(30) NOT NULL
        CHECK (capability_level IN (
            'native',
            'via_software',
            'third_party'
        )),
    output_type VARCHAR(30) NOT NULL
        CHECK (output_type IN (
            'raw',
            'processed',
            'derived'
        )),
    measurement_notes TEXT,
    verification_status VARCHAR(30) DEFAULT 'unverified'
        CHECK (verification_status IN (
            'unverified',
            'manufacturer_documented',
            'independently_verified'
        )),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (device_model_id, measurement_id)
);

-- 5. Sensors
CREATE TABLE IF NOT EXISTS testlibrary.device_sensors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    manufacturer_id UUID
        REFERENCES testlibrary.manufacturers(id),
    sensor_name VARCHAR(255) NOT NULL,
    sensor_type VARCHAR(100) NOT NULL,
    description TEXT,
    specifications JSONB DEFAULT '{}'::JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 6. Sensors included or supported by a device model
CREATE TABLE IF NOT EXISTS testlibrary.device_model_sensors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_model_id UUID NOT NULL
        REFERENCES testlibrary.device_models(id) ON DELETE CASCADE,
    sensor_id UUID NOT NULL
        REFERENCES testlibrary.device_sensors(id),
    inclusion_type VARCHAR(30) DEFAULT 'included'
        CHECK (inclusion_type IN (
            'included',
            'optional',
            'compatible'
        )),
    quantity INTEGER,
    notes TEXT,
    UNIQUE (device_model_id, sensor_id)
);

-- 7. Data interfaces and export capabilities
CREATE TABLE IF NOT EXISTS testlibrary.device_data_interfaces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_model_id UUID NOT NULL
        REFERENCES testlibrary.device_models(id) ON DELETE CASCADE,
    interface_type VARCHAR(50) NOT NULL
        CHECK (interface_type IN (
            'csv_export',
            'excel_export',
            'pdf_export',
            'raw_data_export',
            'api',
            'sdk',
            'bluetooth',
            'usb',
            'wifi',
            'other'
        )),
    available BOOLEAN DEFAULT FALSE,
    export_format VARCHAR(100),
    access_type VARCHAR(50),
    documentation_url TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_device_models_manufacturer
    ON testlibrary.device_models(manufacturer_id);

CREATE INDEX IF NOT EXISTS idx_device_measurements_device
    ON testlibrary.device_measurements(device_model_id);

CREATE INDEX IF NOT EXISTS idx_device_measurements_measurement
    ON testlibrary.device_measurements(measurement_id);

CREATE INDEX IF NOT EXISTS idx_device_categories_category
    ON testlibrary.device_model_categories(category_id);

CREATE INDEX IF NOT EXISTS idx_device_sensors_manufacturer
    ON testlibrary.device_sensors(manufacturer_id);

CREATE INDEX IF NOT EXISTS idx_device_interfaces_device
    ON testlibrary.device_data_interfaces(device_model_id);

COMMIT;