"""
Media Monitoring Application - Analysis Modules
"""

__version__ = '1.0.0'
__author__ = 'Media Monitoring Team'

# Import main modules for easier access
from .csv_handler import CSVHandler
from .sentiment_analyzer import SentimentAnalyzer
from .spokesperson_analyzer import SpokespersonAnalyzer
from .keyword_analyzer import KeywordAnalyzer
from .publication_analyzer import PublicationAnalyzer
from .journalist_analyzer import JournalistAnalyzer
from .visualizer import Visualizer
from .report_generator import ReportGenerator

__all__ = [
    'CSVHandler',
    'SentimentAnalyzer',
    'SpokespersonAnalyzer',
    'KeywordAnalyzer',
    'PublicationAnalyzer',
    'JournalistAnalyzer',
    'Visualizer',
    'ReportGenerator'
]
