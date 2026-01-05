"""
System Settings Manager
Handles global system configuration stored in database
"""

import database_manager as db
import logging

logger = logging.getLogger(__name__)


def get_setting(key: str, default=None):
    """
    Get a system setting value
    
    Args:
        key: Setting key
        default: Default value if setting doesn't exist
        
    Returns:
        Setting value or default
    """
    query = "SELECT value FROM system_settings WHERE key = %s"
    result = db.execute_query(query, (key,), fetch_one=True)
    
    if result:
        return result['value']
    return default


def set_setting(key: str, value: str):
    """
    Set a system setting value
    
    Args:
        key: Setting key
        value: Setting value
    """
    # Check if setting exists
    existing = get_setting(key)
    
    if existing is not None:
        # Update existing
        query = "UPDATE system_settings SET value = %s, updated_at = NOW() WHERE key = %s"
        db.execute_update(query, (value, key))
    else:
        # Insert new
        query = "INSERT INTO system_settings (key, value) VALUES (%s, %s)"
        db.execute_update(query, (key, value))


def get_max_normal_users() -> int:
    """
    Get maximum number of normal users allowed
    
    Returns:
        Maximum normal users (default: 5)
    """
    value = get_setting('max_normal_users', '5')
    try:
        return int(value)
    except:
        return 5


def set_max_normal_users(limit: int):
    """
    Set maximum number of normal users allowed
    
    Args:
        limit: Maximum normal users
    """
    set_setting('max_normal_users', str(limit))


def get_all_settings():
    """
    Get all system settings
    
    Returns:
        Dictionary of all settings
    """
    query = "SELECT key, value, updated_at FROM system_settings ORDER BY key"
    results = db.execute_query(query)
    
    return {row['key']: {'value': row['value'], 'updated_at': row['updated_at']} for row in results}


def initialize_default_settings():
    """Initialize default system settings if they don't exist"""
    defaults = {
        'max_normal_users': '5',
        'max_tabs_per_user': '10',
        'max_campaigns_per_user': '10'
    }
    
    for key, value in defaults.items():
        if get_setting(key) is None:
            set_setting(key, value)
