import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()


class Config:
    """Base configuration"""

    # Flask configuration
    DEBUG = False
    TESTING = False

    # SQLAlchemy configuration
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = os.getenv('SQLALCHEMY_ECHO', 'False').lower() == 'true'

    # Database connection pooling settings optimized for AWS RDS
    # Pool size can be tuned via DB_POOL_SIZE environment variable
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': int(os.getenv('DB_POOL_SIZE', 10)),  # Maximum number of persistent connections
        'max_overflow': 20,                                # Additional connections under load
        'pool_pre_ping': True,                             # Verify connection before using (detect dropped connections)
        'pool_recycle': 3600,                              # Recycle connections every hour
        'connect_args': {
            'timeout': 10,                                 # Connection timeout
        }
    }

    # Database URL - required for production
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')

    if not SQLALCHEMY_DATABASE_URI:
        raise ValueError(
            "DATABASE_URL environment variable is not set. "
            "Please set it to a valid database connection string. "
            "Example: mysql+pymysql://user:password@host:3306/todos"
        )

    # Server configuration
    PORT = int(os.getenv('PORT', 8080))
    HOST = '0.0.0.0'  # Listen on all interfaces for AWS load balancer

    # CORS configuration
    CORS_HEADERS = 'Content-Type'


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # Use in-memory SQLite for tests
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False

    # Stricter settings for production
    SQLALCHEMY_ECHO = False


def get_config():
    """Get the appropriate configuration based on FLASK_ENV"""
    env = os.getenv('FLASK_ENV', 'production').lower()

    if env == 'development':
        return DevelopmentConfig()
    elif env == 'testing':
        return TestingConfig()
    else:
        return ProductionConfig()
