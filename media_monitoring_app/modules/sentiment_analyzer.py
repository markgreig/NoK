"""
Sentiment Analysis Module
Analyzes sentiment of articles using TextBlob and provides scoring
"""
import pandas as pd
import numpy as np
from textblob import TextBlob
import logging
from typing import Dict, List
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Performs sentiment analysis on news articles"""

    def __init__(self, client_name: str = 'Client', threshold: float = 0.1):
        """
        Initialize sentiment analyzer

        Args:
            client_name: Name of the client to analyze sentiment for
            threshold: Threshold for neutral sentiment classification
        """
        self.client_name = client_name
        self.threshold = threshold

    def analyze_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Perform sentiment analysis on entire DataFrame

        Args:
            df: Input DataFrame with articles

        Returns:
            DataFrame with sentiment scores and categories
        """
        logger.info("Starting sentiment analysis...")

        df = df.copy()

        # Combine title and content for analysis
        df['Combined_Text'] = df['Title'] + ' ' + df['Content']

        # Calculate sentiment scores
        df['Sentiment_Score'] = df['Combined_Text'].apply(self._get_sentiment_score)
        df['Sentiment_Subjectivity'] = df['Combined_Text'].apply(self._get_subjectivity)

        # Categorize sentiment
        df['Sentiment_Category'] = df['Sentiment_Score'].apply(self._categorize_sentiment)

        # Client-specific sentiment (if mentioned)
        df['Client_Mentioned'] = df['Combined_Text'].apply(
            lambda x: self._is_client_mentioned(x, self.client_name)
        )
        df['Client_Sentiment'] = df.apply(
            lambda row: row['Sentiment_Score'] if row['Client_Mentioned'] else None,
            axis=1
        )

        logger.info(f"Sentiment analysis completed for {len(df)} articles")

        return df

    @staticmethod
    def _get_sentiment_score(text: str) -> float:
        """
        Calculate sentiment polarity score (-1 to 1)

        Args:
            text: Input text

        Returns:
            Sentiment polarity score
        """
        try:
            if pd.isna(text) or text.strip() == '':
                return 0.0
            blob = TextBlob(str(text))
            return blob.sentiment.polarity
        except Exception as e:
            logger.warning(f"Error calculating sentiment: {e}")
            return 0.0

    @staticmethod
    def _get_subjectivity(text: str) -> float:
        """
        Calculate subjectivity score (0 to 1)

        Args:
            text: Input text

        Returns:
            Subjectivity score
        """
        try:
            if pd.isna(text) or text.strip() == '':
                return 0.0
            blob = TextBlob(str(text))
            return blob.sentiment.subjectivity
        except Exception as e:
            logger.warning(f"Error calculating subjectivity: {e}")
            return 0.0

    def _categorize_sentiment(self, score: float) -> str:
        """
        Categorize sentiment score into positive, negative, or neutral

        Args:
            score: Sentiment score

        Returns:
            Sentiment category
        """
        if score > self.threshold:
            return 'Positive'
        elif score < -self.threshold:
            return 'Negative'
        else:
            return 'Neutral'

    @staticmethod
    def _is_client_mentioned(text: str, client_name: str) -> bool:
        """
        Check if client is mentioned in the text

        Args:
            text: Input text
            client_name: Name of the client

        Returns:
            True if client is mentioned
        """
        if pd.isna(text) or pd.isna(client_name):
            return False

        # Case-insensitive search with word boundaries
        pattern = r'\b' + re.escape(client_name) + r'\b'
        return bool(re.search(pattern, str(text), re.IGNORECASE))

    def get_sentiment_summary(self, df: pd.DataFrame) -> Dict:
        """
        Generate summary statistics for sentiment analysis

        Args:
            df: DataFrame with sentiment analysis results

        Returns:
            Dictionary with summary statistics
        """
        total_articles = len(df)

        # Overall sentiment distribution
        sentiment_counts = df['Sentiment_Category'].value_counts().to_dict()

        # Client-specific metrics
        client_articles = df[df['Client_Mentioned'] == True]
        client_count = len(client_articles)

        client_sentiment_counts = {}
        avg_client_sentiment = 0.0

        if client_count > 0:
            client_sentiment_counts = client_articles['Sentiment_Category'].value_counts().to_dict()
            avg_client_sentiment = client_articles['Sentiment_Score'].mean()

        # Calculate percentages
        sentiment_percentages = {
            'Positive': (sentiment_counts.get('Positive', 0) / total_articles * 100) if total_articles > 0 else 0,
            'Negative': (sentiment_counts.get('Negative', 0) / total_articles * 100) if total_articles > 0 else 0,
            'Neutral': (sentiment_counts.get('Neutral', 0) / total_articles * 100) if total_articles > 0 else 0
        }

        summary = {
            'total_articles': total_articles,
            'sentiment_counts': sentiment_counts,
            'sentiment_percentages': sentiment_percentages,
            'avg_sentiment_score': df['Sentiment_Score'].mean(),
            'avg_subjectivity': df['Sentiment_Subjectivity'].mean(),
            'client_mentioned_count': client_count,
            'client_sentiment_counts': client_sentiment_counts,
            'avg_client_sentiment': avg_client_sentiment,
            'most_positive_article': self._get_extreme_article(df, 'max'),
            'most_negative_article': self._get_extreme_article(df, 'min')
        }

        return summary

    @staticmethod
    def _get_extreme_article(df: pd.DataFrame, mode: str) -> Dict:
        """
        Get the most positive or negative article

        Args:
            df: DataFrame with sentiment scores
            mode: 'max' for most positive, 'min' for most negative

        Returns:
            Dictionary with article details
        """
        if len(df) == 0:
            return {}

        if mode == 'max':
            idx = df['Sentiment_Score'].idxmax()
        else:
            idx = df['Sentiment_Score'].idxmin()

        article = df.loc[idx]

        return {
            'title': article['Title'],
            'date': article['Date'].strftime('%Y-%m-%d'),
            'source': article['Source'],
            'sentiment_score': article['Sentiment_Score']
        }

    def get_sentiment_over_time(self, df: pd.DataFrame, period: str = 'M') -> pd.DataFrame:
        """
        Calculate sentiment trends over time

        Args:
            df: DataFrame with sentiment analysis
            period: Time period ('D' for daily, 'W' for weekly, 'M' for monthly)

        Returns:
            DataFrame with sentiment trends
        """
        df = df.copy()
        df = df.set_index('Date')

        # Group by time period
        sentiment_trends = df.groupby(pd.Grouper(freq=period)).agg({
            'Sentiment_Score': 'mean',
            'Title': 'count'
        }).rename(columns={'Title': 'Article_Count'})

        # Calculate sentiment distribution by period
        sentiment_by_category = df.groupby([pd.Grouper(freq=period), 'Sentiment_Category']).size().unstack(fill_value=0)

        # Combine the dataframes
        result = sentiment_trends.join(sentiment_by_category)

        return result.reset_index()

    def get_sentiment_by_source(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate sentiment statistics by source

        Args:
            df: DataFrame with sentiment analysis

        Returns:
            DataFrame with sentiment by source
        """
        source_sentiment = df.groupby('Source').agg({
            'Sentiment_Score': ['mean', 'count'],
            'Sentiment_Category': lambda x: x.value_counts().to_dict()
        }).reset_index()

        source_sentiment.columns = ['Source', 'Avg_Sentiment', 'Article_Count', 'Sentiment_Distribution']

        # Sort by article count
        source_sentiment = source_sentiment.sort_values('Article_Count', ascending=False)

        return source_sentiment
