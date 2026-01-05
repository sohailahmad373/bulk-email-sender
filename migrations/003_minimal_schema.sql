-- Minimal Schema - Complete Rebuild
-- Version: 003
-- Description: Ultra-minimal schema with only essential tables

-- Drop everything
DROP TABLE IF EXISTS campaign_send_events CASCADE;
DROP TABLE IF EXISTS campaign_send_rate_series CASCADE;
DROP TABLE IF EXISTS campaign_templates CASCADE;
DROP TABLE IF EXISTS audit_logs CASCADE;
DROP TABLE IF EXISTS injector_tokens CASCADE;
DROP TABLE IF EXISTS sessions CASCADE;
DROP TABLE IF EXISTS campaigns CASCADE;
DROP TABLE IF EXISTS tabs CASCADE;
DROP TABLE IF EXISTS injector_code CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ============================================================================
-- USERS - Only essential fields
-- ============================================================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('superuser', 'admin', 'normal')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Only essential indexes
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- ============================================================================
-- INJECTOR CODE - Single template, no versioning
-- ============================================================================
CREATE TABLE injector_code (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code_template TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT NOW()
);

-- ============================================================================
-- CAMPAIGNS - Simplified, no analytics
-- ============================================================================
CREATE TABLE campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    recipients TEXT[] NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'running', 'paused', 'completed')),
    sent_recipients TEXT[] DEFAULT '{}',
    failed_recipients JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Only essential indexes
CREATE INDEX idx_campaigns_user_id ON campaigns(user_id);
CREATE INDEX idx_campaigns_status ON campaigns(status);

COMMIT;
