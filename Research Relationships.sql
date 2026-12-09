--BEGIN;

CREATE TABLE IF NOT EXISTS testlibrary.research_run_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    research_run_id UUID NOT NULL
        REFERENCES testlibrary.research_runs(id) ON DELETE CASCADE,
    source_id UUID NOT NULL
        REFERENCES testlibrary.research_sources(id) ON DELETE RESTRICT,
    relevance_score NUMERIC(6,5)
        CHECK (relevance_score IS NULL OR (relevance_score >= 0 AND relevance_score <= 1)),
    discovered_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (research_run_id, source_id)
);

CREATE INDEX IF NOT EXISTS idx_research_run_sources_source
    ON testlibrary.research_run_sources(source_id);
CREATE INDEX IF NOT EXISTS idx_research_run_sources_run
    ON testlibrary.research_run_sources(research_run_id);

--COMMIT;