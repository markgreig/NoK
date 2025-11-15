"""
Publication Analysis Module
Analyzes coverage by publication sources with metrics and trends
"""
import pandas as pd
import numpy as np
from typing import Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PublicationAnalyzer:
    """Analyzes news coverage by publication source"""

    def get_publication_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate summary statistics for each publication

        Args:
            df: DataFrame with articles and sentiment analysis

        Returns:
            DataFrame with publication metrics
        """
        logger.info("Analyzing publications...")

        publication_stats = df.groupby('Source').agg({
            'Title': 'count',
            'Sentiment_Score': ['mean', 'std'],
            'Sentiment_Category': lambda x: x.value_counts().to_dict(),
            'Date': ['min', 'max']
        }).reset_index()

        # Flatten column names
        publication_stats.columns = [
            'Source', 'Article_Count', 'Avg_Sentiment', 'Sentiment_Std',
            'Sentiment_Distribution', 'First_Article_Date', 'Last_Article_Date'
        ]

        # Calculate additional metrics
        total_articles = len(df)
        publication_stats['Coverage_Percentage'] = (
            publication_stats['Article_Count'] / total_articles * 100
        )

        # Count positive, negative, neutral articles
        for _, row in publication_stats.iterrows():
            dist = row['Sentiment_Distribution']
            row['Positive_Count'] = dist.get('Positive', 0)
            row['Negative_Count'] = dist.get('Negative', 0)
            row['Neutral_Count'] = dist.get('Neutral', 0)

        # Sort by article count
        publication_stats = publication_stats.sort_values('Article_Count', ascending=False)

        logger.info(f"Analyzed {len(publication_stats)} publications")

        return publication_stats

    def get_publication_trends(self, df: pd.DataFrame, period: str = 'M') -> pd.DataFrame:
        """
        Calculate publication coverage trends over time

        Args:
            df: DataFrame with articles
            period: Time period ('D' for daily, 'W' for weekly, 'M' for monthly)

        Returns:
            DataFrame with publication trends
        """
        df = df.copy()
        df = df.set_index('Date')

        # Group by time period and source
        trends = df.groupby([pd.Grouper(freq=period), 'Source']).agg({
            'Title': 'count',
            'Sentiment_Score': 'mean'
        }).reset_index()

        trends.columns = ['Date', 'Source', 'Article_Count', 'Avg_Sentiment']

        return trends

    def get_publication_sentiment_trends(self, df: pd.DataFrame, source: str, period: str = 'M') -> pd.DataFrame:
        """
        Get sentiment trends for a specific publication

        Args:
            df: DataFrame with articles
            source: Publication source name
            period: Time period

        Returns:
            DataFrame with sentiment trends for the publication
        """
        source_df = df[df['Source'] == source].copy()

        if len(source_df) == 0:
            return pd.DataFrame()

        source_df = source_df.set_index('Date')

        trends = source_df.groupby(pd.Grouper(freq=period)).agg({
            'Sentiment_Score': 'mean',
            'Title': 'count'
        }).reset_index()

        trends.columns = ['Date', 'Avg_Sentiment', 'Article_Count']

        return trends

    def get_top_publications(self, df: pd.DataFrame, n: int = 10, metric: str = 'count') -> List[Dict]:
        """
        Get top publications by specified metric

        Args:
            df: DataFrame with articles
            n: Number of top publications to return
            metric: Metric to rank by ('count', 'positive_sentiment', 'negative_sentiment')

        Returns:
            List of dictionaries with publication details
        """
        publication_stats = self.get_publication_summary(df)

        if metric == 'count':
            top_pubs = publication_stats.nlargest(n, 'Article_Count')
        elif metric == 'positive_sentiment':
            top_pubs = publication_stats.nlargest(n, 'Avg_Sentiment')
        elif metric == 'negative_sentiment':
            top_pubs = publication_stats.nsmallest(n, 'Avg_Sentiment')
        else:
            top_pubs = publication_stats.head(n)

        result = []
        for _, row in top_pubs.iterrows():
            result.append({
                'source': row['Source'],
                'article_count': int(row['Article_Count']),
                'avg_sentiment': float(row['Avg_Sentiment']),
                'coverage_percentage': float(row['Coverage_Percentage']),
                'sentiment_distribution': row['Sentiment_Distribution']
            })

        return result

    def get_publication_comparison(self, df: pd.DataFrame, sources: List[str]) -> pd.DataFrame:
        """
        Compare multiple publications across various metrics

        Args:
            df: DataFrame with articles
            sources: List of publication sources to compare

        Returns:
            DataFrame comparing publications
        """
        comparison_data = []

        for source in sources:
            source_df = df[df['Source'] == source]

            if len(source_df) == 0:
                continue

            sentiment_dist = source_df['Sentiment_Category'].value_counts().to_dict()

            comparison_data.append({
                'Source': source,
                'Total_Articles': len(source_df),
                'Avg_Sentiment': source_df['Sentiment_Score'].mean(),
                'Positive_Articles': sentiment_dist.get('Positive', 0),
                'Negative_Articles': sentiment_dist.get('Negative', 0),
                'Neutral_Articles': sentiment_dist.get('Neutral', 0),
                'Avg_Subjectivity': source_df['Sentiment_Subjectivity'].mean()
            })

        comparison_df = pd.DataFrame(comparison_data)

        return comparison_df

    def get_publication_details(self, df: pd.DataFrame, source: str) -> Dict:
        """
        Get detailed metrics for a specific publication

        Args:
            df: DataFrame with articles
            source: Publication source name

        Returns:
            Dictionary with detailed publication metrics
        """
        source_df = df[df['Source'] == source]

        if len(source_df) == 0:
            return {'source': source, 'no_articles': True}

        sentiment_dist = source_df['Sentiment_Category'].value_counts().to_dict()

        # Get most recent articles
        recent_articles = source_df.nlargest(5, 'Date')[
            ['Date', 'Title', 'Sentiment_Score', 'Sentiment_Category']
        ].to_dict('records')

        for article in recent_articles:
            article['Date'] = article['Date'].strftime('%Y-%m-%d')

        # Get most positive and negative articles
        most_positive = source_df.nlargest(1, 'Sentiment_Score')[
            ['Title', 'Date', 'Sentiment_Score']
        ].to_dict('records')

        most_negative = source_df.nsmallest(1, 'Sentiment_Score')[
            ['Title', 'Date', 'Sentiment_Score']
        ].to_dict('records')

        if most_positive:
            most_positive[0]['Date'] = most_positive[0]['Date'].strftime('%Y-%m-%d')
        if most_negative:
            most_negative[0]['Date'] = most_negative[0]['Date'].strftime('%Y-%m-%d')

        # Get authors from this publication
        top_authors = source_df['Author'].value_counts().head(5).to_dict()

        details = {
            'source': source,
            'total_articles': len(source_df),
            'avg_sentiment': float(source_df['Sentiment_Score'].mean()),
            'sentiment_std': float(source_df['Sentiment_Score'].std()),
            'avg_subjectivity': float(source_df['Sentiment_Subjectivity'].mean()),
            'sentiment_distribution': sentiment_dist,
            'date_range': {
                'start': source_df['Date'].min().strftime('%Y-%m-%d'),
                'end': source_df['Date'].max().strftime('%Y-%m-%d')
            },
            'recent_articles': recent_articles,
            'most_positive_article': most_positive[0] if most_positive else None,
            'most_negative_article': most_negative[0] if most_negative else None,
            'top_authors': top_authors
        }

        return details
