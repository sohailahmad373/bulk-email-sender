"""
Initialize Default Superuser
Creates a default superuser account with default credentials
"""

import database_manager as db
import user_manager
import sys


def init_superuser():
    """
    Create default superuser if no superusers exist
    """
    print("=" * 60)
    print("Superuser Initialization")
    print("=" * 60)
    
    try:
        # Initialize database
        print("\n[1/3] Connecting to database...")
        db.initialize_pool()
        
        if not db.test_connection():
            print("✗ Database connection failed!")
            return 1
        print("✓ Database connected")
        
        # Check if any superusers exist
        print("\n[2/3] Checking for existing superusers...")
        counts = user_manager.count_users_by_role()
        
        if counts['superuser'] > 0:
            print(f"✓ Found {counts['superuser']} superuser(s)")
            print("\nSuperuser already exists. No action needed.")
            return 0
        
        print("⚠️  No superusers found. Creating default superuser...")
        
        # Default credentials
        username = "admin"
        password = "admin123"
        
        print(f"\n  Username: {username}")
        print(f"  Password: {password}")
        
        # Create superuser
        print("\n[3/3] Creating superuser...")
        try:
            user_id = user_manager.create_user(
                username=username,
                password=password,
                role='superuser',
                created_by=None
            )
            
            print(f"\n✓ Superuser created successfully!")
            print(f"  User ID: {user_id}")
            
            print("\n" + "=" * 60)
            print("✓ Initialization complete!")
            print("=" * 60)
            print(f"\nLogin credentials:")
            print(f"  Username: {username}")
            print(f"  Password: {password}")
            print(f"\n⚠️  CHANGE PASSWORD AFTER FIRST LOGIN!")
            
            return 0
            
        except ValueError as e:
            print(f"\n✗ Error: {e}")
            return 1
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        db.cleanup()


if __name__ == '__main__':
    exit_code = init_superuser()
    sys.exit(exit_code)
