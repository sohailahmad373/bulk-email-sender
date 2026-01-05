"""
Campaign management with in-memory storage
Simple, fast, and no database sync issues
"""

import logging
from typing import Optional, List, Dict
from datetime import datetime
import uuid
import threading

logger = logging.getLogger(__name__)

# Thread-safe lock
_lock = threading.Lock()

# Campaigns in memory
campaigns: Dict[str, dict] = {}


def create_campaign(user_id: str, name: str, subject: str, body: str, 
                   recipients: List[str], is_html: bool = False) -> str:
    """
    Create a new campaign and assign to online tabs immediately
    
    Args:
        user_id: UUID of user creating the campaign
        name: Campaign name
        subject: Email subject
        body: Email body
        recipients: List of recipient email addresses
        is_html: Whether body is HTML
        
    Returns:
        Campaign ID (UUID)
    """
    import data_store
    
    with _lock:
        try:
            campaign_id = str(uuid.uuid4())
            
            # Get online tabs
            online_tabs = data_store.get_online_tabs()
            
            if not online_tabs:
                logger.warning(f"Cannot create campaign: no online tabs available")
                raise ValueError("No online tabs available")
            
            # Round-robin distribution
            assigned = {}
            assignment_index = 0
            
            for recipient in recipients:
                tab_index = assignment_index % len(online_tabs)
                tab_id = online_tabs[tab_index]['id']
                
                if tab_id not in assigned:
                    assigned[tab_id] = []
                
                assigned[tab_id].append(recipient)
                assignment_index += 1
            
            now = datetime.now()
            
            campaigns[campaign_id] = {
                'id': campaign_id,
                'user_id': user_id,
                'name': name,
                'subject': subject,
                'body': body,
                'is_html': is_html,
                'recipients': recipients,
                'sent_recipients': [],
                'failed_recipients': {},
                'assigned_recipients': assigned,
                'status': 'running',
                'created_at': now,
                'started_at': now,
                'completed_at': None
            }
            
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
        user_campaigns.sort(key=lambda x: x['started_at'], reverse=True)
        
        if limit:
            return user_campaigns[:limit]
        return user_campaigns


def get_all_campaigns() -> List[Dict]:
    """Get all campaigns (admin/superuser only)"""
    with _lock:
        all_campaigns = [c.copy() for c in campaigns.values()]
        all_campaigns.sort(key=lambda x: x['started_at'], reverse=True)
        return all_campaigns


def delete_campaign(campaign_id: str) -> bool:
    """Delete a campaign"""
    with _lock:
        if campaign_id in campaigns:
            del campaigns[campaign_id]
            return True
        return False


def pause_campaign(campaign_id: str) -> Optional[Dict]:
    """Pause a running campaign"""
    with _lock:
        if campaign_id in campaigns:
            campaign = campaigns[campaign_id]
            if campaign['status'] == 'running':
                campaign['status'] = 'paused'
                return campaign.copy()
        return None


def resume_campaign(campaign_id: str) -> Optional[Dict]:
    """Resume a paused campaign"""
    with _lock:
        if campaign_id in campaigns:
            campaign = campaigns[campaign_id]
            if campaign['status'] == 'paused':
                campaign['status'] = 'running'
                return campaign.copy()
        return None


def mark_recipient_sent(campaign_id: str, recipient: str) -> bool:
    """Mark a recipient as sent"""
    with _lock:
        if campaign_id in campaigns:
            campaign = campaigns[campaign_id]
            
            # Add to sent list
            campaign['sent_recipients'].append(recipient)
            
            # Check if campaign is complete
            total = len(campaign['recipients'])
            sent = len(campaign['sent_recipients'])
            failed = len(campaign['failed_recipients'])
            
            if sent + failed >= total:
                campaign['status'] = 'completed'
                campaign['completed_at'] = datetime.now()
            
            return True
        return False


def mark_recipient_failed(campaign_id: str, recipient: str, error: str) -> bool:
    """Mark a recipient as failed"""
    with _lock:
        if campaign_id in campaigns:
            campaign = campaigns[campaign_id]
            campaign['failed_recipients'][recipient] = error
            
            # Check if campaign is complete
            total = len(campaign['recipients'])
            sent = len(campaign['sent_recipients'])
            failed = len(campaign['failed_recipients'])
            
            if sent + failed >= total:
                campaign['status'] = 'completed'
                campaign['completed_at'] = datetime.now()
            
            return True
        return False


def get_tab_assignments(campaign_id: str, tab_id: str) -> Optional[List[str]]:
    """Get assignments for a specific tab"""
    with _lock:
        if campaign_id in campaigns:
            campaign = campaigns[campaign_id]
            assigned_recipients = campaign.get('assigned_recipients', {})
            return assigned_recipients.get(tab_id, [])
        return None


def get_campaign_stats(campaign_id: str) -> Optional[Dict]:
    """Get campaign statistics"""
    with _lock:
        if campaign_id in campaigns:
            campaign = campaigns[campaign_id]
            
            total = len(campaign['recipients'])
            sent = len(campaign['sent_recipients'])
            failed = len(campaign['failed_recipients'])
            remaining = total - sent - failed
            
            return {
                'campaign_id': campaign_id,
                'total_recipients': total,
                'sent_count': sent,
                'failed_count': failed,
                'remaining': remaining,
                'status': campaign['status']
            }
        return None
