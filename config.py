"""
Configuration Management

This module manages environment and connection settings.
Supports both local MongoDB and MongoDB Atlas (cloud).
"""

import os
from enum import Enum

class Environment(Enum):
    """Environment types"""
    LOCAL = "local"
    CLOUD = "cloud"


class Config:
    """
    Configuration class for the Fake News Detector application
    """
    
    # Environment setting (can be overridden by environment variable)
    ENV = os.getenv('FAKE_NEWS_ENV', Environment.CLOUD.value)
    
    # MongoDB Connection Strings
    MONGODB_LOCAL = "mongodb://localhost:27017/"
    MONGODB_ATLAS = "mongodb+srv://gnaneshu:gnaneshu12345@cluster0.bvm5cu5.mongodb.net/"
    
    # Get active connection string based on environment
    @staticmethod
    def get_mongodb_connection():
        """
        Get MongoDB connection string based on environment
        
        Returns:
            str: MongoDB connection string
        """
        if Config.ENV == Environment.LOCAL.value:
            return Config.MONGODB_LOCAL
        else:
            return Config.MONGODB_ATLAS
    
    # Database Configuration
    DATABASE_NAME = "FakeNewsDB"
    NEWS_COLLECTION = "news"
    PREDICTIONS_COLLECTION = "predictions"
    
    # Flask Configuration
    FLASK_HOST = os.getenv('FLASK_HOST', 'localhost')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Model Configuration
    TFIDF_MAX_FEATURES = 5000
    TFIDF_NGRAM_RANGE = (1, 2)
    
    # Training Configuration
    TEST_SIZE = 0.2
    RANDOM_STATE = 42
    
    # Model Paths
    MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
    VECTORIZER_PATH = os.path.join(os.path.dirname(__file__), "vectorizer.pkl")
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'


def get_config():
    """
    Get current configuration
    
    Returns:
        Config: Configuration object
    """
    return Config
