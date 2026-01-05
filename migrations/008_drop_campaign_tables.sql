-- Migration 008: Drop campaign tables (campaigns now in-memory)
-- Campaigns are now stored in-memory like tabs for better performance and no sync issues

-- Drop campaign-related tables
DROP TABLE IF EXISTS campaign_send_rate_series CASCADE;
DROP TABLE IF EXISTS campaigns CASCADE;

-- Note: Users and injector_code tables remain (still needed for authentication and tab registration)
