"""
Campaign management - Fire and Forget
Tabs receive ALL data once, run independently, report when done
Minimal server communication = maximum performance
"""

import logging
from typing import Optional, List, Dict
from datetime import datetime
import uuid
import threading

logger = logging.getLogger(__name__)

# Thread-safe lock
_lock = threading.Lock()

# Campaigns in memory - simplified structure
# {
#   "campaign_id": {
#     "id": str,
#     "user_id": str,
#     "name": str,
#     "subject": str,
#     "body": str,
#     "is_html": bool,
#     "total_recipients": int,
#     "assigned_tabs": {"tab_id": recipient_count},
#     "completed_tabs": ["tab_id1", "tab_id2"],
#     "status": "in_progress" | "completed",
#     "created_at": datetime,
#     "completed_at": datetime | None
#   }
# }
campaigns: Dict[str, dict] = {}


def create_campaign(user_id: str, name: str, subject: str, body: str, 
                   recipients: List[str], is_html: bool = False) -> str:
    """
    Create campaign and assign ALL recipients to tabs immediately
    Tabs receive everything at once - no further communication needed
    
    Args:
        user_id: UUID of user creating the campaign
        name: Campaign name
        subject: Email subject
        body: Email body (sent as-is to tabs)
        recipients: List of recipient email addresses
        is_html: Whether body is HTML
        
    Returns:
        Campaign ID (UUID)
    """
    import data_store
    
    with _lock:
        try:
            campaign_id = str(uuid.uuid4())
            
            # Get online tabs for this user
            online_tabs = [t for t in data_store.get_online_tabs() if t['user_id'] == user_id]
            
            if not online_tabs:
                logger.warning(f"Cannot create campaign: no online tabs available for user {user_id}")
                raise ValueError("No online tabs available. Please open Gmail tabs with injector code running.")
            
            # Round-robin distribution - assign ALL recipients now
            assigned = {}
            for i, recipient in enumerate(recipients):
                tab_index = i % len(online_tabs)
                tab_id = online_tabs[tab_index]['id']
                
                if tab_id not in assigned:
                    assigned[tab_id] = []
                
                assigned[tab_id].append(recipient)
            
            # Count recipients per tab
            assigned_counts = {tab_id: len(recips) for tab_id, recips in assigned.items()}
            
            now = datetime.now()
            
            campaigns[campaign_id] = {
                'id': campaign_id,
                'user_id': user_id,
                'name': name,
                'subject': subject,
                'body': body,
                'is_html': is_html,
                'recipients': recipients,  # Keep for frontend compatibility
                'total_recipients': len(recipients),
                'assigned_recipients': assigned,  # Full recipient lists for tabs
                'assigned_tabs': assigned_counts,  # Just counts for display
                'completed_tabs': [],
                'sent_recipients': [],  # Empty - for frontend compatibility only
                'failed_recipients': {},  # Empty - for frontend compatibility only
                'status': 'in_progress',
                'created_at': now,
                'started_at': now,  # For frontend compatibility
                'completed_at': None
            }
            
            logger.info(f"Campaign {campaign_id} created: {len(recipients)} recipients across {len(online_tabs)} tabs")
            
            return campaign_id
            
        except Exception as e:
            logger.error(f"Error creating campaign: {e}")
            raise


def get_campaign(campaign_id: str) -> Optional[Dict]:
    """Get campaign by ID"""
    with _lock:
        if campaign_id in campaigns:
            return campaigns[campaign_id].copy()
        return None


def get_campaigns_by_user(user_id: str, limit: Optional[int] = None) -> List[Dict]:
    """Get all campaigns for a user"""
    with _lock:
        user_campaigns = [c.copy() for c in campaigns.values() if c['user_id'] == user_id]
        user_campaigns.sort(key=lambda x: x['created_at'], reverse=True)
        
        if limit:
            return user_campaigns[:limit]
        return user_campaigns


def get_all_campaigns() -> List[Dict]:
    """Get all campaigns (admin/superuser only)"""
    with _lock:
        all_campaigns = [c.copy() for c in campaigns.values()]
        all_campaigns.sort(key=lambda x: x['created_at'], reverse=True)
        return all_campaigns


def delete_campaign(campaign_id: str) -> bool:
    """Delete a campaign"""
    with _lock:
        if campaign_id in campaigns:
            del campaigns[campaign_id]
            logger.info(f"Campaign {campaign_id} deleted")
            return True
        return False


def mark_tab_completed(campaign_id: str, tab_id: str) -> bool:
    """
    Mark a tab as completed (called once when tab finishes ALL emails)
    
    Args:
        campaign_id: Campaign ID
        tab_id: Tab ID that completed
        
    Returns:
        True if successful
    """
    with _lock:
        if campaign_id in campaigns:
            campaign = campaigns[campaign_id]
            
            # Add to completed tabs
            if tab_id not in campaign['completed_tabs']:
                campaign['completed_tabs'].append(tab_id)
                logger.info(f"Tab {tab_id} completed for campaign {campaign_id}")
            
            # Check if ALL tabs are done
            total_tabs = len(campaign['assigned_tabs'])
            completed_tabs = len(campaign['completed_tabs'])
            
            if completed_tabs >= total_tabs:
                campaign['status'] = 'completed'
                campaign['completed_at'] = datetime.now()
                logger.info(f"Campaign {campaign_id} fully completed")
            
            return True
        return False
