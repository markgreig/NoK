"""
Spokesperson Analysis Module
Analyzes mentions of spokespersons in articles and their associated sentiment
"""
import pandas as pd
import numpy as np
import re
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SpokespersonAnalyzer:
    """Analyzes spokesperson mentions and visibility"""

    def __init__(self, spokespersons: List[str]):
        """
        Initialize spokesperson analyzer

        Args:
            spokespersons: List of spokesperson names to track
        """
        self.spokespersons = spokespersons if spokespersons else []

    def analyze_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze spokesperson mentions in the DataFrame

        Args:
            df: Input DataFrame with articles and sentiment analysis

        Returns:
            DataFrame with spokesperson mention flags
        """
        logger.info("Starting spokesperson analysis...")

        df = df.copy()

        # Add columns for each spokesperson
        for spokesperson in self.spokespersons:
            column_name = f'Mentions_{self._sanitize_name(spokesperson)}'
            df[column_name] = df['Combined_Text'].apply(
                lambda x: self._count_mentions(x, spokesperson)
            )

        # Add flag for any spokesperson mention
        spokesperson_columns = [f'Mentions_{self._sanitize_name(sp)}' for sp in self.spokespersons]
        df['Any_Spokesperson_Mentioned'] = df[spokesperson_columns].sum(axis=1) > 0

        logger.info(f"Spokesperson analysis completed for {len(self.spokespersons)} spokespersons")

        return df

    @staticmethod
    def _sanitize_name(name: str) -> str:
        """
        Sanitize spokesperson name for use as column name

        Args:
            name: Spokesperson name

        Returns:
            Sanitized name
        """
        # Replace spaces and special characters with underscores
        return re.sub(r'[^a-zA-Z0-9]', '_', name)

    @staticmethod
    def _count_mentions(text: str, spokesperson: str) -> int:
        """
        Count mentions of spokesperson in text

        Args:
            text: Input text
            spokesperson: Spokesperson name

        Returns:
            Number of mentions
        """
        if pd.isna(text) or pd.isna(spokesperson):
            return 0

        # Case-insensitive search with word boundaries
        pattern = r'\b' + re.escape(spokesperson) + r'\b'
        matches = re.findall(pattern, str(text), re.IGNORECASE)

        return len(matches)

    def get_spokesperson_summary(self, df: pd.DataFrame) -> List[Dict]:
        """
        Generate summary statistics for each spokesperson

        Args:
            df: DataFrame with spokesperson analysis

        Returns:
            List of dictionaries with spokesperson metrics
        """
        summary_list = []

        for spokesperson in self.spokespersons:
            column_name = f'Mentions_{self._sanitize_name(spokesperson)}'

            # Filter articles mentioning this spokesperson
            mentioned_df = df[df[column_name] > 0]

            total_mentions = df[column_name].sum()
            articles_mentioned = len(mentioned_df)

            # Calculate sentiment metrics
            avg_sentiment = 0.0
            sentiment_distribution = {}

            if articles_mentioned > 0:
                avg_sentiment = mentioned_df['Sentiment_Score'].mean()
                sentiment_distribution = mentioned_df['Sentiment_Category'].value_counts().to_dict()

            # Get top sources mentioning this spokesperson
            top_sources = []
            if articles_mentioned > 0:
                source_counts = mentioned_df['Source'].value_counts().head(5)
                top_sources = [{'source': source, 'count': count}
                             for source, count in source_counts.items()]

            # Get recent articles mentioning spokesperson
            recent_articles = []
            if articles_mentioned > 0:
                recent = mentioned_df.nlargest(5, 'Date')[['Date', 'Title', 'Source', 'Sentiment_Score']]
                recent_articles = recent.to_dict('records')
                for article in recent_articles:
                    article['Date'] = article['Date'].strftime('%Y-%m-%d')

            summary = {
                'spokesperson': spokesperson,
                'total_mentions': int(total_mentions),
                'articles_mentioned': articles_mentioned,
                'avg_sentiment': float(avg_sentiment),
                'sentiment_distribution': sentiment_distribution,
                'visibility_percentage': (articles_mentioned / len(df) * 100) if len(df) > 0 else 0,
                'top_sources': top_sources,
                'recent_articles': recent_articles
            }

            summary_list.append(summary)

        # Sort by total mentions (descending)
        summary_list.sort(key=lambda x: x['total_mentions'], reverse=True)

        return summary_list

    def get_spokesperson_trends(self, df: pd.DataFrame, period: str = 'M') -> pd.DataFrame:
        """
        Calculate spokesperson mention trends over time

        Args:
            df: DataFrame with spokesperson analysis
            period: Time period ('D' for daily, 'W' for weekly, 'M' for monthly)

        Returns:
            DataFrame with spokesperson trends
        """
        df = df.copy()
        df = df.set_index('Date')

        trends_data = {}

        for spokesperson in self.spokespersons:
            column_name = f'Mentions_{self._sanitize_name(spokesperson)}'

            # Group by time period and sum mentions
            spokesperson_trend = df.groupby(pd.Grouper(freq=period))[column_name].agg([
                ('mentions', 'sum'),
                ('articles', lambda x: (x > 0).sum())
            ])

            trends_data[spokesperson] = spokesperson_trend

        # Combine all spokesperson trends
        result = pd.concat(trends_data, axis=1)

        return result.reset_index()

    def get_spokesperson_comparison(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compare spokespersons across various metrics

        Args:
            df: DataFrame with spokesperson analysis

        Returns:
            DataFrame comparing spokespersons
        """
        comparison_data = []

        for spokesperson in self.spokespersons:
            column_name = f'Mentions_{self._sanitize_name(spokesperson)}'

            mentioned_df = df[df[column_name] > 0]

            comparison_data.append({
                'Spokesperson': spokesperson,
                'Total_Mentions': df[column_name].sum(),
                'Articles': len(mentioned_df),
                'Avg_Sentiment': mentioned_df['Sentiment_Score'].mean() if len(mentioned_df) > 0 else 0,
                'Positive_Articles': len(mentioned_df[mentioned_df['Sentiment_Category'] == 'Positive']),
                'Negative_Articles': len(mentioned_df[mentioned_df['Sentiment_Category'] == 'Negative']),
                'Neutral_Articles': len(mentioned_df[mentioned_df['Sentiment_Category'] == 'Neutral'])
            })

        comparison_df = pd.DataFrame(comparison_data)
        comparison_df = comparison_df.sort_values('Total_Mentions', ascending=False)

        return comparison_df

    def get_spokesperson_sentiment_breakdown(self, df: pd.DataFrame, spokesperson: str) -> Dict:
        """
        Get detailed sentiment breakdown for a specific spokesperson

        Args:
            df: DataFrame with spokesperson analysis
            spokesperson: Name of the spokesperson

        Returns:
            Dictionary with detailed sentiment metrics
        """
        column_name = f'Mentions_{self._sanitize_name(spokesperson)}'

        if column_name not in df.columns:
            return {}

        mentioned_df = df[df[column_name] > 0]

        if len(mentioned_df) == 0:
            return {
                'spokesperson': spokesperson,
                'no_mentions': True
            }

        # Sentiment score distribution
        sentiment_stats = {
            'mean': mentioned_df['Sentiment_Score'].mean(),
            'median': mentioned_df['Sentiment_Score'].median(),
            'std': mentioned_df['Sentiment_Score'].std(),
            'min': mentioned_df['Sentiment_Score'].min(),
            'max': mentioned_df['Sentiment_Score'].max()
        }

        # Get most positive and negative articles
        most_positive = mentioned_df.nlargest(1, 'Sentiment_Score')[['Title', 'Date', 'Source', 'Sentiment_Score']].to_dict('records')
        most_negative = mentioned_df.nsmallest(1, 'Sentiment_Score')[['Title', 'Date', 'Source', 'Sentiment_Score']].to_dict('records')

        # Format dates
        if most_positive:
            most_positive[0]['Date'] = most_positive[0]['Date'].strftime('%Y-%m-%d')
        if most_negative:
            most_negative[0]['Date'] = most_negative[0]['Date'].strftime('%Y-%m-%d')

        breakdown = {
            'spokesperson': spokesperson,
            'sentiment_stats': sentiment_stats,
            'most_positive_article': most_positive[0] if most_positive else None,
            'most_negative_article': most_negative[0] if most_negative else None,
            'sentiment_distribution': mentioned_df['Sentiment_Category'].value_counts().to_dict()
        }

        return breakdown
