"""
Production-ready configuration for VAKYAM AI
"""
import os
from pathlib import Path

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-in-production'
    
    # Rasa Configuration
    RASA_API_URL = os.environ.get('RASA_API_URL', 'http://localhost:5005')
    RASA_ACTIONS_URL = os.environ.get('RASA_ACTIONS_URL', 'http://localhost:5055')
    
    # Cache Configuration
    CACHE_DIR = os.environ.get('CACHE_DIR', str(Path(__file__).parent / '.cache'))
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'app.log')
    
    # Security Configuration
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE = int(os.environ.get('RATE_LIMIT_PER_MINUTE', '60'))
    
    # Model Configuration
    MODEL_CACHE_SIZE = int(os.environ.get('MODEL_CACHE_SIZE', '512'))
    MODEL_TIMEOUT = int(os.environ.get('MODEL_TIMEOUT', '30'))

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    # Enhanced security for production
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour
    
    # Performance settings
    SEND_FILE_MAX_AGE_DEFAULT = 31536000  # 1 year for static files

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    SESSION_COOKIE_SECURE = False

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}