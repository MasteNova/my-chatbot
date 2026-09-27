-- Ask Mastewal — database schema
-- Run this once per environment to initialize the database.

CREATE EXTENSION IF NOT EXISTS vector;

DROP TABLE IF EXISTS chunks;

CREATE TABLE chunks (
    id          BIGSERIAL PRIMARY KEY,
    source      TEXT NOT NULL,
    heading     TEXT NOT NULL,
    subheading  TEXT,
    text        TEXT NOT NULL,
    embedding   vector(768) NOT NULL
);

-- Note: no ivfflat index at this scale.
-- Sequential scan is exact and fast for ~100 rows.
-- Add an ivfflat or hnsw index once the dataset reaches 10,000+ rows.