import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Flask settings
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Gmail console automation settings
    DEFAULT_DELAY_MS = 2000  # delay between emails in milliseconds
    
    # Database settings
    DATABASE_URL = os.getenv('DATABASE_URL')
    
    # Individual database settings (fallback if DATABASE_URL not provided)
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 5432))
    DB_NAME = os.getenv('DB_NAME', 'bulk_email_db')
    DB_USER = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    
    # Database connection pool settings (scalable)
    DB_POOL_MIN = int(os.getenv('DB_POOL_MIN', '2'))  # Free tier: 2, Paid: 5-10
    DB_POOL_MAX = int(os.getenv('DB_POOL_MAX', '5'))  # Free tier: 5, Paid: 20-50
    
    # Long polling settings (scalable)
    LONG_POLL_TIMEOUT = int(os.getenv('LONG_POLL_TIMEOUT', '25'))  # Free tier: 60, Paid: 25
    LONG_POLL_CHECK_INTERVAL = float(os.getenv('LONG_POLL_CHECK_INTERVAL', '0.5'))  # Free tier: 2.0, Paid: 0.5
    DASHBOARD_POLL_TIMEOUT = int(os.getenv('DASHBOARD_POLL_TIMEOUT', '20'))  # Free tier: 30, Paid: 20
    DASHBOARD_POLL_CHECK_INTERVAL = float(os.getenv('DASHBOARD_POLL_CHECK_INTERVAL', '0.5'))  # Free tier: 2.0, Paid: 0.5
    
    # Tab management settings (scalable)
    TAB_IDLE_TIMEOUT = int(os.getenv('TAB_IDLE_TIMEOUT', '300'))  # Free tier: 180, Paid: 300 (seconds)
    TAB_CLEANUP_INTERVAL = int(os.getenv('TAB_CLEANUP_INTERVAL', '60'))  # How often to clean idle tabs (seconds)
    MAX_TABS_PER_USER = int(os.getenv('MAX_TABS_PER_USER', '10'))  # Free tier: 2, Paid: 10+
    
    # User limits (scalable)
    MAX_ACTIVE_USERS = int(os.getenv('MAX_ACTIVE_USERS', '100'))  # Free tier: 5, Paid: 100+
    MAX_CAMPAIGNS_PER_USER = int(os.getenv('MAX_CAMPAIGNS_PER_USER', '10'))  # Free tier: 1, Paid: 10+
    MAX_NORMAL_USERS = int(os.getenv('MAX_NORMAL_USERS', '100'))  # Maximum normal users allowed (set by superadmin)
    
    # Performance settings (scalable)
    ENABLE_DASHBOARD_LONGPOLL = os.getenv('ENABLE_DASHBOARD_LONGPOLL', 'True').lower() == 'true'  # Free tier: False, Paid: True
    
    # Security settings
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    SESSION_SECRET_KEY = os.getenv('SESSION_SECRET_KEY')
    SECRET_KEY = JWT_SECRET_KEY  # Flask compatibility
    
    # Validate required settings
    @classmethod
    def validate(cls):
        """Validate that required configuration is present"""
        errors = []
        
        # Check database config
        if not cls.DATABASE_URL and not cls.DB_PASSWORD:
            errors.append("DATABASE_URL or DB_PASSWORD must be set")
        
        # Check security keys
        if not cls.JWT_SECRET_KEY:
            errors.append("JWT_SECRET_KEY must be set")
        if not cls.SESSION_SECRET_KEY:
            errors.append("SESSION_SECRET_KEY must be set")
        
        if errors:
            raise ValueError(
                "Missing required configuration:\n" + 
                "\n".join(f"  - {error}" for error in errors) +
                "\n\nPlease set these in your .env file"
            )
        
        return True
