
BEGIN;

-- 1. Vendors and sellers
CREATE TABLE IF NOT EXISTS testlibrary.vendors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    vendor_name VARCHAR(255) NOT NULL,
    website TEXT,
    vendor_type VARCHAR(40) NOT NULL DEFAULT 'reseller'
        CHECK (vendor_type IN (
            'manufacturer',
            'authorized_distributor',
            'reseller',
            'marketplace_seller',
            'refurbisher',
            'other'
        )),

    country VARCHAR(100),
    contact_email TEXT,
    contact_phone VARCHAR(100),

    legitimacy_status VARCHAR(30) DEFAULT 'unverified'
        CHECK (legitimacy_status IN (
            'unverified',
            'verified',
            'questionable',
            'rejected'
        )),

    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE (vendor_name, website)
);

-- 2. Individual device offers
CREATE TABLE IF NOT EXISTS testlibrary.device_offers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    device_model_id UUID NOT NULL
        REFERENCES testlibrary.device_models(id),

    vendor_id UUID NOT NULL
        REFERENCES testlibrary.vendors(id),

    offer_title VARCHAR(500),
    vendor_sku VARCHAR(150),
    listing_url TEXT NOT NULL,

    condition VARCHAR(30) NOT NULL DEFAULT 'new'
        CHECK (condition IN (
            'new',
            'used',
            'refurbished',
            'demo',
            'unknown'
        )),

    availability_status VARCHAR(30) DEFAULT 'unknown'
        CHECK (availability_status IN (
            'in_stock',
            'backorder',
            'out_of_stock',
            'quote_required',
            'discontinued',
            'unknown'
        )),

    currency CHAR(3) NOT NULL DEFAULT 'USD',

    device_price NUMERIC(12,2),
    shipping_cost NUMERIC(12,2),
    setup_cost NUMERIC(12,2),
    other_one_time_cost NUMERIC(12,2),

    -- Optional recurring expenses
    software_monthly_cost NUMERIC(12,2),
    software_annual_cost NUMERIC(12,2),
    subscription_required BOOLEAN DEFAULT FALSE,

    warranty_months INTEGER,
    calibration_included BOOLEAN,
    calibration_cost NUMERIC(12,2),

    seller_verified BOOLEAN DEFAULT FALSE,
    price_verified BOOLEAN DEFAULT FALSE,
    last_verified_at TIMESTAMPTZ,

    offer_notes TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    CHECK (device_price IS NULL OR device_price >= 0),
    CHECK (shipping_cost IS NULL OR shipping_cost >= 0),
    CHECK (setup_cost IS NULL OR setup_cost >= 0),
    CHECK (other_one_time_cost IS NULL OR other_one_time_cost >= 0),
    CHECK (software_monthly_cost IS NULL OR software_monthly_cost >= 0),
    CHECK (software_annual_cost IS NULL OR software_annual_cost >= 0),
    CHECK (calibration_cost IS NULL OR calibration_cost >= 0),
    CHECK (warranty_months IS NULL OR warranty_months >= 0)
);

-- 3. Items included in or associated with an offer
CREATE TABLE IF NOT EXISTS testlibrary.offer_components (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    offer_id UUID NOT NULL
        REFERENCES testlibrary.device_offers(id) ON DELETE CASCADE,

    component_name VARCHAR(255) NOT NULL,

    component_type VARCHAR(40) NOT NULL
        CHECK (component_type IN (
            'sensor',
            'accessory',
            'electrode',
            'software',
            'license',
            'consumable',
            'service',
            'other'
        )),

    inclusion_status VARCHAR(30) NOT NULL DEFAULT 'included'
        CHECK (inclusion_status IN (
            'included',
            'optional',
            'required_additional_purchase'
        )),

    quantity INTEGER DEFAULT 1 CHECK (quantity > 0),

    unit_price NUMERIC(12,2),
    recurring BOOLEAN DEFAULT FALSE,
    recurrence_period VARCHAR(20)
        CHECK (recurrence_period IN (
            'monthly',
            'annually',
            'per_use',
            'other'
        )),

    notes TEXT,

    CHECK (unit_price IS NULL OR unit_price >= 0)
);

-- 4. Historical pricing snapshots
CREATE TABLE IF NOT EXISTS testlibrary.offer_price_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    offer_id UUID NOT NULL
        REFERENCES testlibrary.device_offers(id) ON DELETE CASCADE,

    captured_at TIMESTAMPTZ DEFAULT NOW(),

    currency CHAR(3) NOT NULL,

    device_price NUMERIC(12,2),
    shipping_cost NUMERIC(12,2),
    setup_cost NUMERIC(12,2),
    other_one_time_cost NUMERIC(12,2),

    software_monthly_cost NUMERIC(12,2),
    software_annual_cost NUMERIC(12,2),

    availability_status VARCHAR(30),
    source_url TEXT,

    verification_status VARCHAR(30) DEFAULT 'unverified'
        CHECK (verification_status IN (
            'unverified',
            'verified',
            'quote_received'
        )),

    notes TEXT,

    CHECK (device_price IS NULL OR device_price >= 0),
    CHECK (shipping_cost IS NULL OR shipping_cost >= 0),
    CHECK (setup_cost IS NULL OR setup_cost >= 0),
    CHECK (other_one_time_cost IS NULL OR other_one_time_cost >= 0)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_vendors_name
    ON testlibrary.vendors(vendor_name);

CREATE INDEX IF NOT EXISTS idx_device_offers_model
    ON testlibrary.device_offers(device_model_id);

CREATE INDEX IF NOT EXISTS idx_device_offers_vendor
    ON testlibrary.device_offers(vendor_id);

CREATE INDEX IF NOT EXISTS idx_device_offers_price
    ON testlibrary.device_offers(device_price);

CREATE INDEX IF NOT EXISTS idx_offer_components_offer
    ON testlibrary.offer_components(offer_id);

CREATE INDEX IF NOT EXISTS idx_price_history_offer
    ON testlibrary.offer_price_history(offer_id);

CREATE INDEX IF NOT EXISTS idx_price_history_date
    ON testlibrary.offer_price_history(captured_at);

COMMIT;
