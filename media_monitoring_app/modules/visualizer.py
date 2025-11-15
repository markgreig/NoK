"""
Visualization Module
Generates charts, graphs, and word clouds for analysis results
"""
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import pandas as pd
import numpy as np
from typing import Dict, List
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Visualizer:
    """Generates visualizations for media monitoring analysis"""

    def __init__(self, output_dir: str, dpi: int = 100, figsize: tuple = (12, 6)):
        """
        Initialize visualizer

        Args:
            output_dir: Directory to save visualization files
            dpi: DPI for saved images
            figsize: Default figure size
        """
        self.output_dir = output_dir
        self.dpi = dpi
        self.figsize = figsize

        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = figsize
        plt.rcParams['font.size'] = 10

    def create_sentiment_distribution_chart(self, sentiment_counts: Dict, filename: str = 'sentiment_distribution.png') -> str:
        """
        Create pie chart for sentiment distribution

        Args:
            sentiment_counts: Dictionary with sentiment category counts
            filename: Output filename

        Returns:
            Path to saved chart
        """
        fig, ax = plt.subplots(figsize=(8, 8))

        colors = ['#2ecc71', '#e74c3c', '#95a5a6']  # Green, Red, Gray
        labels = list(sentiment_counts.keys())
        sizes = list(sentiment_counts.values())

        ax.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title('Sentiment Distribution', fontsize=16, fontweight='bold')

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created sentiment distribution chart: {output_path}")
        return output_path

    def create_sentiment_trend_chart(self, trend_df: pd.DataFrame, filename: str = 'sentiment_trend.png') -> str:
        """
        Create line chart for sentiment trends over time

        Args:
            trend_df: DataFrame with Date and Sentiment_Score columns
            filename: Output filename

        Returns:
            Path to saved chart
        """
        fig, ax1 = plt.subplots(figsize=self.figsize)

        # Plot sentiment score
        ax1.plot(trend_df['Date'], trend_df['Sentiment_Score'],
                color='#3498db', linewidth=2, marker='o', label='Avg Sentiment')
        ax1.set_xlabel('Date', fontsize=12)
        ax1.set_ylabel('Average Sentiment Score', fontsize=12, color='#3498db')
        ax1.tick_params(axis='y', labelcolor='#3498db')
        ax1.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax1.grid(True, alpha=0.3)

        # Plot article count on secondary axis
        if 'Article_Count' in trend_df.columns:
            ax2 = ax1.twinx()
            ax2.bar(trend_df['Date'], trend_df['Article_Count'],
                   alpha=0.3, color='#95a5a6', label='Article Count')
            ax2.set_ylabel('Number of Articles', fontsize=12, color='#95a5a6')
            ax2.tick_params(axis='y', labelcolor='#95a5a6')

        plt.title('Sentiment Trend Over Time', fontsize=16, fontweight='bold')
        plt.xticks(rotation=45, ha='right')

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created sentiment trend chart: {output_path}")
        return output_path

    def create_publication_chart(self, publication_df: pd.DataFrame, top_n: int = 10,
                                filename: str = 'top_publications.png') -> str:
        """
        Create bar chart for top publications

        Args:
            publication_df: DataFrame with publication statistics
            top_n: Number of top publications to show
            filename: Output filename

        Returns:
            Path to saved chart
        """
        top_pubs = publication_df.head(top_n)

        fig, ax = plt.subplots(figsize=self.figsize)

        # Create horizontal bar chart
        bars = ax.barh(top_pubs['Source'], top_pubs['Article_Count'])

        # Color bars by sentiment
        colors = top_pubs['Avg_Sentiment'].apply(
            lambda x: '#2ecc71' if x > 0.1 else '#e74c3c' if x < -0.1 else '#95a5a6'
        )
        for bar, color in zip(bars, colors):
            bar.set_color(color)

        ax.set_xlabel('Number of Articles', fontsize=12)
        ax.set_ylabel('Publication', fontsize=12)
        ax.set_title(f'Top {top_n} Publications by Coverage', fontsize=16, fontweight='bold')
        ax.invert_yaxis()

        # Add value labels
        for i, v in enumerate(top_pubs['Article_Count']):
            ax.text(v + 0.5, i, str(int(v)), va='center')

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created publication chart: {output_path}")
        return output_path

    def create_keyword_chart(self, keywords_df: pd.DataFrame, top_n: int = 20,
                           filename: str = 'top_keywords.png') -> str:
        """
        Create bar chart for top keywords

        Args:
            keywords_df: DataFrame with keyword statistics
            top_n: Number of top keywords to show
            filename: Output filename

        Returns:
            Path to saved chart
        """
        top_keywords = keywords_df.head(top_n)

        fig, ax = plt.subplots(figsize=self.figsize)

        # Create horizontal bar chart
        bars = ax.barh(top_keywords['Keyword'], top_keywords['Frequency'])

        # Color bars by sentiment
        colors = top_keywords['Avg_Sentiment'].apply(
            lambda x: '#2ecc71' if x > 0.1 else '#e74c3c' if x < -0.1 else '#95a5a6'
        )
        for bar, color in zip(bars, colors):
            bar.set_color(color)

        ax.set_xlabel('Frequency', fontsize=12)
        ax.set_ylabel('Keyword', fontsize=12)
        ax.set_title(f'Top {top_n} Keywords', fontsize=16, fontweight='bold')
        ax.invert_yaxis()

        # Add value labels
        for i, v in enumerate(top_keywords['Frequency']):
            ax.text(v + 0.5, i, str(int(v)), va='center')

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created keyword chart: {output_path}")
        return output_path

    def create_wordcloud(self, word_freq: Dict[str, int], filename: str = 'wordcloud.png',
                        width: int = 1200, height: int = 600) -> str:
        """
        Create word cloud visualization

        Args:
            word_freq: Dictionary mapping words to frequencies
            filename: Output filename
            width: Word cloud width
            height: Word cloud height

        Returns:
            Path to saved word cloud
        """
        if not word_freq:
            logger.warning("No words provided for word cloud generation")
            return None

        wordcloud = WordCloud(
            width=width,
            height=height,
            background_color='white',
            colormap='viridis',
            relative_scaling=0.5,
            min_font_size=10
        ).generate_from_frequencies(word_freq)

        fig, ax = plt.subplots(figsize=(width/100, height/100))
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        ax.set_title('Keyword Word Cloud', fontsize=20, fontweight='bold', pad=20)

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created word cloud: {output_path}")
        return output_path

    def create_spokesperson_chart(self, spokesperson_summary: List[Dict], top_n: int = 10,
                                 filename: str = 'spokesperson_visibility.png') -> str:
        """
        Create chart for spokesperson visibility

        Args:
            spokesperson_summary: List of spokesperson statistics
            top_n: Number of spokespersons to show
            filename: Output filename

        Returns:
            Path to saved chart
        """
        if not spokesperson_summary:
            logger.warning("No spokesperson data provided")
            return None

        # Convert to DataFrame
        df = pd.DataFrame(spokesperson_summary).head(top_n)

        fig, ax = plt.subplots(figsize=self.figsize)

        # Create grouped bar chart
        x = np.arange(len(df))
        width = 0.35

        bars1 = ax.bar(x - width/2, df['total_mentions'], width, label='Total Mentions', color='#3498db')
        bars2 = ax.bar(x + width/2, df['articles_mentioned'], width, label='Articles', color='#2ecc71')

        ax.set_xlabel('Spokesperson', fontsize=12)
        ax.set_ylabel('Count', fontsize=12)
        ax.set_title(f'Top {top_n} Spokespersons by Visibility', fontsize=16, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(df['spokesperson'], rotation=45, ha='right')
        ax.legend()

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created spokesperson chart: {output_path}")
        return output_path

    def create_journalist_chart(self, journalist_df: pd.DataFrame, top_n: int = 10,
                              filename: str = 'top_journalists.png') -> str:
        """
        Create chart for top journalists

        Args:
            journalist_df: DataFrame with journalist statistics
            top_n: Number of journalists to show
            filename: Output filename

        Returns:
            Path to saved chart
        """
        top_journalists = journalist_df.head(top_n)

        fig, ax = plt.subplots(figsize=self.figsize)

        bars = ax.barh(top_journalists['Author'], top_journalists['Article_Count'])

        # Color bars by sentiment
        colors = top_journalists['Avg_Sentiment'].apply(
            lambda x: '#2ecc71' if x > 0.1 else '#e74c3c' if x < -0.1 else '#95a5a6'
        )
        for bar, color in zip(bars, colors):
            bar.set_color(color)

        ax.set_xlabel('Number of Articles', fontsize=12)
        ax.set_ylabel('Journalist', fontsize=12)
        ax.set_title(f'Top {top_n} Journalists by Coverage', fontsize=16, fontweight='bold')
        ax.invert_yaxis()

        # Add value labels
        for i, v in enumerate(top_journalists['Article_Count']):
            ax.text(v + 0.5, i, str(int(v)), va='center')

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created journalist chart: {output_path}")
        return output_path

    def create_sentiment_by_category_chart(self, df: pd.DataFrame, category: str,
                                          filename: str = 'sentiment_by_category.png') -> str:
        """
        Create stacked bar chart showing sentiment distribution by category

        Args:
            df: DataFrame with category and sentiment data
            category: Column name for categorization
            filename: Output filename

        Returns:
            Path to saved chart
        """
        # Prepare data
        sentiment_by_cat = df.groupby([category, 'Sentiment_Category']).size().unstack(fill_value=0)

        fig, ax = plt.subplots(figsize=self.figsize)

        sentiment_by_cat.plot(
            kind='bar',
            stacked=True,
            ax=ax,
            color=['#2ecc71', '#e74c3c', '#95a5a6']
        )

        ax.set_xlabel(category, fontsize=12)
        ax.set_ylabel('Number of Articles', fontsize=12)
        ax.set_title(f'Sentiment Distribution by {category}', fontsize=16, fontweight='bold')
        ax.legend(title='Sentiment')
        plt.xticks(rotation=45, ha='right')

        output_path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()

        logger.info(f"Created sentiment by category chart: {output_path}")
        return output_path
