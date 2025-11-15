"""
Journalist Analysis Module
Analyzes articles by journalist with engagement and sentiment metrics
"""
import pandas as pd
import numpy as np
from typing import Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JournalistAnalyzer:
    """Analyzes journalist engagement and coverage patterns"""

    def get_journalist_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate summary statistics for each journalist

        Args:
            df: DataFrame with articles and sentiment analysis

        Returns:
            DataFrame with journalist metrics
        """
        logger.info("Analyzing journalists...")

        # Filter out unknown authors
        df_filtered = df[df['Author'] != 'Unknown Author'].copy()

        journalist_stats = df_filtered.groupby('Author').agg({
            'Title': 'count',
            'Sentiment_Score': ['mean', 'std'],
            'Sentiment_Category': lambda x: x.value_counts().to_dict(),
            'Source': lambda x: x.value_counts().to_dict(),
            'Date': ['min', 'max']
        }).reset_index()

        # Flatten column names
        journalist_stats.columns = [
            'Author', 'Article_Count', 'Avg_Sentiment', 'Sentiment_Std',
            'Sentiment_Distribution', 'Publications', 'First_Article_Date', 'Last_Article_Date'
        ]

        # Calculate additional metrics
        journalist_stats['Publication_Count'] = journalist_stats['Publications'].apply(len)

        # Sort by article count
        journalist_stats = journalist_stats.sort_values('Article_Count', ascending=False)

        logger.info(f"Analyzed {len(journalist_stats)} journalists")

        return journalist_stats

    def get_journalist_trends(self, df: pd.DataFrame, author: str, period: str = 'M') -> pd.DataFrame:
        """
        Get coverage trends for a specific journalist

        Args:
            df: DataFrame with articles
            author: Journalist name
            period: Time period

        Returns:
            DataFrame with journalist's coverage trends
        """
        author_df = df[df['Author'] == author].copy()

        if len(author_df) == 0:
            return pd.DataFrame()

        author_df = author_df.set_index('Date')

        trends = author_df.groupby(pd.Grouper(freq=period)).agg({
            'Title': 'count',
            'Sentiment_Score': 'mean'
        }).reset_index()

        trends.columns = ['Date', 'Article_Count', 'Avg_Sentiment']

        return trends

    def get_top_journalists(self, df: pd.DataFrame, n: int = 10, metric: str = 'count') -> List[Dict]:
        """
        Get top journalists by specified metric

        Args:
            df: DataFrame with articles
            n: Number of top journalists to return
            metric: Metric to rank by ('count', 'positive_sentiment', 'engagement')

        Returns:
            List of dictionaries with journalist details
        """
        journalist_stats = self.get_journalist_summary(df)

        if metric == 'count':
            top_journalists = journalist_stats.nlargest(n, 'Article_Count')
        elif metric == 'positive_sentiment':
            top_journalists = journalist_stats.nlargest(n, 'Avg_Sentiment')
        elif metric == 'engagement':
            # Engagement = number of articles * number of publications
            journalist_stats['Engagement_Score'] = (
                journalist_stats['Article_Count'] * journalist_stats['Publication_Count']
            )
            top_journalists = journalist_stats.nlargest(n, 'Engagement_Score')
        else:
            top_journalists = journalist_stats.head(n)

        result = []
        for _, row in top_journalists.iterrows():
            result.append({
                'author': row['Author'],
                'article_count': int(row['Article_Count']),
                'avg_sentiment': float(row['Avg_Sentiment']),
                'publication_count': int(row['Publication_Count']),
                'sentiment_distribution': row['Sentiment_Distribution'],
                'publications': row['Publications']
            })

        return result

    def get_journalist_details(self, df: pd.DataFrame, author: str) -> Dict:
        """
        Get detailed metrics for a specific journalist

        Args:
            df: DataFrame with articles
            author: Journalist name

        Returns:
            Dictionary with detailed journalist metrics
        """
        author_df = df[df['Author'] == author]

        if len(author_df) == 0:
            return {'author': author, 'no_articles': True}

        sentiment_dist = author_df['Sentiment_Category'].value_counts().to_dict()

        # Get publication breakdown
        publications = author_df['Source'].value_counts().to_dict()

        # Get recent articles
        recent_articles = author_df.nlargest(5, 'Date')[
            ['Date', 'Title', 'Source', 'Sentiment_Score', 'Sentiment_Category']
        ].to_dict('records')

        for article in recent_articles:
            article['Date'] = article['Date'].strftime('%Y-%m-%d')

        # Get most positive and negative articles
        most_positive = author_df.nlargest(1, 'Sentiment_Score')[
            ['Title', 'Date', 'Source', 'Sentiment_Score']
        ].to_dict('records')

        most_negative = author_df.nsmallest(1, 'Sentiment_Score')[
            ['Title', 'Date', 'Source', 'Sentiment_Score']
        ].to_dict('records')

        if most_positive:
            most_positive[0]['Date'] = most_positive[0]['Date'].strftime('%Y-%m-%d')
        if most_negative:
            most_negative[0]['Date'] = most_negative[0]['Date'].strftime('%Y-%m-%d')

        details = {
            'author': author,
            'total_articles': len(author_df),
            'avg_sentiment': float(author_df['Sentiment_Score'].mean()),
            'sentiment_std': float(author_df['Sentiment_Score'].std()),
            'avg_subjectivity': float(author_df['Sentiment_Subjectivity'].mean()),
            'sentiment_distribution': sentiment_dist,
            'publications': publications,
            'publication_count': len(publications),
            'date_range': {
                'start': author_df['Date'].min().strftime('%Y-%m-%d'),
                'end': author_df['Date'].max().strftime('%Y-%m-%d')
            },
            'recent_articles': recent_articles,
            'most_positive_article': most_positive[0] if most_positive else None,
            'most_negative_article': most_negative[0] if most_negative else None
        }

        return details

    def get_journalist_client_sentiment(self, df: pd.DataFrame, client_name: str = 'Client') -> pd.DataFrame:
        """
        Analyze journalist sentiment specifically towards the client

        Args:
            df: DataFrame with articles and client mentions
            client_name: Name of the client

        Returns:
            DataFrame with journalist-client sentiment metrics
        """
        # Filter articles that mention the client
        if 'Client_Mentioned' in df.columns:
            client_df = df[df['Client_Mentioned'] == True].copy()
        else:
            return pd.DataFrame()

        if len(client_df) == 0:
            return pd.DataFrame()

        # Filter out unknown authors
        client_df = client_df[client_df['Author'] != 'Unknown Author']

        journalist_client_stats = client_df.groupby('Author').agg({
            'Title': 'count',
            'Sentiment_Score': 'mean',
            'Sentiment_Category': lambda x: x.value_counts().to_dict()
        }).reset_index()

        journalist_client_stats.columns = [
            'Author', 'Client_Mentions', 'Avg_Client_Sentiment', 'Sentiment_Distribution'
        ]

        # Sort by number of mentions
        journalist_client_stats = journalist_client_stats.sort_values('Client_Mentions', ascending=False)

        return journalist_client_stats

    def get_journalist_topics(self, df: pd.DataFrame, author: str, top_n: int = 10) -> List[str]:
        """
        Identify trending topics covered by a journalist

        Args:
            df: DataFrame with articles
            author: Journalist name
            top_n: Number of top topics to return

        Returns:
            List of top keywords/topics
        """
        from .keyword_analyzer import KeywordAnalyzer

        author_df = df[df['Author'] == author]

        if len(author_df) == 0:
            return []

        # Use keyword analyzer to extract topics
        keyword_analyzer = KeywordAnalyzer(top_n=top_n)
        keywords_df = keyword_analyzer.extract_keywords(author_df)

        if len(keywords_df) > 0:
            return keywords_df['Keyword'].tolist()
        else:
            return []

    def get_journalist_comparison(self, df: pd.DataFrame, authors: List[str]) -> pd.DataFrame:
        """
        Compare multiple journalists across various metrics

        Args:
            df: DataFrame with articles
            authors: List of journalist names to compare

        Returns:
            DataFrame comparing journalists
        """
        comparison_data = []

        for author in authors:
            author_df = df[df['Author'] == author]

            if len(author_df) == 0:
                continue

            sentiment_dist = author_df['Sentiment_Category'].value_counts().to_dict()
            publications = author_df['Source'].nunique()

            comparison_data.append({
                'Author': author,
                'Total_Articles': len(author_df),
                'Publications': publications,
                'Avg_Sentiment': author_df['Sentiment_Score'].mean(),
                'Positive_Articles': sentiment_dist.get('Positive', 0),
                'Negative_Articles': sentiment_dist.get('Negative', 0),
                'Neutral_Articles': sentiment_dist.get('Neutral', 0)
            })

        comparison_df = pd.DataFrame(comparison_data)
        comparison_df = comparison_df.sort_values('Total_Articles', ascending=False)

        return comparison_df
