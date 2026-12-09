BEGIN;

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
    canonical_url TEXT NOT NULL UNIQUE,
    doi VARCHAR(255),
    publication_date DATE,
    access_date DATE NOT NULL DEFAULT CURRENT_DATE,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS testlibrary.research_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'running', 'completed', 'partially_completed', 'failed')),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    search_queries JSONB NOT NULL DEFAULT '[]'::JSONB,
    sources_found INTEGER NOT NULL DEFAULT 0 CHECK (sources_found >= 0),
    entities_extracted INTEGER NOT NULL DEFAULT 0 CHECK (entities_extracted >= 0),
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_research_run_time_order
        CHECK (completed_at IS NULL OR started_at IS NULL OR completed_at >= started_at)
);

CREATE INDEX IF NOT EXISTS idx_research_sources_type
    ON testlibrary.research_sources(source_type);
CREATE INDEX IF NOT EXISTS idx_research_sources_publication_date
    ON testlibrary.research_sources(publication_date);
CREATE INDEX IF NOT EXISTS idx_research_runs_status
    ON testlibrary.research_runs(status);
CREATE INDEX IF NOT EXISTS idx_research_runs_created_at
    ON testlibrary.research_runs(created_at DESC);

CREATE UNIQUE INDEX IF NOT EXISTS uq_research_sources_doi
    ON testlibrary.research_sources(LOWER(TRIM(doi)))
    WHERE doi IS NOT NULL AND TRIM(doi) <> '';

--COMMIT;