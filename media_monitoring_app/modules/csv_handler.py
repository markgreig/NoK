"""
CSV Input Handler Module
Handles CSV file validation, parsing, and error handling
"""
import pandas as pd
import logging
from datetime import datetime
from typing import Tuple, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CSVHandler:
    """Handles CSV file operations with robust error handling"""

    REQUIRED_COLUMNS = ['Date', 'Title', 'Content', 'Source', 'Author']

    @staticmethod
    def validate_csv(file_path: str) -> Tuple[bool, str]:
        """
        Validate CSV file structure and required columns

        Args:
            file_path: Path to CSV file

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Try to read the CSV file
            df = pd.read_csv(file_path, nrows=1)

            # Check for required columns
            missing_columns = set(CSVHandler.REQUIRED_COLUMNS) - set(df.columns)

            if missing_columns:
                return False, f"Missing required columns: {', '.join(missing_columns)}"

            return True, "Valid CSV file"

        except pd.errors.EmptyDataError:
            return False, "CSV file is empty"
        except pd.errors.ParserError as e:
            return False, f"CSV parsing error: {str(e)}"
        except Exception as e:
            return False, f"Error reading CSV file: {str(e)}"

    @staticmethod
    def load_csv(file_path: str, chunk_size: Optional[int] = None) -> pd.DataFrame:
        """
        Load and preprocess CSV file

        Args:
            file_path: Path to CSV file
            chunk_size: Optional chunk size for large files

        Returns:
            Processed DataFrame
        """
        try:
            # Load CSV file
            if chunk_size:
                # Process large files in chunks
                chunks = []
                for chunk in pd.read_csv(file_path, chunksize=chunk_size):
                    processed_chunk = CSVHandler._preprocess_dataframe(chunk)
                    chunks.append(processed_chunk)
                df = pd.concat(chunks, ignore_index=True)
            else:
                df = pd.read_csv(file_path)
                df = CSVHandler._preprocess_dataframe(df)

            logger.info(f"Successfully loaded {len(df)} articles from CSV")
            return df

        except Exception as e:
            logger.error(f"Error loading CSV file: {str(e)}")
            raise

    @staticmethod
    def _preprocess_dataframe(df: pd.DataFrame) -> pd.DataFrame:
        """
        Preprocess DataFrame: handle missing values, convert dates, etc.

        Args:
            df: Raw DataFrame

        Returns:
            Preprocessed DataFrame
        """
        # Create a copy to avoid modifying original
        df = df.copy()

        # Handle missing values
        df['Title'] = df['Title'].fillna('No Title')
        df['Content'] = df['Content'].fillna('')
        df['Source'] = df['Source'].fillna('Unknown Source')
        df['Author'] = df['Author'].fillna('Unknown Author')

        # Convert Date column to datetime
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

        # Remove rows with invalid dates
        invalid_dates = df['Date'].isna().sum()
        if invalid_dates > 0:
            logger.warning(f"Removed {invalid_dates} rows with invalid dates")
            df = df.dropna(subset=['Date'])

        # Add additional useful columns
        df['Year'] = df['Date'].dt.year
        df['Month'] = df['Date'].dt.month
        df['Month_Name'] = df['Date'].dt.strftime('%B %Y')
        df['Week'] = df['Date'].dt.isocalendar().week

        # Remove duplicate articles (based on title and date)
        initial_count = len(df)
        df = df.drop_duplicates(subset=['Title', 'Date'], keep='first')
        duplicates_removed = initial_count - len(df)
        if duplicates_removed > 0:
            logger.warning(f"Removed {duplicates_removed} duplicate articles")

        # Sort by date (most recent first)
        df = df.sort_values('Date', ascending=False)

        # Reset index
        df = df.reset_index(drop=True)

        return df

    @staticmethod
    def filter_dataframe(df: pd.DataFrame,
                        start_date: Optional[str] = None,
                        end_date: Optional[str] = None,
                        sources: Optional[list] = None,
                        sentiment: Optional[str] = None) -> pd.DataFrame:
        """
        Filter DataFrame based on various criteria

        Args:
            df: Input DataFrame
            start_date: Start date for filtering (YYYY-MM-DD)
            end_date: End date for filtering (YYYY-MM-DD)
            sources: List of sources to include
            sentiment: Sentiment filter ('positive', 'negative', 'neutral')

        Returns:
            Filtered DataFrame
        """
        filtered_df = df.copy()

        # Date range filtering
        if start_date:
            start_date = pd.to_datetime(start_date)
            filtered_df = filtered_df[filtered_df['Date'] >= start_date]

        if end_date:
            end_date = pd.to_datetime(end_date)
            filtered_df = filtered_df[filtered_df['Date'] <= end_date]

        # Source filtering
        if sources and len(sources) > 0:
            filtered_df = filtered_df[filtered_df['Source'].isin(sources)]

        # Sentiment filtering
        if sentiment and 'Sentiment_Category' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['Sentiment_Category'] == sentiment]

        return filtered_df

    @staticmethod
    def get_date_range(df: pd.DataFrame) -> Tuple[datetime, datetime]:
        """
        Get the date range of the dataset

        Args:
            df: Input DataFrame

        Returns:
            Tuple of (start_date, end_date)
        """
        return df['Date'].min(), df['Date'].max()

    @staticmethod
    def get_sources(df: pd.DataFrame) -> list:
        """
        Get list of unique sources

        Args:
            df: Input DataFrame

        Returns:
            List of unique sources
        """
        return sorted(df['Source'].unique().tolist())

    @staticmethod
    def get_authors(df: pd.DataFrame) -> list:
        """
        Get list of unique authors

        Args:
            df: Input DataFrame

        Returns:
            List of unique authors
        """
        return sorted(df['Author'].unique().tolist())
