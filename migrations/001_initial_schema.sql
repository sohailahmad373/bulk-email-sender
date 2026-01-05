-- Multi-Tier User System - Initial Schema Migration
-- Version: 001
-- Description: Creates core tables for authentication, user management, injector code, and campaign tracking

-- ============================================================================
-- USERS AND AUTHENTICATION
-- ============================================================================

-- Users table: Stores all user accounts with role-based access
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('superuser', 'admin', 'normal')),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP,
    must_change_password BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_is_active ON users(is_active);

-- Sessions table: Stores active user sessions
CREATE TABLE IF NOT EXISTS sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT
);

CREATE INDEX idx_sessions_token ON sessions(token);
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);

-- ============================================================================
-- INJECTOR CODE MANAGEMENT
-- ============================================================================

-- Injector code templates: Stores versioned injector code templates
CREATE TABLE IF NOT EXISTS injector_code (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    version INTEGER NOT NULL,
    code_template TEXT NOT NULL,
    updated_by UUID REFERENCES users(id),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    requires_testing BOOLEAN DEFAULT FALSE,
    is_deprecated BOOLEAN DEFAULT FALSE,
    is_blocked BOOLEAN DEFAULT FALSE,
    notes TEXT
);

CREATE INDEX idx_injector_code_active ON injector_code(is_active);
CREATE INDEX idx_injector_code_version ON injector_code(version);
CREATE INDEX idx_injector_code_status ON injector_code(is_deprecated, is_blocked);

-- Injector tokens: Tracks issued injector tokens for revocation
CREATE TABLE IF NOT EXISTS injector_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,
    is_revoked BOOLEAN DEFAULT FALSE,
    version INTEGER NOT NULL
);

CREATE INDEX idx_injector_tokens_hash ON injector_tokens(token_hash);
CREATE INDEX idx_injector_tokens_user_id ON injector_tokens(user_id);
CREATE INDEX idx_injector_tokens_expires_at ON injector_tokens(expires_at);

-- ============================================================================
-- AUDIT LOGGING
-- ============================================================================

-- Audit logs: Comprehensive logging of user actions
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    action_type VARCHAR(50) NOT NULL,
    details JSONB,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action_type ON audit_logs(action_type);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);

-- ============================================================================
-- TABS (moved from in-memory to database)
-- ============================================================================

-- Tabs: Stores registered Gmail tabs with user association
CREATE TABLE IF NOT EXISTS tabs (
    id VARCHAR(255) PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('online', 'offline')),
    last_heartbeat TIMESTAMP NOT NULL,
    registered_at TIMESTAMP DEFAULT NOW(),
    emails_sent INTEGER DEFAULT 0,
    emails_failed INTEGER DEFAULT 0,
    last_sent_at TIMESTAMP,
    injector_version INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_tabs_user_id ON tabs(user_id);
CREATE INDEX idx_tabs_status ON tabs(status);
CREATE INDEX idx_tabs_last_heartbeat ON tabs(last_heartbeat);
CREATE INDEX idx_tabs_injector_version ON tabs(injector_version);

-- ============================================================================
-- CAMPAIGNS (moved from in-memory to database)
-- ============================================================================

-- Campaigns: Stores email campaigns with user association
CREATE TABLE IF NOT EXISTS campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    is_html BOOLEAN DEFAULT FALSE,
    recipients TEXT[], -- Array of email addresses
    status VARCHAR(20) NOT NULL CHECK (status IN ('draft', 'running', 'completed', 'paused')),
    assigned_recipients JSONB, -- {tab_id: [recipients]}
    sent_recipients TEXT[], -- Array of sent recipients
    failed_recipients JSONB, -- {recipient: error_reason}
    created_at TIMESTAMP DEFAULT NOW(),
    started_at TIMESTAMP,
    paused_at TIMESTAMP,
    resumed_at TIMESTAMP,
    completed_at TIMESTAMP,
    total_pause_duration_seconds INTEGER DEFAULT 0,
    campaign_duration_seconds INTEGER,
    average_emails_per_minute FLOAT,
    peak_emails_per_minute INTEGER,
    minimum_injector_version INTEGER, -- Optional version requirement
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_campaigns_user_id ON campaigns(user_id);
CREATE INDEX idx_campaigns_status ON campaigns(status);
CREATE INDEX idx_campaigns_created_at ON campaigns(created_at);

-- ============================================================================
-- CAMPAIGN ANALYTICS (Optional - for Phase 10+)
-- ============================================================================

-- Campaign send events: Tracks individual email send/fail events
CREATE TABLE IF NOT EXISTS campaign_send_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    tab_id VARCHAR(255) NOT NULL,
    recipient VARCHAR(255) NOT NULL,
    event_type VARCHAR(20) NOT NULL CHECK (event_type IN ('sent', 'failed')),
    error_reason TEXT,
    sent_at TIMESTAMP NOT NULL,
    minute_bucket TIMESTAMP NOT NULL, -- Floored to minute for aggregation
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_send_events_campaign_id ON campaign_send_events(campaign_id);
CREATE INDEX idx_send_events_minute_bucket ON campaign_send_events(minute_bucket);
CREATE INDEX idx_send_events_event_type ON campaign_send_events(event_type);

-- Campaign send rate series: Aggregated send rate data
CREATE TABLE IF NOT EXISTS campaign_send_rate_series (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    minute_timestamp TIMESTAMP NOT NULL,
    emails_sent INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(campaign_id, minute_timestamp)
);

CREATE INDEX idx_send_rate_campaign_id ON campaign_send_rate_series(campaign_id);
CREATE INDEX idx_send_rate_minute ON campaign_send_rate_series(minute_timestamp);

-- Campaign templates: Reusable campaign content
CREATE TABLE IF NOT EXISTS campaign_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    is_html BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_templates_user_id ON campaign_templates(user_id);
CREATE INDEX idx_templates_created_at ON campaign_templates(created_at);

-- ============================================================================
-- INITIAL DATA
-- ============================================================================

-- Note: Default superuser will be created by initialization script
-- This ensures secure credential handling

COMMIT;
