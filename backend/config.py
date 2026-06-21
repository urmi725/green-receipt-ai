"""
Configuration settings for Green Receipt AI
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Flask configuration
class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database configuration
    DATABASE_PATH = BASE_DIR / 'database' / 'green_receipt.db'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload configuration
    UPLOAD_FOLDER = BASE_DIR / 'backend' / 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}
    
    # API Keys (set via environment variables)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    GOOGLE_VISION_API_KEY = os.environ.get('GOOGLE_VISION_API_KEY', '')
    
    # OCR Configuration
    OCR_ENGINE = 'tesseract'  # Options: 'tesseract', 'google_vision', 'easyocr'
    TESSERACT_CMD = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Windows path
    
    # Sustainability scoring weights
    SCORING_WEIGHTS = {
        'carbon_footprint': 0.3,
        'packaging': 0.25,
        'local_sourcing': 0.2,
        'organic': 0.15,
        'recyclability': 0.1
    }
    
    # LLM Configuration
    LLM_MODEL = 'gpt-3.5-turbo'
    LLM_TEMPERATURE = 0.7
    LLM_MAX_TOKENS = 500
    
    # Data paths
    PRODUCT_CATEGORIES_PATH = BASE_DIR / 'data' / 'product_categories.json'
    GREEN_ALTERNATIVES_PATH = BASE_DIR / 'data' / 'green_alternatives.json'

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
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

# Made with Bob
