"""
Authentication Module - JWT Only (No Database Sessions)
Handles password hashing, JWT tokens, and rate limiting
"""

import bcrypt
import jwt
import time
import threading
from datetime import datetime, timedelta
from typing import Optional, Dict
import database_manager as db
from config import Config
import logging

logger = logging.getLogger(__name__)

# JWT Secret - In production, load from environment variable
JWT_SECRET = Config.SECRET_KEY if hasattr(Config, 'SECRET_KEY') else 'your-secret-key-change-in-production'


# ============================================================================
# PASSWORD HASHING
# ============================================================================

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt with salt
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a password against its hash
    
    Args:
        password: Plain text password to verify
        password_hash: Stored password hash
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False


# ============================================================================
# JWT SESSION MANAGEMENT (Stateless)
# ============================================================================

def create_session(user_id: str, ip_address: str = None, user_agent: str = None, 
                   expires_hours: int = 24) -> Dict:
    """
    Create a JWT token for a user (no database storage)
    
    Args:
        user_id: User's UUID
        ip_address: Client IP address (optional, for logging only)
        user_agent: Client user agent (optional, for logging only)
        expires_hours: Token expiration in hours (default 24)
        
    Returns:
        Dictionary with token data
    """
    expires_at = datetime.utcnow() + timedelta(hours=expires_hours)
    
    payload = {
        'user_id': user_id,
        'exp': expires_at,
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, JWT_SECRET, algorithm='HS256')
    
    return {
        'user_id': user_id,
        'token': token,
        'expires_at': expires_at
    }


def validate_session(token: str) -> Optional[Dict]:
    """
    Validate a JWT token and return user data
    
    Args:
        token: JWT token to validate
        
    Returns:
        User data dictionary if valid, None otherwise
    """
    try:
        # Decode JWT
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        user_id = payload.get('user_id')
        
        if not user_id:
            return None
        
        # Get user from database
        query = """
            SELECT 
                id as user_id,
                username,
                role,
                is_active
            FROM users
            WHERE id = %s
        """
        
        user = db.execute_query(query, (user_id,), fetch_one=True)
        
        if not user:
            return None
        
        # Check if user is active
        if not user['is_active']:
            logger.warning(f"Inactive user attempted to use token: {user_id}")
            return None
        
        return user
        
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError as e:
        logger.warning(f"Invalid JWT token: {e}")
        return None
    except Exception as e:
        logger.error(f"Token validation error: {e}")
        return None


def invalidate_session(token: str) -> bool:
    """
    Invalidate a JWT token (no-op for stateless JWT)
    JWT tokens cannot be invalidated server-side
    They expire naturally based on their exp claim
    
    Args:
        token: JWT token (ignored)
        
    Returns:
        True (always succeeds)
    """
    # With stateless JWT, we can't invalidate tokens
    # They expire based on their exp claim
    # For immediate invalidation, would need a blacklist (adds complexity)
    return True


def invalidate_all_user_sessions(user_id: str) -> int:
    """
    Invalidate all sessions for a user (no-op for stateless JWT)
    
    Args:
        user_id: User's UUID
        
    Returns:
        0 (no sessions to invalidate)
    """
    # With stateless JWT, we can't invalidate tokens
    # To force logout, would need to change user's password or use token blacklist
    logger.info(f"JWT sessions for user {user_id} will expire naturally")
    return 0


# ============================================================================
# RATE LIMITING
# ============================================================================

class RateLimiter:
    """
    In-memory rate limiter using sliding window algorithm
    Prevents brute force attacks on login
    """
    
    def __init__(self):
        self.attempts = {}  # {key: [(timestamp, count)]}
        self.lock = threading.Lock()
    
    def is_allowed(self, key: str, max_attempts: int = 5, window_minutes: int = 15) -> bool:
        """
        Check if an action is allowed within rate limit
        
        Args:
            key: Identifier (IP address or username)
            max_attempts: Maximum attempts allowed
            window_minutes: Time window in minutes
            
        Returns:
            True if action is allowed, False if rate limited
        """
        with self.lock:
            now = time.time()
            window_start = now - (window_minutes * 60)
            
            if key not in self.attempts:
                self.attempts[key] = []
            
            # Remove old attempts outside the window
            self.attempts[key] = [
                (timestamp, count) 
                for timestamp, count in self.attempts[key] 
                if timestamp > window_start
            ]
            
            # Count total attempts in window
            total_attempts = sum(count for _, count in self.attempts[key])
            
            return total_attempts < max_attempts
    
    def record_attempt(self, key: str) -> None:
        """
        Record an attempt for rate limiting
        
        Args:
            key: Identifier (IP address or username)
        """
        with self.lock:
            now = time.time()
            
            if key not in self.attempts:
                self.attempts[key] = []
            
            self.attempts[key].append((now, 1))
    
    def clear_attempts(self, key: str) -> None:
        """
        Clear all attempts for a key (on successful login)
        
        Args:
            key: Identifier (IP address or username)
        """
        with self.lock:
            if key in self.attempts:
                del self.attempts[key]
    
    def get_remaining_attempts(self, key: str, max_attempts: int = 5, 
                               window_minutes: int = 15) -> int:
        """
        Get number of remaining attempts before rate limit
        
        Args:
            key: Identifier
            max_attempts: Maximum attempts allowed
            window_minutes: Time window in minutes
            
        Returns:
            Number of remaining attempts
        """
        with self.lock:
            now = time.time()
            window_start = now - (window_minutes * 60)
            
            if key not in self.attempts:
                return max_attempts
            
            # Count attempts in window
            total_attempts = sum(
                count for timestamp, count in self.attempts[key] 
                if timestamp > window_start
            )
            
            return max(0, max_attempts - total_attempts)


# Global rate limiter instance
_rate_limiter = RateLimiter()


def get_rate_limiter() -> RateLimiter:
    """Get the global rate limiter instance"""
    return _rate_limiter
