"""
Keyword Analysis Module
Extracts and analyzes keywords from articles with frequency and sentiment analysis
"""
import pandas as pd
import numpy as np
from collections import Counter
from typing import List, Dict, Set
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KeywordAnalyzer:
    """Analyzes keywords and their frequency/sentiment in articles"""

    # Common stop words to exclude from keyword analysis
    STOP_WORDS = {
        'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i',
        'it', 'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at',
        'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she',
        'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their',
        'what', 'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which', 'go',
        'me', 'when', 'make', 'can', 'like', 'time', 'no', 'just', 'him', 'know',
        'take', 'people', 'into', 'year', 'your', 'good', 'some', 'could', 'them',
        'see', 'other', 'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over',
        'think', 'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work',
        'first', 'well', 'way', 'even', 'new', 'want', 'because', 'any', 'these',
        'give', 'day', 'most', 'us', 'is', 'was', 'are', 'been', 'has', 'had',
        'were', 'said', 'did', 'having', 'may', 'should', 'am', 'being', 'been'
    }

    def __init__(self, top_n: int = 50, min_word_length: int = 3):
        """
        Initialize keyword analyzer

        Args:
            top_n: Number of top keywords to extract
            min_word_length: Minimum length of words to consider
        """
        self.top_n = top_n
        self.min_word_length = min_word_length

    def extract_keywords(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract keywords from all articles

        Args:
            df: Input DataFrame with articles

        Returns:
            DataFrame with keyword statistics
        """
        logger.info("Extracting keywords from articles...")

        all_words = []
        word_sentiment_map = {}

        for _, row in df.iterrows():
            text = str(row.get('Combined_Text', ''))
            sentiment = row.get('Sentiment_Score', 0)

            # Extract words from text
            words = self._tokenize_text(text)

            for word in words:
                all_words.append(word)

                # Track sentiment for each word occurrence
                if word not in word_sentiment_map:
                    word_sentiment_map[word] = []
                word_sentiment_map[word].append(sentiment)

        # Count word frequencies
        word_counts = Counter(all_words)

        # Create keyword dataframe
        keywords_data = []

        for word, count in word_counts.most_common(self.top_n):
            avg_sentiment = np.mean(word_sentiment_map[word])
            sentiment_std = np.std(word_sentiment_map[word])

            keywords_data.append({
                'Keyword': word,
                'Frequency': count,
                'Avg_Sentiment': avg_sentiment,
                'Sentiment_Std': sentiment_std,
                'Sentiment_Impact': count * abs(avg_sentiment)  # Frequency weighted by sentiment
            })

        keywords_df = pd.DataFrame(keywords_data)

        logger.info(f"Extracted {len(keywords_df)} top keywords")

        return keywords_df

    def _tokenize_text(self, text: str) -> List[str]:
        """
        Tokenize text into words, filtering out stop words and short words

        Args:
            text: Input text

        Returns:
            List of cleaned words
        """
        if pd.isna(text):
            return []

        # Convert to lowercase
        text = text.lower()

        # Extract words (alphanumeric only)
        words = re.findall(r'\b[a-z][a-z0-9]*\b', text)

        # Filter words
        filtered_words = [
            word for word in words
            if len(word) >= self.min_word_length and word not in self.STOP_WORDS
        ]

        return filtered_words

    def get_keyword_trends(self, df: pd.DataFrame, keywords: List[str], period: str = 'M') -> pd.DataFrame:
        """
        Calculate keyword mention trends over time

        Args:
            df: DataFrame with articles
            keywords: List of keywords to track
            period: Time period ('D' for daily, 'W' for weekly, 'M' for monthly)

        Returns:
            DataFrame with keyword trends
        """
        df = df.copy()
        df = df.set_index('Date')

        trends_data = {}

        for keyword in keywords:
            # Count mentions of keyword in each time period
            df[f'mentions_{keyword}'] = df['Combined_Text'].apply(
                lambda x: self._count_keyword_occurrences(x, keyword)
            )

            keyword_trend = df.groupby(pd.Grouper(freq=period))[f'mentions_{keyword}'].sum()
            trends_data[keyword] = keyword_trend

        # Combine all keyword trends
        result_df = pd.DataFrame(trends_data)

        return result_df.reset_index()

    @staticmethod
    def _count_keyword_occurrences(text: str, keyword: str) -> int:
        """
        Count occurrences of a keyword in text

        Args:
            text: Input text
            keyword: Keyword to search for

        Returns:
            Count of occurrences
        """
        if pd.isna(text):
            return 0

        # Case-insensitive word boundary search
        pattern = r'\b' + re.escape(keyword) + r'\b'
        matches = re.findall(pattern, str(text), re.IGNORECASE)

        return len(matches)

    def get_keyword_sentiment_distribution(self, df: pd.DataFrame, keyword: str) -> Dict:
        """
        Get sentiment distribution for articles mentioning a specific keyword

        Args:
            df: DataFrame with articles and sentiment
            keyword: Keyword to analyze

        Returns:
            Dictionary with sentiment distribution
        """
        # Filter articles mentioning the keyword
        df['contains_keyword'] = df['Combined_Text'].apply(
            lambda x: self._count_keyword_occurrences(x, keyword) > 0
        )

        keyword_df = df[df['contains_keyword']]

        if len(keyword_df) == 0:
            return {
                'keyword': keyword,
                'total_mentions': 0,
                'articles_count': 0
            }

        sentiment_distribution = keyword_df['Sentiment_Category'].value_counts().to_dict()
        avg_sentiment = keyword_df['Sentiment_Score'].mean()

        return {
            'keyword': keyword,
            'total_mentions': keyword_df['Combined_Text'].apply(
                lambda x: self._count_keyword_occurrences(x, keyword)
            ).sum(),
            'articles_count': len(keyword_df),
            'avg_sentiment': avg_sentiment,
            'sentiment_distribution': sentiment_distribution
        }

    def get_keyword_cooccurrence(self, df: pd.DataFrame, top_keywords: List[str], top_n: int = 10) -> Dict:
        """
        Find keywords that frequently co-occur with specified keywords

        Args:
            df: DataFrame with articles
            top_keywords: List of keywords to analyze
            top_n: Number of top co-occurring keywords to return

        Returns:
            Dictionary mapping keywords to their top co-occurring keywords
        """
        cooccurrence_map = {}

        for target_keyword in top_keywords:
            # Filter articles containing the target keyword
            relevant_articles = df[df['Combined_Text'].apply(
                lambda x: self._count_keyword_occurrences(x, target_keyword) > 0
            )]

            if len(relevant_articles) == 0:
                cooccurrence_map[target_keyword] = []
                continue

            # Extract all words from these articles
            all_words = []
            for text in relevant_articles['Combined_Text']:
                words = self._tokenize_text(text)
                all_words.extend(words)

            # Count frequencies, excluding the target keyword
            word_counts = Counter(all_words)
            if target_keyword.lower() in word_counts:
                del word_counts[target_keyword.lower()]

            # Get top co-occurring keywords
            top_cooccurring = [
                {'keyword': word, 'frequency': count}
                for word, count in word_counts.most_common(top_n)
            ]

            cooccurrence_map[target_keyword] = top_cooccurring

        return cooccurrence_map

    def prepare_wordcloud_data(self, df: pd.DataFrame, max_words: int = 100) -> Dict[str, int]:
        """
        Prepare word frequency data for word cloud generation

        Args:
            df: DataFrame with articles
            max_words: Maximum number of words to include

        Returns:
            Dictionary mapping words to frequencies
        """
        all_words = []

        for text in df['Combined_Text']:
            words = self._tokenize_text(text)
            all_words.extend(words)

        # Count word frequencies
        word_counts = Counter(all_words)

        # Get top words
        top_words = dict(word_counts.most_common(max_words))

        return top_words
