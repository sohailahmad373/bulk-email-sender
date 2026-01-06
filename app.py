from flask import Flask, request, jsonify, render_template, g
from flask.json.provider import DefaultJSONProvider
from flask_cors import CORS
from datetime import datetime
from config import Config
import data_store
import auth
import database_manager as db
import user_manager
from decorators import require_auth, require_role, get_client_ip
import logging
import time

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CustomJSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)


app = Flask(__name__)
app.json = CustomJSONProvider(app)
app.config['SECRET_KEY'] = Config.JWT_SECRET_KEY

# Enable CORS for all routes
CORS(app, resources={r"/*": {"origins": "*"}})


# Add security headers to all responses
@app.after_request
def add_security_headers(response):
    """Add security headers to all responses"""
    # Content Security Policy - Allow same origin and inline scripts (needed for our app)
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data: https:; "
        "connect-src 'self'"
    )
    
    # Prevent clickjacking attacks
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    
    # Prevent MIME type sniffing
    response.headers['X-Content-Type-Options'] = 'nosniff'
    
    # Enable XSS protection
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Referrer policy
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    
    return response


# ============================================================================
# TAB MANAGEMENT ENDPOINTS (Long Polling - efficient and reliable)
# ============================================================================

@app.route('/')
def index():
    """Redirect to login page"""
    return render_template('login.html')

@app.route('/login')
def login_page():
    """Serve the login page"""
    return render_template('login.html')


@app.route('/dashboard/superuser')
def superuser_dashboard():
    """Serve superuser dashboard"""
    return render_template('dashboard_superuser.html')


@app.route('/dashboard/admin')
def admin_dashboard():
    """Serve admin dashboard"""
    return render_template('dashboard_admin.html')


@app.route('/dashboard/normal')
def normal_dashboard():
    """Serve normal user dashboard"""
    return render_template('dashboard_normal.html')


# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.route('/api/auth/login', methods=['POST'])
def login():
    """
    User login endpoint
    Validates credentials, creates session, returns token
    Rate limited to prevent brute force attacks
    """
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({
            'error': 'Username and password required',
            'code': 'VALIDATION_ERROR'
        }), 400
    
    # Get client IP for rate limiting
    client_ip = get_client_ip()
    rate_limiter = auth.get_rate_limiter()
    
    # Check rate limit
    if not rate_limiter.is_allowed(client_ip, max_attempts=5, window_minutes=15):
        remaining = rate_limiter.get_remaining_attempts(client_ip)
        logger.warning(f"Rate limit exceeded for IP {client_ip}")
        return jsonify({
            'error': 'Too many login attempts. Please try again later.',
            'code': 'RATE_LIMIT_EXCEEDED',
            'details': {
                'retry_after_minutes': 15
            }
        }), 429
    
    # Get user from database
    query = """
        SELECT id, username, password_hash, role, is_active
        FROM users
        WHERE username = %s
    """
    user = db.execute_query(query, (username,), fetch_one=True)
    
    if not user:
        # Record failed attempt
        rate_limiter.record_attempt(client_ip)
        logger.warning(f"Login attempt for non-existent user: {username}")
        return jsonify({
            'error': 'Invalid credentials',
            'code': 'UNAUTHORIZED'
        }), 401
    
    # Check if user is active
    if not user['is_active']:
        logger.warning(f"Login attempt for inactive user: {username}")
        return jsonify({
            'error': 'Account is inactive',
            'code': 'USER_INACTIVE'
        }), 403
    
    # Verify password
    if not auth.verify_password(password, user['password_hash']):
        # Record failed attempt
        rate_limiter.record_attempt(client_ip)
        logger.warning(f"Failed login attempt for user: {username}")
        return jsonify({
            'error': 'Invalid credentials',
            'code': 'UNAUTHORIZED'
        }), 401
    
    # Clear rate limit attempts on successful login
    rate_limiter.clear_attempts(client_ip)
    
    # Create JWT session (no database storage)
    user_agent = request.headers.get('User-Agent', '')
    session = auth.create_session(
        user_id=user['id'],
        ip_address=client_ip,
        user_agent=user_agent
    )
    
    logger.info(f"User logged in: {username}")
    
    return jsonify({
        'token': session['token'],
        'user': {
            'id': user['id'],
            'username': user['username'],
            'role': user['role']
        }
    }), 200


@app.route('/api/auth/logout', methods=['POST'])
@require_auth
def logout():
    """
    User logout endpoint
    Invalidates the current session
    """
    token = g.session_token
    user = g.current_user
    
    # Invalidate session
    auth.invalidate_session(token)
    
    return jsonify({
        'message': 'Logged out successfully'
    }), 200


@app.route('/api/auth/me', methods=['GET'])
@require_auth
def get_current_user_info():
    """
    Get current authenticated user information
    """
    user = g.current_user
    
    return jsonify({
        'id': user['user_id'],
        'username': user['username'],
        'role': user['role']
    }), 200


# ============================================================================
# USER MANAGEMENT ENDPOINTS
# ============================================================================

@app.route('/api/users', methods=['GET'])
@require_role(['admin', 'superuser'])
def get_users():
    """
    Get all users (optionally filtered by role)
    Requires admin or superuser role
    """
    role_filter = request.args.get('role')
    
    try:
        users = user_manager.get_all_users(role_filter=role_filter)
        
        # Remove sensitive data
        for user in users:
            user.pop('password_hash', None)
        
        return jsonify(users), 200
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        return jsonify({
            'error': 'Failed to retrieve users',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users', methods=['POST'])
@require_role(['admin', 'superuser'])
def create_user_endpoint():
    """
    Create a new user
    Superusers can create any role, admins can only create normal users
    """
    data = request.json
    current_user = g.current_user
    
    username = data.get('username', '').strip()
    password = data.get('password', '')
    role = data.get('role', 'normal')
    
    # Validate required fields
    if not username or not password:
        return jsonify({
            'error': 'Username and password are required',
            'code': 'VALIDATION_ERROR'
        }), 400
    
    # Check role permissions
    if current_user['role'] == 'admin' and role != 'normal':
        return jsonify({
            'error': 'Admins can only create normal users',
            'code': 'FORBIDDEN'
        }), 403
    
    try:
        user_id = user_manager.create_user(
            username=username,
            password=password,
            role=role,
            created_by=current_user['user_id']
        )
        
        # Get created user
        user = user_manager.get_user_by_id(user_id)
        user.pop('password_hash', None)
        
        return jsonify(user), 201
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'VALIDATION_ERROR'
        }), 400
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        return jsonify({
            'error': 'Failed to create user',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users/<user_id>', methods=['GET'])
@require_role(['admin', 'superuser'])
def get_user(user_id):
    """
    Get user by ID
    Requires admin or superuser role
    """
    try:
        user = user_manager.get_user_by_id(user_id)
        
        if not user:
            return jsonify({
                'error': 'User not found',
                'code': 'NOT_FOUND'
            }), 404
        
        user.pop('password_hash', None)
        return jsonify(user), 200
        
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        return jsonify({
            'error': 'Failed to retrieve user',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users/<user_id>/deactivate', methods=['PUT'])
@require_role(['admin', 'superuser'])
def deactivate_user_endpoint(user_id):
    """
    Deactivate a user
    Admins can only deactivate normal users
    Superusers can deactivate any user
    """
    current_user = g.current_user
    
    try:
        # Get target user
        target_user = user_manager.get_user_by_id(user_id)
        
        if not target_user:
            return jsonify({
                'error': 'User not found',
                'code': 'NOT_FOUND'
            }), 404
        
        # Check permissions
        if current_user['role'] == 'admin' and target_user['role'] != 'normal':
            return jsonify({
                'error': 'Admins can only deactivate normal users',
                'code': 'FORBIDDEN'
            }), 403
        
        # Deactivate user
        user_manager.deactivate_user(user_id)
        
        return jsonify({
            'message': 'User deactivated successfully'
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'NOT_FOUND'
        }), 404
    except Exception as e:
        logger.error(f"Error deactivating user: {e}")
        return jsonify({
            'error': 'Failed to deactivate user',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users/<user_id>/reactivate', methods=['PUT'])
@require_role(['admin', 'superuser'])
def reactivate_user_endpoint(user_id):
    """
    Reactivate a user
    Requires admin or superuser role
    """
    current_user = g.current_user
    
    try:
        # Get target user
        target_user = user_manager.get_user_by_id(user_id)
        
        if not target_user:
            return jsonify({
                'error': 'User not found',
                'code': 'NOT_FOUND'
            }), 404
        
        # Reactivate user
        user_manager.reactivate_user(user_id)
        
        return jsonify({
            'message': 'User reactivated successfully'
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'NOT_FOUND'
        }), 404
    except Exception as e:
        logger.error(f"Error reactivating user: {e}")
        return jsonify({
            'error': 'Failed to reactivate user',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users/<user_id>', methods=['PUT'])
@require_role(['admin', 'superuser'])
def update_user_endpoint(user_id):
    """
    Update user information
    Admins can only update normal users
    Superusers can update any user
    """
    current_user = g.current_user
    data = request.json
    
    try:
        # Get target user
        target_user = user_manager.get_user_by_id(user_id)
        
        if not target_user:
            return jsonify({
                'error': 'User not found',
                'code': 'NOT_FOUND'
            }), 404
        
        # Check permissions
        if current_user['role'] == 'admin' and target_user['role'] != 'normal':
            return jsonify({
                'error': 'Admins can only update normal users',
                'code': 'FORBIDDEN'
            }), 403
        
        # Update user
        username = data.get('username')
        role = data.get('role')
        
        # Admins cannot change role
        if current_user['role'] == 'admin' and role and role != target_user['role']:
            return jsonify({
                'error': 'Admins cannot change user roles',
                'code': 'FORBIDDEN'
            }), 403
        
        user_manager.update_user(user_id, username=username, role=role)
        
        # Get updated user
        updated_user = user_manager.get_user_by_id(user_id)
        updated_user.pop('password_hash', None)
        
        return jsonify(updated_user), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'VALIDATION_ERROR'
        }), 400
    except Exception as e:
        logger.error(f"Error updating user: {e}")
        return jsonify({
            'error': 'Failed to update user',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users/<user_id>', methods=['DELETE'])
@require_role(['admin', 'superuser'])
def delete_user_endpoint(user_id):
    """
    Delete a user permanently
    Admins can only delete normal users
    Superusers can delete any user
    """
    current_user = g.current_user
    
    try:
        # Get target user
        target_user = user_manager.get_user_by_id(user_id)
        
        if not target_user:
            return jsonify({
                'error': 'User not found',
                'code': 'NOT_FOUND'
            }), 404
        
        # Check permissions
        if current_user['role'] == 'admin' and target_user['role'] != 'normal':
            return jsonify({
                'error': 'Admins can only delete normal users',
                'code': 'FORBIDDEN'
            }), 403
        
        # Prevent self-deletion
        if current_user['user_id'] == user_id:
            return jsonify({
                'error': 'Cannot delete your own account',
                'code': 'FORBIDDEN'
            }), 403
        
        # Delete user
        user_manager.delete_user(user_id)
        
        return jsonify({
            'message': 'User deleted successfully'
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'NOT_FOUND'
        }), 404
    except Exception as e:
        logger.error(f"Error deleting user: {e}")
        return jsonify({
            'error': 'Failed to delete user',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users/<user_id>/password', methods=['PUT'])
@require_role(['admin', 'superuser'])
def change_user_password_endpoint(user_id):
    """
    Change user password
    Admins can only change passwords for normal users
    Superusers can change any user's password
    """
    current_user = g.current_user
    data = request.json
    
    new_password = data.get('password', '')
    
    if not new_password:
        return jsonify({
            'error': 'Password is required',
            'code': 'VALIDATION_ERROR'
        }), 400
    
    try:
        # Get target user
        target_user = user_manager.get_user_by_id(user_id)
        
        if not target_user:
            return jsonify({
                'error': 'User not found',
                'code': 'NOT_FOUND'
            }), 404
        
        # Check permissions
        if current_user['role'] == 'admin' and target_user['role'] != 'normal':
            return jsonify({
                'error': 'Admins can only change passwords for normal users',
                'code': 'FORBIDDEN'
            }), 403
        
        # Change password
        user_manager.change_user_password(user_id, new_password)
        
        return jsonify({
            'message': 'Password changed successfully'
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'NOT_FOUND'
        }), 404
    except Exception as e:
        logger.error(f"Error changing password: {e}")
        return jsonify({
            'error': 'Failed to change password',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/users/<user_id>/stats', methods=['GET'])
@require_auth
def get_user_stats_endpoint(user_id):
    """
    Get user statistics
    Normal users can only view their own stats
    Admins and superusers can view any user's stats
    """
    current_user = g.current_user
    
    # Check permissions
    if current_user['role'] == 'normal' and current_user['user_id'] != user_id:
        return jsonify({
            'error': 'You can only view your own statistics',
            'code': 'FORBIDDEN'
        }), 403
    
    try:
        stats = user_manager.get_user_stats(user_id)
        return jsonify(stats), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'NOT_FOUND'
        }), 404
    except Exception as e:
        logger.error(f"Error getting user stats: {e}")
        return jsonify({
            'error': 'Failed to retrieve user statistics',
            'code': 'SERVER_ERROR'
        }), 500


# ============================================================================
# INJECTOR CODE MANAGEMENT ENDPOINTS
# ============================================================================

@app.route('/api/injector/code', methods=['GET'])
@require_role('normal')
def get_injector_code():
    """
    Get personalized injector code for normal user
    Simple script with just user_id for tab identification
    """
    import injector_manager
    from config import Config
    
    current_user = g.current_user
    
    try:
        # Get active injector template
        template_data = injector_manager.get_active_injector_template()
        
        if not template_data:
            logger.error("No active injector template found")
            return jsonify({
                'error': 'No active injector code available',
                'code': 'NOT_FOUND'
            }), 404
        
        # Personalize the code with just user_id
        # Force HTTPS for production (Gmail requires HTTPS)
        server_url = request.host_url.rstrip('/')
        if not server_url.startswith('https://') and 'localhost' not in server_url and '127.0.0.1' not in server_url:
            server_url = server_url.replace('http://', 'https://')
        
        personalized_code = injector_manager.personalize_injector_code(
            template=template_data['code_template'],
            user_id=current_user['user_id'],
            server_url=server_url
        )
        
        return jsonify({
            'script': personalized_code
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating injector code: {e}")
        return jsonify({
            'error': 'Failed to generate injector code',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/injector/template', methods=['GET'])
@require_role('superuser')
def get_injector_template():
    """
    Get current injector template (superuser only)
    Returns the active template with metadata
    """
    import injector_manager
    
    try:
        template_data = injector_manager.get_active_injector_template()
        
        if not template_data:
            return jsonify({
                'error': 'No active injector template found',
                'code': 'NOT_FOUND'
            }), 404
        
        return jsonify(template_data), 200
        
    except Exception as e:
        logger.error(f"Error getting injector template: {e}")
        return jsonify({
            'error': 'Failed to retrieve injector template',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/injector/template', methods=['PUT'])
@require_role('superuser')
def update_injector_template():
    """
    Update injector template (superuser only)
    """
    import injector_manager
    
    current_user = g.current_user
    data = request.json
    
    code_template = data.get('code_template', '').strip()
    
    if not code_template:
        return jsonify({
            'error': 'code_template is required',
            'code': 'VALIDATION_ERROR'
        }), 400
    
    try:
        # Save template
        injector_manager.save_injector_template(code=code_template)
        
        return jsonify({
            'message': 'Injector template updated successfully'
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'VALIDATION_ERROR'
        }), 400
    except Exception as e:
        logger.error(f"Error updating injector template: {e}")
        return jsonify({
            'error': 'Failed to update injector template',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/injector/history', methods=['GET'])
@require_role('superuser')
def get_injector_history():
    """
    Get injector history (deprecated - no versioning)
    Returns empty array for backward compatibility
    """
    return jsonify([]), 200


@app.route('/api/injector/revoke-all-tokens', methods=['POST'])
@require_role('superuser')
def revoke_all_injector_tokens():
    """
    Deprecated - no tokens to revoke (simple user_id based system)
    """
    current_user = g.current_user
    
    return jsonify({
        'revoked_count': 0,
        'message': 'No tokens to revoke - system uses simple user_id identification'
    }), 200


# ============================================================================
# SYSTEM SETTINGS ENDPOINTS (Superuser Only)
# ============================================================================

@app.route('/api/settings', methods=['GET'])
@require_role('superuser')
def get_system_settings():
    """Get all system settings"""
    import system_settings
    
    try:
        settings = system_settings.get_all_settings()
        return jsonify(settings), 200
    except Exception as e:
        logger.error(f"Error getting settings: {e}")
        return jsonify({'error': 'Failed to get settings'}), 500


@app.route('/api/settings/max-normal-users', methods=['GET'])
@require_role('superuser')
def get_max_normal_users_setting():
    """Get maximum normal users limit"""
    import system_settings
    
    try:
        limit = system_settings.get_max_normal_users()
        
        # Get current count
        count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'normal' AND is_active = TRUE"
        result = db.execute_query(count_query, fetch_one=True)
        current_count = result['count'] if result else 0
        
        return jsonify({
            'max_limit': limit,
            'current_count': current_count,
            'available': limit - current_count
        }), 200
    except Exception as e:
        logger.error(f"Error getting max normal users: {e}")
        return jsonify({'error': 'Failed to get setting'}), 500


@app.route('/api/settings/max-normal-users', methods=['PUT'])
@require_role('superuser')
def update_max_normal_users_setting():
    """Update maximum normal users limit"""
    import system_settings
    
    data = request.json
    new_limit = data.get('limit')
    
    if new_limit is None:
        return jsonify({'error': 'limit is required'}), 400
    
    try:
        new_limit = int(new_limit)
        if new_limit < 1:
            return jsonify({'error': 'Limit must be at least 1'}), 400
        
        # Check if new limit is less than current users
        count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'normal' AND is_active = TRUE"
        result = db.execute_query(count_query, fetch_one=True)
        current_count = result['count'] if result else 0
        
        if new_limit < current_count:
            return jsonify({
                'error': f'Cannot set limit below current user count ({current_count})'
            }), 400
        
        system_settings.set_max_normal_users(new_limit)
        
        return jsonify({
            'message': 'Limit updated successfully',
            'max_limit': new_limit,
            'current_count': current_count
        }), 200
        
    except ValueError:
        return jsonify({'error': 'Invalid limit value'}), 400
    except Exception as e:
        logger.error(f"Error updating max normal users: {e}")
        return jsonify({'error': 'Failed to update setting'}), 500


# ============================================================================
# TAB MANAGEMENT ENDPOINTS (HTTP-based for Gmail console compatibility)
# ============================================================================

@app.route('/api/tabs/register-http', methods=['POST'])
def register_tab_http():
    """Register a tab via HTTP (for Gmail console - no WebSocket needed)"""
    data = request.json
    
    tab_id = data.get('tab_id')
    email = data.get('email')
    user_id = data.get('user_id')
    
    if not all([tab_id, email, user_id]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Register tab
    tab = data_store.register_tab(tab_id, email, user_id)
    
    return jsonify({'message': 'Tab registered', 'tab_id': tab_id}), 201


@app.route('/api/tabs/<tab_id>/long-poll', methods=['GET'])
def long_poll_campaign(tab_id):
    """
    Long polling endpoint - holds connection until campaign available or timeout (scalable)
    Timeout and check interval configured via Config for different deployment tiers
    """
    import campaign_manager
    
    try:
        # Mark tab as connected (this makes it show as online)
        tab = data_store.get_tab_by_id(tab_id)
        if not tab:
            logger.warning(f"Tab {tab_id} not found - may have been cleaned up")
            return jsonify({'error': 'Tab not found - please re-register'}), 404
        
        # Update connection status - THIS MAKES TAB ONLINE
        data_store.mark_tab_connected(tab_id)
        
        # Scalable settings from Config
        start_time = time.time()
        check_interval = Config.LONG_POLL_CHECK_INTERVAL
        timeout = Config.LONG_POLL_TIMEOUT
        
        while time.time() - start_time < timeout:
            # Check for campaign assignment
            campaigns = campaign_manager.get_all_campaigns()
            running_campaigns = [c for c in campaigns if c['status'] == 'running']
            
            for campaign in running_campaigns:
                assigned_recipients = campaign.get('assigned_recipients', {})
                if tab_id in assigned_recipients:
                    tab_recipients = assigned_recipients[tab_id]
                    sent_recipients = set(campaign.get('sent_recipients', []))
                    
                    # Filter out already sent
                    remaining = [r for r in tab_recipients if r not in sent_recipients]
                    
                    if remaining:
                        # Found work! Respond immediately
                        return jsonify({
                            'campaign': {
                                'id': campaign['id'],
                                'name': campaign['name'],
                                'subject': campaign['subject'],
                                'body': campaign['body'],
                                'recipients': remaining,
                                'is_html': campaign['is_html']
                            }
                        }), 200
            
            # No work yet, sleep briefly and check again
            time.sleep(check_interval)
        
        # Timeout reached, no work available
        return jsonify({'campaign': None}), 200
        
    except Exception as e:
        logger.error(f"Error in long poll: {e}")
        return jsonify({'error': 'Server error'}), 500
    finally:
        # Mark tab as disconnected (will reconnect immediately)
        data_store.mark_tab_disconnected(tab_id)


@app.route('/api/tabs', methods=['GET'])
@require_auth
def get_tabs():
    """Get all tabs with their connection status and cleanup stale ones"""
    current_user = g.current_user
    
    # Manual cleanup on refresh - remove tabs offline for 3+ minutes
    now = datetime.now()
    stale_tab_ids = []
    
    all_tabs = data_store.get_all_tabs()
    for tab in all_tabs:
        if not tab['connected'] and tab.get('last_disconnected'):
            time_since_disconnect = (now - tab['last_disconnected']).total_seconds()
            if time_since_disconnect > 180:  # 3 minutes
                stale_tab_ids.append(tab['id'])
    
    # Remove stale tabs
    for tab_id in stale_tab_ids:
        data_store.remove_tab(tab_id)
    
    # Get fresh tab list
    if current_user['role'] in ['admin', 'superuser']:
        tabs = data_store.get_all_tabs()
    else:
        tabs = data_store.get_tabs_by_user(current_user['user_id'])
    
    return jsonify(tabs), 200


@app.route('/api/dashboard/long-poll-updates', methods=['GET'])
@require_auth
def long_poll_dashboard_updates():
    """
    Unified long polling for dashboard (scalable)
    Can be disabled via Config.ENABLE_DASHBOARD_LONGPOLL for free tier
    Timeout and check interval configured via Config
    """
    import campaign_manager
    
    current_user = g.current_user
    
    # Check if dashboard long-polling is enabled (scalable)
    if not Config.ENABLE_DASHBOARD_LONGPOLL:
        # Return immediately without long-polling (free tier optimization)
        if current_user['role'] in ['admin', 'superuser']:
            tabs = data_store.get_all_tabs()
        else:
            tabs = data_store.get_tabs_by_user(current_user['user_id'])
        
        campaigns = campaign_manager.get_all_campaigns() if current_user['role'] in ['admin', 'superuser'] else campaign_manager.get_campaigns_by_user(current_user['user_id'])
        campaign = campaigns[0] if campaigns else None
        
        return jsonify({
            'tabs': tabs,
            'campaign': campaign,
            'changed': False,
            'tabs_changed': False,
            'campaign_changed': False
        }), 200
    
    try:
        # Get initial state
        if current_user['role'] in ['admin', 'superuser']:
            initial_tabs = data_store.get_all_tabs()
        else:
            initial_tabs = data_store.get_tabs_by_user(current_user['user_id'])
        
        initial_total_count = len(initial_tabs)
        initial_online_count = len([t for t in initial_tabs if t['status'] == 'online'])
        
        # Get initial campaign state
        campaigns = campaign_manager.get_all_campaigns() if current_user['role'] in ['admin', 'superuser'] else campaign_manager.get_campaigns_by_user(current_user['user_id'])
        initial_campaign = campaigns[0] if campaigns else None
        initial_sent_count = len(initial_campaign.get('sent_recipients', [])) if initial_campaign else 0
        initial_campaign_status = initial_campaign['status'] if initial_campaign else None
        
        # Scalable settings from Config
        start_time = time.time()
        timeout = Config.DASHBOARD_POLL_TIMEOUT
        check_interval = Config.DASHBOARD_POLL_CHECK_INTERVAL
        
        while time.time() - start_time < timeout:
            # No cleanup - minimal resource usage
            
            # Check tabs
            if current_user['role'] in ['admin', 'superuser']:
                current_tabs = data_store.get_all_tabs()
            else:
                current_tabs = data_store.get_tabs_by_user(current_user['user_id'])
            
            current_total_count = len(current_tabs)
            current_online_count = len([t for t in current_tabs if t['status'] == 'online'])
            
            # Check campaign
            campaigns = campaign_manager.get_all_campaigns() if current_user['role'] in ['admin', 'superuser'] else campaign_manager.get_campaigns_by_user(current_user['user_id'])
            current_campaign = campaigns[0] if campaigns else None
            current_sent_count = len(current_campaign.get('sent_recipients', [])) if current_campaign else 0
            current_campaign_status = current_campaign['status'] if current_campaign else None
            
            # Check if anything changed (total count OR online count)
            tabs_changed = (current_total_count != initial_total_count or 
                          current_online_count != initial_online_count)
            campaign_changed = (
                current_sent_count != initial_sent_count or 
                current_campaign_status != initial_campaign_status or
                (initial_campaign is None and current_campaign is not None) or
                (initial_campaign is not None and current_campaign is None)
            )
            
            if tabs_changed or campaign_changed:
                return jsonify({
                    'tabs': current_tabs,
                    'campaign': current_campaign,
                    'changed': True,
                    'tabs_changed': tabs_changed,
                    'campaign_changed': campaign_changed
                }), 200
            
            time.sleep(check_interval)
        
        # Timeout - return current state
        return jsonify({
            'tabs': current_tabs,
            'campaign': current_campaign,
            'changed': False,
            'tabs_changed': False,
            'campaign_changed': False
        }), 200
        
    except Exception as e:
        logger.error(f"Error in dashboard long poll: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Server error'}), 500


@app.route('/api/tabs/<tab_id>', methods=['DELETE'])
def remove_tab(tab_id):
    """Remove a tab"""
    success = data_store.remove_tab(tab_id)
    if success:
        return jsonify({'message': 'Tab removed'}), 200
    return jsonify({'error': 'Tab not found'}), 404


@app.route('/api/campaigns', methods=['GET'])
@require_auth
def get_campaigns():
    """
    Get campaigns for current user
    Normal users see only their campaigns
    Admins and superusers see all campaigns
    """
    import campaign_manager
    
    current_user = g.current_user
    
    try:
        if current_user['role'] in ['admin', 'superuser']:
            campaigns = campaign_manager.get_all_campaigns()
        else:
            campaigns = campaign_manager.get_campaigns_by_user(current_user['user_id'])
        
        return jsonify(campaigns), 200
        
    except Exception as e:
        logger.error(f"Error getting campaigns: {e}")
        return jsonify({
            'error': 'Failed to retrieve campaigns',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/campaigns/preview', methods=['POST'])
@require_auth
def preview_campaign():
    """
    Preview campaign - renders HTML to final format
    Returns the exact content that will be sent to recipients
    """
    data = request.json
    body = data.get('body', '').strip()
    is_html = data.get('is_html', False)
    
    if not body:
        return jsonify({
            'error': 'Body is required',
            'code': 'VALIDATION_ERROR'
        }), 400
    
    try:
        if is_html:
            # Render HTML to final format (same as tabs would do)
            import re
            
            # Clean and prepare HTML for Gmail
            rendered = body
            
            # Remove script and style tags
            rendered = re.sub(r'<script[^>]*>.*?</script>', '', rendered, flags=re.DOTALL | re.IGNORECASE)
            rendered = re.sub(r'<style[^>]*>.*?</style>', '', rendered, flags=re.DOTALL | re.IGNORECASE)
            
            # Ensure Gmail-compatible structure
            if not rendered.startswith('<div') and not rendered.startswith('<p'):
                rendered = f'<div>{rendered}</div>'
            
            return jsonify({
                'rendered_body': rendered,
                'is_html': True
            }), 200
        else:
            # Plain text - return as is
            return jsonify({
                'rendered_body': body,
                'is_html': False
            }), 200
            
    except Exception as e:
        logger.error(f"Error previewing campaign: {e}")
        return jsonify({
            'error': 'Failed to preview campaign',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/campaigns', methods=['POST'])
@require_auth
def create_campaign():
    """
    Create a new campaign
    Campaign starts automatically - tabs will pick it up via long polling
    Body should be pre-rendered (from preview endpoint)
    """
    import campaign_manager
    
    current_user = g.current_user
    data = request.json
    
    name = data.get('name', 'Untitled Campaign')
    subject = data.get('subject', '')
    body = data.get('body', '')
    rendered_body = data.get('rendered_body', '').strip()  # Pre-rendered from preview
    is_html = data.get('is_html', False)
    recipients_raw = data.get('recipients', '')
    
    # Use rendered_body if provided, otherwise use body
    final_body = rendered_body if rendered_body else body
    
    # Parse recipients (one per line)
    recipients = [r.strip() for r in recipients_raw.split('\n') if r.strip()]
    
    if not recipients:
        return jsonify({'error': 'No recipients provided'}), 400
    
    # Remove duplicates while preserving order
    seen = set()
    unique_recipients = []
    duplicates_removed = 0
    
    for email in recipients:
        email_lower = email.lower()  # Case-insensitive duplicate check
        if email_lower not in seen:
            seen.add(email_lower)
            unique_recipients.append(email)
        else:
            duplicates_removed += 1
    
    recipients = unique_recipients
    
    try:
        campaign_id = campaign_manager.create_campaign(
            user_id=current_user['user_id'],
            name=name,
            subject=subject,
            body=final_body,  # Use final rendered body
            recipients=recipients,
            is_html=is_html
        )
        
        campaign = campaign_manager.get_campaign(campaign_id)
        
        return jsonify(campaign), 201
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'code': 'NO_TABS_AVAILABLE'
        }), 400
    except Exception as e:
        logger.error(f"Error creating campaign: {e}")
        return jsonify({
            'error': 'Failed to create campaign',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/campaigns/<campaign_id>', methods=['GET'])
@require_auth
def get_campaign(campaign_id):
    """
    Get specific campaign
    Normal users can only view their own campaigns
    """
    import campaign_manager
    
    current_user = g.current_user
    
    try:
        campaign = campaign_manager.get_campaign(campaign_id)
        
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        # Check authorization
        if current_user['role'] == 'normal' and campaign['user_id'] != current_user['user_id']:
            return jsonify({
                'error': 'You can only view your own campaigns',
                'code': 'FORBIDDEN'
            }), 403
        
        return jsonify(campaign), 200
        
    except Exception as e:
        logger.error(f"Error getting campaign: {e}")
        return jsonify({
            'error': 'Failed to retrieve campaign',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/campaigns/<campaign_id>', methods=['DELETE'])
@require_auth
def delete_campaign(campaign_id):
    """Delete a campaign"""
    import campaign_manager
    
    current_user = g.current_user
    
    try:
        # Get campaign to check ownership
        campaign = campaign_manager.get_campaign(campaign_id)
        
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        # Check authorization
        if current_user['role'] == 'normal' and campaign['user_id'] != current_user['user_id']:
            return jsonify({
                'error': 'You can only delete your own campaigns',
                'code': 'FORBIDDEN'
            }), 403
        
        # Delete campaign
        success = campaign_manager.delete_campaign(campaign_id)
        
        if not success:
            return jsonify({'error': 'Campaign not found'}), 404
        
        return jsonify({'message': 'Campaign deleted'}), 200
        
    except Exception as e:
        logger.error(f"Error deleting campaign: {e}")
        return jsonify({
            'error': 'Failed to delete campaign',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/campaigns/<campaign_id>/pause', methods=['POST'])
@require_auth
def pause_campaign(campaign_id):
    """Pause a running campaign"""
    import campaign_manager
    
    current_user = g.current_user
    
    try:
        campaign = campaign_manager.get_campaign(campaign_id)
        
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        if current_user['role'] == 'normal' and campaign['user_id'] != current_user['user_id']:
            return jsonify({'error': 'Forbidden'}), 403
        
        updated_campaign = campaign_manager.pause_campaign(campaign_id)
        
        if not updated_campaign:
            return jsonify({'error': 'Campaign not found or not running'}), 400
        
        return jsonify(updated_campaign), 200
        
    except Exception as e:
        logger.error(f"Error pausing campaign: {e}")
        return jsonify({'error': 'Failed to pause campaign'}), 500


@app.route('/api/campaigns/<campaign_id>/status', methods=['GET'])
def get_campaign_status_public(campaign_id):
    """
    Get campaign status (public endpoint for tabs)
    No authentication required - tabs need to check if campaign is paused
    Returns only the status field
    """
    import campaign_manager
    
    try:
        campaign = campaign_manager.get_campaign(campaign_id)
        
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        # Return only status - no sensitive data
        return jsonify({
            'id': campaign['id'],
            'status': campaign['status']
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting campaign status: {e}")
        return jsonify({'error': 'Failed to get campaign status'}), 500


@app.route('/api/campaigns/<campaign_id>/mark-sent', methods=['POST'])
def mark_sent(campaign_id):
    """Mark a recipient as sent"""
    import campaign_manager
    
    data = request.json
    recipient = data.get('recipient')
    
    if not recipient:
        return jsonify({'error': 'recipient required'}), 400
    
    try:
        success = campaign_manager.mark_recipient_sent(campaign_id, recipient)
        
        if success:
            return jsonify({'status': 'ok'}), 200
        return jsonify({'error': 'Campaign not found'}), 404
        
    except Exception as e:
        logger.error(f"Error marking sent: {e}")
        return jsonify({'error': 'Failed to mark sent'}), 500


@app.route('/api/campaigns/<campaign_id>/mark-failed', methods=['POST'])
def mark_failed(campaign_id):
    """Mark a recipient as failed"""
    import campaign_manager
    
    data = request.json
    recipient = data.get('recipient')
    error = data.get('error', 'Unknown error')
    
    if not recipient:
        return jsonify({'error': 'recipient required'}), 400
    
    try:
        success = campaign_manager.mark_recipient_failed(campaign_id, recipient, error)
        
        if success:
            return jsonify({'status': 'ok'}), 200
        return jsonify({'error': 'Campaign not found'}), 404
        
    except Exception as e:
        logger.error(f"Error marking failed: {e}")
        return jsonify({'error': 'Failed to mark failed'}), 500


# =============================================================================
# APPLICATION INITIALIZATION (runs for both Gunicorn and direct execution)
# =============================================================================

def initialize_app():
    """Initialize database and system settings"""
    # Initialize database connection pool (scalable via Config)
    logger.info("Initializing database connection pool...")
    db.initialize_pool()  # Uses Config.DB_POOL_MIN and Config.DB_POOL_MAX
    
    # Validate configuration
    logger.info("Validating configuration...")
    try:
        Config.validate()
        logger.info("✓ Configuration valid")
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        raise
    
    # Test database connection
    if db.test_connection():
        logger.info("✓ Database connection successful")
    else:
        logger.error("✗ Database connection failed")
        raise Exception("Database connection failed")
    
    # Initialize system settings (create table if needed)
    logger.info("Initializing system settings...")
    try:
        import system_settings
        
        # Create table if it doesn't exist
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS system_settings (
            key VARCHAR(100) PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        db.execute_update(create_table_sql)
        
        # Initialize default settings
        system_settings.initialize_default_settings()
        logger.info("✓ System settings initialized")
    except Exception as e:
        logger.warning(f"System settings initialization failed: {e}")
        logger.info("Continuing without system settings...")
    
    logger.info(f"Starting Flask app with Long Polling on {Config.HOST}:{Config.PORT}")
    logger.info(f"Scalability settings: DB Pool={Config.DB_POOL_MIN}-{Config.DB_POOL_MAX}, "
                f"LongPoll={Config.LONG_POLL_TIMEOUT}s, Dashboard={'Enabled' if Config.ENABLE_DASHBOARD_LONGPOLL else 'Disabled'}")


# Initialize app when module is loaded (works with Gunicorn)
initialize_app()


if __name__ == '__main__':
    # Use PORT from environment (Koyeb/Render sets this)
    import os
    port = int(os.getenv('PORT', Config.PORT))
    logger.info(f"Running on port {port}")
    app.run(host='0.0.0.0', port=port, debug=Config.DEBUG, threaded=True)
