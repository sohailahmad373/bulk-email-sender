-- Create system_settings table
CREATE TABLE IF NOT EXISTS system_settings (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default settings
INSERT INTO system_settings (key, value) VALUES 
    ('max_normal_users', '5'),
    ('max_tabs_per_user', '10'),
    ('max_campaigns_per_user', '10')
ON CONFLICT (key) DO NOTHING;
