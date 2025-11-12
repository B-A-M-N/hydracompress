-- PostgreSQL Setup for BM25 Search in HydraCompress
-- Run this script to set up the database for hybrid retrieval

-- Create database if not exists
-- Run as superuser: CREATE DATABASE hydracompress;

-- Connect to hydracompress database
\c hydracompress;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS pg_trgm; -- For trigram similarity
CREATE EXTENSION IF NOT EXISTS btree_gin; -- For GIN indexes

-- Main table for compressed blocks
CREATE TABLE IF NOT EXISTS compressed_blocks (
    block_id TEXT PRIMARY KEY,
    file_path TEXT NOT NULL,
    content TEXT NOT NULL,
    compressed TEXT NOT NULL,
    embedding_id TEXT, -- Reference to ChromaDB embedding
    metadata JSONB DEFAULT '{}',
    compression_ratio FLOAT DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Full-text search vector (auto-generated)
    search_vector tsvector GENERATED ALWAYS AS (
        setweight(to_tsvector('english', coalesce(file_path, '')), 'A') ||
        setweight(to_tsvector('english', coalesce(content, '')), 'B')
    ) STORED
);

-- Indexes for fast search
CREATE INDEX IF NOT EXISTS idx_search_vector 
    ON compressed_blocks USING GIN(search_vector);

CREATE INDEX IF NOT EXISTS idx_metadata 
    ON compressed_blocks USING GIN(metadata);

CREATE INDEX IF NOT EXISTS idx_file_path 
    ON compressed_blocks USING btree(file_path);

CREATE INDEX IF NOT EXISTS idx_created_at 
    ON compressed_blocks USING btree(created_at DESC);

-- Trigram index for fuzzy search
CREATE INDEX IF NOT EXISTS idx_content_trgm 
    ON compressed_blocks USING gin(content gin_trgm_ops);

-- Query cache table
CREATE TABLE IF NOT EXISTS query_cache (
    cache_key TEXT PRIMARY KEY,
    query TEXT NOT NULL,
    results JSONB NOT NULL,
    hit_count INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_cache_expires 
    ON query_cache USING btree(expires_at);

-- Performance statistics table
CREATE TABLE IF NOT EXISTS retrieval_metrics (
    id SERIAL PRIMARY KEY,
    query TEXT NOT NULL,
    query_type TEXT CHECK(query_type IN ('keyword', 'semantic', 'hybrid')),
    total_time_ms FLOAT,
    bm25_time_ms FLOAT,
    semantic_time_ms FLOAT,
    rerank_time_ms FLOAT,
    results_count INTEGER,
    cache_hit BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_metrics_created 
    ON retrieval_metrics USING btree(created_at DESC);

-- Function for BM25 search with ranking
CREATE OR REPLACE FUNCTION search_blocks_bm25(
    query_text TEXT,
    limit_count INTEGER DEFAULT 50,
    metadata_filter JSONB DEFAULT NULL
)
RETURNS TABLE(
    block_id TEXT,
    file_path TEXT,
    content TEXT,
    compressed TEXT,
    rank FLOAT,
    metadata JSONB
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        cb.block_id,
        cb.file_path,
        cb.content,
        cb.compressed,
        ts_rank_cd(cb.search_vector, plainto_tsquery('english', query_text)) AS rank,
        cb.metadata
    FROM compressed_blocks cb
    WHERE 
        cb.search_vector @@ plainto_tsquery('english', query_text)
        AND (metadata_filter IS NULL OR cb.metadata @> metadata_filter)
    ORDER BY rank DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;

-- Function for fuzzy search using trigrams
CREATE OR REPLACE FUNCTION search_blocks_fuzzy(
    query_text TEXT,
    similarity_threshold FLOAT DEFAULT 0.3,
    limit_count INTEGER DEFAULT 50
)
RETURNS TABLE(
    block_id TEXT,
    file_path TEXT,
    content TEXT,
    compressed TEXT,
    similarity FLOAT,
    metadata JSONB
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        cb.block_id,
        cb.file_path,
        cb.content,
        cb.compressed,
        similarity(cb.content, query_text) AS similarity,
        cb.metadata
    FROM compressed_blocks cb
    WHERE 
        cb.content % query_text  -- Trigram similarity operator
        AND similarity(cb.content, query_text) >= similarity_threshold
    ORDER BY similarity DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;

-- Function to clean expired cache entries
CREATE OR REPLACE FUNCTION clean_expired_cache()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM query_cache 
    WHERE expires_at < CURRENT_TIMESTAMP;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Update timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_compressed_blocks_updated_at
    BEFORE UPDATE ON compressed_blocks
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

-- Sample data for testing
INSERT INTO compressed_blocks (block_id, file_path, content, compressed, metadata)
VALUES 
    ('test_001', 'auth/login.py', 'def login(username, password): authenticate user', 'login(usr,pwd)', '{"module": "auth", "type": "function"}'),
    ('test_002', 'db/user.py', 'class UserDB: database operations for users', 'UserDB: db ops', '{"module": "database", "type": "class"}')
ON CONFLICT (block_id) DO NOTHING;

-- Grant permissions (adjust as needed)
GRANT ALL ON ALL TABLES IN SCHEMA public TO hydracompress_user;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO hydracompress_user;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO hydracompress_user;

-- Performance settings
ALTER DATABASE hydracompress SET random_page_cost = 1.1;
ALTER DATABASE hydracompress SET effective_cache_size = '1GB';
ALTER DATABASE hydracompress SET shared_buffers = '256MB';

-- Verify setup
SELECT 
    'Setup complete!' AS status,
    COUNT(*) AS block_count,
    pg_size_pretty(pg_database_size('hydracompress')) AS db_size
FROM compressed_blocks;