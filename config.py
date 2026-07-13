#!/usr/bin/env python3
"""
Configuration file for PDF Summarization API
"""

import os
import tempfile
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration class"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-very-long-random-secret-key-here-change-this')
    API_KEY = os.getenv('API_KEY', 'test-key-123')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    
    # File upload settings
    _RUNTIME_ROOT = tempfile.gettempdir() if os.getenv('VERCEL') else '.'
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', os.path.join(_RUNTIME_ROOT, 'uploads'))
    OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', os.path.join(_RUNTIME_ROOT, 'summaries'))
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16MB
    
    # Logging settings
    LOG_FOLDER = os.getenv('LOG_FOLDER', os.path.join(_RUNTIME_ROOT, 'logs'))
    
    # Processing settings
    SUMMARY_WORD_LIMIT = 50
    SUMMARY_PREFIX_WORDS = 25
    SUMMARY_SUFFIX_WORDS = 15

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    UPLOAD_FOLDER = 'test_uploads'
    OUTPUT_FOLDER = 'test_summaries'
    LOG_FOLDER = 'test_logs'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

# Get current configuration
def get_config():
    """Get configuration based on environment"""
    env = os.getenv('FLASK_ENV', 'development')
    return config.get(env, config['default'])