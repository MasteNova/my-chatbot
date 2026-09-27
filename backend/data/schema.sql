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

CREATE INDEX chunks_embedding_idx
    ON chunks
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 10);