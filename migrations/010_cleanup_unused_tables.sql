-- Migration 010: Cleanup unused tables
-- Drop system_settings and injector_code tables (moved to config/backend)

-- Drop system_settings table (moved to environment variables)
DROP TABLE IF EXISTS system_settings;

-- Drop injector_code table (moved to injector_template.py)
DROP TABLE IF EXISTS injector_code;

-- Note: These tables are no longer needed:
-- - system_settings: MAX_NORMAL_USERS now in Config.MAX_NORMAL_USERS (env var)
-- - injector_code: Template now in injector_template.py (backend file)
