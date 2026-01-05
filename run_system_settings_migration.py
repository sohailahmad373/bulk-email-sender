"""Run system settings migration"""
import database_manager as db

db.initialize_pool()

sql = """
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
"""

try:
    # Split and execute each statement
    statements = [s.strip() for s in sql.split(';') if s.strip() and not s.strip().startswith('--')]
    
    for statement in statements:
        if statement:
            db.execute_update(statement + ';')
            print(f"✓ Executed: {statement[:50]}...")
    
    print("\n✓ Migration completed successfully!")
    
except Exception as e:
    print(f"✗ Error: {e}")
finally:
    db.cleanup()
