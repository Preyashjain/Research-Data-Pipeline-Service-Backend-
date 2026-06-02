-- Create research_records table
CREATE TABLE IF NOT EXISTS research_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source VARCHAR(255) NOT NULL,
    payload TEXT NOT NULL,
    metadata JSONB,
    consent BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_source ON research_records(source);
CREATE INDEX idx_created_at ON research_records(created_at);
CREATE INDEX idx_consent ON research_records(consent);

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
