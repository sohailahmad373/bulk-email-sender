"""
Reset Normal Users Script
Deletes all normal users and creates a new one
ONLY affects users with role='normal' - leaves admins and superusers untouched
"""

import database_manager as db
import user_manager


def reset_normal_users():
    """
    Delete all normal users and create a fresh one
    """
    print("=" * 60)
    print("Reset Normal Users")
    print("=" * 60)
    
    try:
        # Initialize database
        print("\n[1/3] Connecting to database...")
        db.initialize_pool()
        
        if not db.test_connection():
            print("✗ Connection failed")
            return 1
        print("✓ Connected")
        
        # Delete all normal users
        print("\n[2/3] Deleting all normal users...")
        delete_query = "DELETE FROM users WHERE role = 'normal'"
        db.execute_update(delete_query)
        
        # Verify deletion
        count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'normal'"
        result = db.execute_query(count_query, fetch_one=True)
        remaining = result['count'] if result else 0
        
        if remaining > 0:
            print(f"⚠️  Warning: {remaining} normal users still exist")
        else:
            print("✓ All normal users deleted")
        
        # Create new normal user
        print("\n[3/3] Creating new normal user...")
        username = "tayyab"
        password = "tayyab123"
        
        try:
            user_id = user_manager.create_user(username, password, role='normal')
            print(f"✓ User created: {username}")
            print(f"  User ID: {user_id}")
            print(f"  Password: {password}")
        except ValueError as e:
            print(f"✗ Failed to create user: {e}")
            return 1
        
        print("\n" + "=" * 60)
        print("✓ Complete")
        print("=" * 60)
        print(f"\nLogin credentials:")
        print(f"  Username: {username}")
        print(f"  Password: {password}")
        print(f"  Role: normal")
        
        return 0
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        db.cleanup()


if __name__ == '__main__':
    import sys
    exit_code = reset_normal_users()
    sys.exit(exit_code)
