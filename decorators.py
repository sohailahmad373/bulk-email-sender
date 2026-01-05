"""
Authorization Decorators
Provides reusable decorators for route protection and role-based access control
"""

from functools import wraps
from flask import request, jsonify, g
import auth
import logging

logger = logging.getLogger(__name__)


def require_auth(f):
    """
    Decorator to require valid session authentication
    Validates session token and stores user data in Flask g object
    
    Usage:
        @app.route('/api/protected')
        @require_auth
        def protected_route():
            user = g.current_user
            return jsonify({'message': f'Hello {user["username"]}'})
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization', '')
        
        if not auth_header:
            logger.warning(f"Missing Authorization header for {request.path}")
            return jsonify({
                'error': 'Authorization header required',
                'code': 'UNAUTHORIZED'
            }), 401
        
        # Extract token (format: "Bearer <token>")
        token = auth_header.replace('Bearer ', '').strip()
        
        if not token:
            logger.warning(f"Empty token for {request.path}")
            return jsonify({
                'error': 'Invalid authorization token',
                'code': 'UNAUTHORIZED'
            }), 401
        
        # Validate session
        user = auth.validate_session(token)
        
        if not user:
            logger.warning(f"Invalid or expired session for {request.path}")
            return jsonify({
                'error': 'Invalid or expired session',
                'code': 'UNAUTHORIZED'
            }), 401
        
        # Store user in Flask g object for access in route
        g.current_user = user
        g.session_token = token
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_role(roles):
    """
    Decorator to require specific user role(s)
    Must be used with @require_auth
    
    Args:
        roles: Single role string or list of allowed roles
               e.g., 'superuser' or ['admin', 'superuser']
    
    Usage:
        @app.route('/api/admin')
        @require_role(['admin', 'superuser'])
        def admin_route():
            return jsonify({'message': 'Admin access granted'})
        
        @app.route('/api/superuser')
        @require_role('superuser')
        def superuser_route():
            return jsonify({'message': 'Superuser access granted'})
    """
    # Convert single role to list
    if isinstance(roles, str):
        roles = [roles]
    
    def decorator(f):
        @wraps(f)
        @require_auth  # Automatically apply authentication
        def decorated_function(*args, **kwargs):
            user = g.current_user
            
            # Check if user has required role
            if user['role'] not in roles:
                logger.warning(
                    f"User {user['username']} (role: {user['role']}) "
                    f"attempted to access {request.path} (requires: {roles})"
                )
                return jsonify({
                    'error': 'Insufficient permissions',
                    'code': 'FORBIDDEN',
                    'details': {
                        'required_roles': roles,
                        'user_role': user['role']
                    }
                }), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def get_client_ip():
    """
    Helper function to get client IP address
    Handles proxies and load balancers
    
    Returns:
        Client IP address string
    """
    # Check for proxy headers
    if request.headers.get('X-Forwarded-For'):
        # X-Forwarded-For can contain multiple IPs, get the first one
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr
