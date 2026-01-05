"""
User Manager Module
Handles user CRUD operations and user-related queries
"""

import database_manager as db
import auth
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# USER CRUD OPERATIONS
# ============================================================================

def create_user(username: str, password: str, role: str, 
                created_by: Optional[str] = None) -> str:
    """
    Create a new user account
    
    Args:
        username: Unique username
        password: Plain text password (will be hashed)
        role: User role ('superuser', 'admin', 'normal')
        created_by: UUID of user creating this account (optional)
        
    Returns:
        UUID of created user
        
    Raises:
        ValueError: If username already exists or invalid role or limit reached
    """
    # Validate role
    valid_roles = ['superuser', 'admin', 'normal']
    if role not in valid_roles:
        raise ValueError(f"Invalid role. Must be one of: {', '.join(valid_roles)}")
    
    # Check normal user limit
    if role == 'normal':
        try:
            import system_settings
            max_normal_users = system_settings.get_max_normal_users()
            
            # Count current normal users
            count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'normal' AND is_active = TRUE"
            result = db.execute_query(count_query, fetch_one=True)
            current_count = result['count'] if result else 0
            
            if current_count >= max_normal_users:
                raise ValueError(f"Maximum number of normal users ({max_normal_users}) reached. Contact administrator to increase limit.")
        except ValueError:
            # Re-raise ValueError (this is the limit error)
            raise
        except Exception as e:
            # System settings not available, use hard limit of 5
            logger.warning(f"System settings unavailable, using default limit: {e}")
            count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'normal' AND is_active = TRUE"
            result = db.execute_query(count_query, fetch_one=True)
            current_count = result['count'] if result else 0
            
            if current_count >= 5:
                raise ValueError(f"Maximum number of normal users (5) reached. Contact administrator.")
    
    # Check if username already exists
    existing_user = get_user_by_username(username)
    if existing_user:
        raise ValueError(f"Username '{username}' already exists")
    
    # Hash password
    password_hash = auth.hash_password(password)
    
    # Insert user
    query = """
        INSERT INTO users (username, password_hash, role)
        VALUES (%s, %s, %s)
        RETURNING id
    """
    
    user_id = db.execute_update(
        query,
        (username, password_hash, role),
        return_id=True
    )
    
    return user_id


def get_user_by_id(user_id: str) -> Optional[Dict]:
    """
    Get user by ID
    
    Args:
        user_id: User's UUID
        
    Returns:
        User dictionary or None if not found
    """
    query = """
        SELECT id as user_id, username, role, is_active, created_at
        FROM users
        WHERE id = %s
    """
    
    return db.execute_query(query, (user_id,), fetch_one=True)


def get_user_by_username(username: str) -> Optional[Dict]:
    """
    Get user by username
    
    Args:
        username: Username to search for
        
    Returns:
        User dictionary or None if not found
    """
    query = """
        SELECT id as user_id, username, role, is_active, created_at
        FROM users
        WHERE username = %s
    """
    
    return db.execute_query(query, (username,), fetch_one=True)


def get_all_users(role_filter: Optional[str] = None) -> List[Dict]:
    """
    Get all users, optionally filtered by role
    
    Args:
        role_filter: Optional role to filter by ('superuser', 'admin', 'normal')
        
    Returns:
        List of user dictionaries
    """
    if role_filter:
        query = """
            SELECT id as user_id, username, role, is_active, created_at
            FROM users
            WHERE role = %s
            ORDER BY created_at DESC
        """
        return db.execute_query(query, (role_filter,))
    else:
        query = """
            SELECT id as user_id, username, role, is_active, created_at
            FROM users
            ORDER BY created_at DESC
        """
        return db.execute_query(query)


def deactivate_user(user_id: str) -> bool:
    """
    Deactivate a user account
    Sets is_active to False and invalidates all sessions
    
    Args:
        user_id: User's UUID
        
    Returns:
        True if user was deactivated
    """
    # Check if user exists
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError(f"User not found: {user_id}")
    
    # Update user
    query = "UPDATE users SET is_active = FALSE WHERE id = %s"
    rows_affected = db.execute_update(query, (user_id,))
    
    if rows_affected > 0:
        # Invalidate all user sessions
        auth.invalidate_all_user_sessions(user_id)
        return True
    
    return False


def reactivate_user(user_id: str) -> bool:
    """
    Reactivate a user account
    Sets is_active to True
    
    Args:
        user_id: User's UUID
        
    Returns:
        True if user was reactivated
    """
    # Check if user exists
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError(f"User not found: {user_id}")
    
    # Update user
    query = "UPDATE users SET is_active = TRUE WHERE id = %s"
    rows_affected = db.execute_update(query, (user_id,))
    
    if rows_affected > 0:
        return True
    
    return False


def get_user_stats(user_id: str) -> Dict:
    """
    Get statistics for a user
    
    Args:
        user_id: User's UUID
        
    Returns:
        Dictionary with user statistics
    """
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError(f"User not found: {user_id}")
    
    # Get tab statistics from memory
    import data_store
    user_tabs = data_store.get_tabs_by_user(user_id)
    online_tabs = [t for t in user_tabs if t['status'] == 'online']
    
    # Get campaign statistics from memory
    import campaign_manager
    user_campaigns = campaign_manager.get_campaigns_by_user(user_id)
    
    active_campaigns = [c for c in user_campaigns if c['status'] == 'running']
    completed_campaigns = [c for c in user_campaigns if c['status'] == 'completed']
    
    # Calculate total emails sent
    emails_sent = sum(len(c.get('sent_recipients', [])) for c in user_campaigns)
    
    return {
        'user_id': user_id,
        'username': user['username'],
        'role': user['role'],
        'is_active': user['is_active'],
        'total_tabs': len(user_tabs),
        'online_tabs': len(online_tabs),
        'total_campaigns': len(user_campaigns),
        'active_campaigns': len(active_campaigns),
        'completed_campaigns': len(completed_campaigns),
        'emails_sent': emails_sent
    }


def update_user(user_id: str, username: Optional[str] = None, 
                role: Optional[str] = None) -> bool:
    """
    Update user information
    
    Args:
        user_id: User's UUID
        username: New username (optional)
        role: New role (optional)
        
    Returns:
        True if user was updated
    """
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError(f"User not found: {user_id}")
    
    updates = []
    params = []
    
    if username and username != user['username']:
        # Check if new username already exists
        existing = get_user_by_username(username)
        if existing and existing['user_id'] != user_id:
            raise ValueError(f"Username '{username}' already exists")
        updates.append("username = %s")
        params.append(username)
    
    if role and role != user['role']:
        valid_roles = ['superuser', 'admin', 'normal']
        if role not in valid_roles:
            raise ValueError(f"Invalid role. Must be one of: {', '.join(valid_roles)}")
        updates.append("role = %s")
        params.append(role)
    
    if not updates:
        return False
    
    params.append(user_id)
    query = f"UPDATE users SET {', '.join(updates)} WHERE id = %s"
    rows_affected = db.execute_update(query, tuple(params))
    
    if rows_affected > 0:
        return True
    
    return False


def change_user_password(user_id: str, new_password: str) -> bool:
    """
    Change user password
    
    Args:
        user_id: User's UUID
        new_password: New plain text password (will be hashed)
        
    Returns:
        True if password was changed
    """
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError(f"User not found: {user_id}")
    
    # Hash new password
    password_hash = auth.hash_password(new_password)
    
    # Update password
    query = "UPDATE users SET password_hash = %s WHERE id = %s"
    rows_affected = db.execute_update(query, (password_hash, user_id))
    
    if rows_affected > 0:
        # Invalidate all user sessions to force re-login
        auth.invalidate_all_user_sessions(user_id)
        return True
    
    return False


def delete_user(user_id: str) -> bool:
    """
    Delete a user account permanently
    Also deletes all associated campaigns (from memory)
    
    Args:
        user_id: User's UUID
        
    Returns:
        True if user was deleted
    """
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError(f"User not found: {user_id}")
    
    # Delete user's campaigns from memory
    import campaign_manager
    user_campaigns = campaign_manager.get_campaigns_by_user(user_id)
    for campaign in user_campaigns:
        campaign_manager.delete_campaign(campaign['id'])
    
    # Delete user
    query = "DELETE FROM users WHERE id = %s"
    rows_affected = db.execute_update(query, (user_id,))
    
    if rows_affected > 0:
        # Invalidate all user sessions
        auth.invalidate_all_user_sessions(user_id)
        return True
    
    return False


def count_users_by_role() -> Dict[str, int]:
    """
    Count users by role
    
    Returns:
        Dictionary with counts for each role
    """
    query = """
        SELECT role, COUNT(*) as count
        FROM users
        WHERE is_active = TRUE
        GROUP BY role
    """
    results = db.execute_query(query)
    
    counts = {'superuser': 0, 'admin': 0, 'normal': 0}
    for row in results:
        counts[row['role']] = row['count']
    
    return counts


# ============================================================================
# TESTING
# ============================================================================

if __name__ == '__main__':
    print("Testing user_manager module...")
    print("\n⚠️  This requires database connection")
    
    try:
        # Initialize database
        db.initialize_pool()
        
        print("\n[1/3] Testing user count by role...")
        counts = count_users_by_role()
        print(f"  Superusers: {counts['superuser']}")
        print(f"  Admins: {counts['admin']}")
        print(f"  Normal users: {counts['normal']}")
        print("  ✓ Count function works")
        
        print("\n[2/3] Testing get all users...")
        users = get_all_users()
        print(f"  Total users: {len(users)}")
        if users:
            print(f"  First user: {users[0]['username']} ({users[0]['role']})")
        print("  ✓ Get all users works")
        
        print("\n[3/3] Testing get user by username...")
        if users:
            user = get_user_by_username(users[0]['username'])
            if user:
                print(f"  Found: {user['username']}")
                print("  ✓ Get by username works")
        else:
            print("  No users to test with")
        
        print("\n✓ All user_manager tests passed!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
    finally:
        db.cleanup()
