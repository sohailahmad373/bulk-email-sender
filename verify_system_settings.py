"""Verify system settings table exists"""
import database_manager as db
import system_settings

db.initialize_pool()

try:
    # Check if table exists
    check_query = """
    SELECT EXISTS (
        SELECT FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_name = 'system_settings'
    )
    """
    result = db.execute_query(check_query, fetch_one=True)
    
    if result['exists']:
        print("✓ system_settings table exists")
        
        # Get current settings
        max_users = system_settings.get_max_normal_users()
        print(f"✓ Max normal users: {max_users}")
        
        # Count current users
        count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'normal' AND is_active = TRUE"
        count_result = db.execute_query(count_query, fetch_one=True)
        print(f"✓ Current normal users: {count_result['count']}")
        
    else:
        print("✗ system_settings table does NOT exist!")
        print("\nCreating table now...")
        
        create_sql = """
        CREATE TABLE IF NOT EXISTS system_settings (
            key VARCHAR(100) PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        db.execute_update(create_sql)
        print("✓ Table created")
        
        # Initialize defaults
        system_settings.initialize_default_settings()
        print("✓ Default settings initialized")
        
        max_users = system_settings.get_max_normal_users()
        print(f"✓ Max normal users set to: {max_users}")
        
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.cleanup()
