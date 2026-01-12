"""
In-memory data store for tabs using long polling
Tabs are kept in memory only - no database storage
Connection-based tracking - tabs are online if actively connected
"""

import threading
from datetime import datetime
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)

# Thread-safe lock
_lock = threading.Lock()

# Tabs in memory - tracked by connection status
# Structure: {
#     "tab_id": {
#         "id": str,
#         "user_id": str,
#         "email": str,
#         "status": "online" | "offline",
#         "connected": bool,  # Currently has active long-poll connection
#         "registered_at": datetime,
#         "last_connected": datetime,  # Last time connection was active
#         "last_disconnected": datetime  # Last time connection closed
#     }
# }
tabs: Dict[str, dict] = {}


def register_tab(tab_id: str, email: str, user_id: str) -> dict:
    """
    Register or update a tab
    
    Args:
        tab_id: Unique tab identifier
        email: Email associated with tab
        user_id: UUID of user who owns this tab
        
    Returns:
        Dictionary with tab data
        
    Raises:
        ValueError: If user has reached maximum tabs limit
    """
    with _lock:
        now = datetime.now()
        
        if tab_id in tabs:
            # Update existing tab
            tabs[tab_id].update({
                'email': email,
                'user_id': user_id,
                'last_heartbeat': now
            })
        else:
            # Check if user has reached max tabs limit (only for new tabs)
            from config import Config
            max_tabs = Config.MAX_TABS_PER_USER
            
            # Count current tabs for this user
            user_tabs = [t for t in tabs.values() if t['user_id'] == user_id]
            
            if len(user_tabs) >= max_tabs:
                raise ValueError(f"Maximum number of tabs ({max_tabs}) reached for this user. Close some tabs before opening new ones.")
            
            # Create new tab
            tabs[tab_id] = {
                'id': tab_id,
                'user_id': user_id,
                'email': email,
                'status': 'offline',
                'connected': False,
                'registered_at': now,
                'last_connected': None,
                'last_disconnected': None
            }
        
        return tabs[tab_id].copy()


def mark_tab_connected(tab_id: str) -> bool:
    """
    Mark tab as having an active long-poll connection
    
    Args:
        tab_id: Tab identifier
        
    Returns:
        True if successful
    """
    with _lock:
        if tab_id in tabs:
            tabs[tab_id]['connected'] = True
            tabs[tab_id]['status'] = 'online'
            tabs[tab_id]['last_connected'] = datetime.now()
            return True
        return False


def mark_tab_disconnected(tab_id: str) -> bool:
    """
    Mark tab as disconnected (long-poll connection closed)
    
    Args:
        tab_id: Tab identifier
        
    Returns:
        True if successful
    """
    with _lock:
        if tab_id in tabs:
            tabs[tab_id]['connected'] = False
            tabs[tab_id]['last_disconnected'] = datetime.now()
            # Don't mark offline immediately - tab will reconnect
            return True
        return False


def get_tab_by_id(tab_id: str) -> Optional[dict]:
    """Get tab by tab ID"""
    with _lock:
        if tab_id in tabs:
            return tabs[tab_id].copy()
        return None


def get_all_tabs() -> List[dict]:
    """
    Get all registered tabs
    
    Returns:
        List of tab dictionaries
    """
    with _lock:
        return [tab.copy() for tab in tabs.values()]


def get_online_tabs() -> List[dict]:
    """
    Get only online tabs (based on connection OR recent activity)
    Tab is online if:
    1. Currently connected to long-poll (idle, waiting for work), OR
    2. Disconnected less than 45 seconds ago (grace period)
    
    Note: Campaign assignment check removed to avoid circular imports.
    Tabs in campaigns stay connected via long-poll anyway.
    
    Returns:
        List of online tab dictionaries
    """
    with _lock:
        online = []
        now = datetime.now()
        grace_period = 10  # 10 seconds grace period
        
        for tab in tabs.values():
            # Check if tab has recent activity (within grace period)
            has_recent_activity = False
            if tab.get('last_disconnected'):
                time_since_disconnect = (now - tab['last_disconnected']).total_seconds()
                has_recent_activity = time_since_disconnect < grace_period
            
            # Tab is online if: connected OR recent activity
            if tab['connected'] or has_recent_activity:
                tab_copy = tab.copy()
                tab_copy['status'] = 'online'
                online.append(tab_copy)
            else:
                tab['status'] = 'offline'
        
        return online


def get_tabs_by_user(user_id: str) -> List[dict]:
    """
    Get all tabs for a specific user (with connection OR campaign OR recent activity)
    
    Args:
        user_id: UUID of the user
        
    Returns:
        List of tab dictionaries
    """
    with _lock:
        result = []
        now = datetime.now()
        grace_period = 10  # 10 seconds grace period
        
        # Get active campaign assignments
        active_campaign_tabs = set()
        try:
            import campaign_manager
            campaigns = campaign_manager.get_all_campaigns()
            for campaign in campaigns:
                if campaign['status'] == 'running':
                    assigned_recipients = campaign.get('assigned_recipients', {})
                    active_campaign_tabs.update(assigned_recipients.keys())
        except:
            pass  # If campaign check fails, just use connection status
        
        for tab in tabs.values():
            if tab['user_id'] == user_id:
                tab_copy = tab.copy()
                
                # Check if tab has recent activity (within grace period)
                has_recent_activity = False
                if tab.get('last_disconnected'):
                    time_since_disconnect = (now - tab['last_disconnected']).total_seconds()
                    has_recent_activity = time_since_disconnect < grace_period
                
                # Status based on: connection OR campaign OR recent activity
                if tab['connected'] or tab['id'] in active_campaign_tabs or has_recent_activity:
                    tab_copy['status'] = 'online'
                else:
                    tab_copy['status'] = 'offline'
                
                result.append(tab_copy)
        
        return result


def remove_tab(tab_id: str) -> bool:
    """
    Remove a tab from memory
    
    Args:
        tab_id: Unique tab identifier
        
    Returns:
        True if tab was removed, False if not found
    """
    with _lock:
        if tab_id in tabs:
            del tabs[tab_id]
            return True
        return False



