"""
Injector Code Management - No Versioning
Manages the single injector code template with advanced obfuscation
"""

import database_manager as db
from typing import Optional, Dict, Any
import logging
import obfuscator_advanced as obfuscator

logger = logging.getLogger(__name__)


def get_active_injector_template() -> Optional[Dict[str, Any]]:
    """
    Fetch the current injector code template
    
    Returns:
        Dictionary with code_template and updated_at, or None if not found
    """
    query = """
        SELECT id, code_template, updated_at
        FROM injector_code
        LIMIT 1
    """
    
    result = db.execute_query(query, fetch_one=True)
    return result


def save_injector_template(code: str) -> bool:
    """
    Save/update the injector code template
    
    Args:
        code: The injector code template
        
    Returns:
        True if saved successfully
    """
    # Validate template
    is_valid, error_message = validate_template(code)
    if not is_valid:
        raise ValueError(f"Template validation failed: {error_message}")
    
    # Check if template exists
    existing = get_active_injector_template()
    
    if existing:
        # Update existing
        query = """
            UPDATE injector_code
            SET code_template = %s, updated_at = NOW()
        """
        db.execute_update(query, (code,))
    else:
        # Insert new
        query = """
            INSERT INTO injector_code (code_template, updated_at)
            VALUES (%s, NOW())
        """
        db.execute_update(query, (code,))
    
    return True


def personalize_injector_code(template: str, user_id: str, server_url: str, obfuscate=True) -> str:
    """
    Personalize injector code template with user-specific data and obfuscate
    
    Args:
        template: Code template with placeholders
        user_id: User's UUID
        server_url: Server URL for API calls
        obfuscate: Whether to obfuscate the code (default: True)
        
    Returns:
        Personalized and obfuscated code ready to run
    """
    # First personalize with user data
    personalized = template.replace('{{USER_ID}}', user_id)
    personalized = personalized.replace('{{SERVER_URL}}', server_url)
    
    # Then obfuscate if requested
    if obfuscate:
        try:
            # Use advanced obfuscation (maximum protection)
            personalized = obfuscator.obfuscate_advanced(
                personalized, 
                level='maximum'  # Maximum protection
            )
        except Exception as e:
            logger.error(f"Advanced obfuscation failed: {e}. Returning non-obfuscated code.")
            # Return non-obfuscated code if obfuscation fails
    
    return personalized


def validate_template(code: str) -> tuple[bool, str]:
    """
    Validate template contains required placeholders
    
    Args:
        code: Template code to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_placeholders = [
        '{{USER_ID}}',
        '{{SERVER_URL}}'
    ]
    
    missing = []
    for placeholder in required_placeholders:
        if placeholder not in code:
            missing.append(placeholder)
    
    if missing:
        return False, f"Missing required placeholders: {', '.join(missing)}"
    
    return True, ""
