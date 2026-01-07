"""
Common Utilities Module
Shared functions to eliminate code duplication across the system
"""

import logging
from typing import Callable, Any, Optional
import time
import psycopg2

logger = logging.getLogger(__name__)


# ============================================================================
# RETRY LOGIC
# ============================================================================

def retry_on_connection_error(func: Callable, max_retries: int = 3, 
                              backoff_factor: float = 0.5) -> Any:
    """
    Execute a function with retry logic for connection errors
    
    Args:
        func: Function to execute
        max_retries: Maximum number of retry attempts
        backoff_factor: Multiplier for exponential backoff
        
    Returns:
        Result of the function
        
    Raises:
        Last exception if all retries fail
    """
    last_exception = None
    
    for attempt in range(max_retries):
        try:
            return func()
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as e:
            last_exception = e
            error_msg = str(e).lower()
            
            # Check if it's a connection issue
            if 'ssl' in error_msg or 'connection' in error_msg or 'closed' in error_msg:
                if attempt < max_retries - 1:
                    wait_time = backoff_factor * (attempt + 1)
                    logger.warning(f"Connection error (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
            
            # Not a connection issue or last attempt
            raise
    
    # Exhausted all retries
    if last_exception:
        logger.error(f"Operation failed after {max_retries} attempts")
        raise last_exception


# ============================================================================
# VALIDATION HELPERS
# ============================================================================

def validate_required_fields(data: dict, required_fields: list) -> Optional[str]:
    """
    Validate that required fields are present and non-empty
    
    Args:
        data: Dictionary to validate
        required_fields: List of required field names
        
    Returns:
        Error message if validation fails, None if valid
    """
    for field in required_fields:
        if field not in data or not data[field]:
            return f"Missing required field: {field}"
    return None


def validate_role(role: str) -> bool:
    """
    Validate that a role is valid
    
    Args:
        role: Role string to validate
        
    Returns:
        True if valid, False otherwise
    """
    valid_roles = ['superuser', 'admin', 'normal']
    return role in valid_roles


# ============================================================================
# ERROR RESPONSE HELPERS
# ============================================================================

def error_response(message: str, code: str = 'ERROR', status: int = 400) -> tuple:
    """
    Create a standardized error response
    
    Args:
        message: Error message
        code: Error code
        status: HTTP status code
        
    Returns:
        Tuple of (response_dict, status_code)
    """
    return {'error': message, 'code': code}, status


def success_response(data: Any = None, message: str = None, status: int = 200) -> tuple:
    """
    Create a standardized success response
    
    Args:
        data: Response data
        message: Success message
        status: HTTP status code
        
    Returns:
        Tuple of (response_dict, status_code)
    """
    response = {}
    if data is not None:
        response = data if isinstance(data, dict) else {'data': data}
    if message:
        response['message'] = message
    return response, status


# ============================================================================
# LOGGING HELPERS
# ============================================================================

def log_operation(operation: str, user_id: str = None, details: str = None):
    """
    Log an operation with consistent formatting
    
    Args:
        operation: Operation name
        user_id: User ID performing the operation
        details: Additional details
    """
    msg = f"Operation: {operation}"
    if user_id:
        msg += f" | User: {user_id}"
    if details:
        msg += f" | Details: {details}"
    logger.info(msg)


def log_error(operation: str, error: Exception, user_id: str = None):
    """
    Log an error with consistent formatting
    
    Args:
        operation: Operation that failed
        error: Exception that occurred
        user_id: User ID if applicable
    """
    msg = f"Error in {operation}: {str(error)}"
    if user_id:
        msg += f" | User: {user_id}"
    logger.error(msg)
