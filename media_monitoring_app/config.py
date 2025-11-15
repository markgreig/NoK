"""
Configuration settings for the Media Monitoring Application
"""
import os
from datetime import timedelta

class Config:
    """Base configuration class"""

    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # File upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    REPORTS_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'reports')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size
    ALLOWED_EXTENSIONS = {'csv'}

    # Analysis settings
    DEFAULT_CLIENT_NAME = 'Client'
    TOP_KEYWORDS_COUNT = 50
    SENTIMENT_THRESHOLD = 0.1  # Threshold for neutral sentiment

    # Visualization settings
    CHART_DPI = 100
    CHART_FIGSIZE = (12, 6)
    WORDCLOUD_WIDTH = 1200
    WORDCLOUD_HEIGHT = 600

    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)

    # Performance settings
    CHUNK_SIZE = 10000  # For processing large CSV files in chunks

    @staticmethod
    def init_app(app):
        """Initialize application with config"""
        # Create necessary directories
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.REPORTS_FOLDER, exist_ok=True)
