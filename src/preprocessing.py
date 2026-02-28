"""
Preprocessing Module

Handles data cleaning, percent change calculation, and lagged feature creation.
"""

import pandas as pd
import numpy as np
from typing import List, Optional


class DataPreprocessor:
    """Preprocessor for intraday bar data."""

    def __init__(self, df: pd.DataFrame):
        """
        Initialize preprocessor with raw bar data.

        Args:
            df: DataFrame with columns [timestamp, ticker, open, high, low, close, volume]
        """
        self.raw_df = df.copy()
        self.processed_df = None

    def calculate_percent_change(self) -> 'DataPreprocessor':
        """
        Calculate percent change for each bar: (close - open) / open * 100.

        Returns:
            Self for method chaining
        """
        df = self.raw_df.copy()

        # Calculate percent change
        df['pct_change'] = ((df['close'] - df['open']) / df['open']) * 100

        # Handle any infinite or NaN values
        df['pct_change'] = df['pct_change'].replace([np.inf, -np.inf], np.nan)

        # Remove rows with NaN percent change
        initial_count = len(df)
        df = df.dropna(subset=['pct_change'])
        removed = initial_count - len(df)

        if removed > 0:
            print(f"Removed {removed} bars with invalid percent change values")

        self.processed_df = df
        return self

    def add_time_features(self) -> 'DataPreprocessor':
        """
        Add time-based features for market session classification.

        Returns:
            Self for method chaining
        """
        df = self.processed_df.copy()

        # Extract time features
        df['hour'] = df['timestamp'].dt.hour
        df['minute'] = df['timestamp'].dt.minute
        df['day_of_week'] = df['timestamp'].dt.dayofweek  # 0=Monday, 4=Friday
        df['date'] = df['timestamp'].dt.date

        # Classify market session
        def classify_session(row):
            hour = row['hour']
            minute = row['minute']
            time_minutes = hour * 60 + minute

            # Pre-market: 4:00 AM - 9:30 AM (240 - 570 minutes)
            if 240 <= time_minutes < 570:
                return 'pre_market'
            # Regular hours: 9:30 AM - 4:00 PM (570 - 960 minutes)
            elif 570 <= time_minutes < 960:
                return 'regular'
            # After-hours: 4:00 PM - 8:00 PM (960 - 1200 minutes)
            elif 960 <= time_minutes < 1200:
                return 'after_hours'
            else:
                return 'other'

        df['session'] = df.apply(classify_session, axis=1)

        self.processed_df = df
        return self

    def create_lagged_features(
        self,
        max_lag: int = 4,
        column: str = 'pct_change'
    ) -> 'DataPreprocessor':
        """
        Create lagged features for correlation analysis.

        For each bar at time t, creates features for time t+1, t+2, ..., t+max_lag.

        Args:
            max_lag: Maximum number of lags to create (default: 4 for 60 minutes)
            column: Column to create lags for

        Returns:
            Self for method chaining
        """
        df = self.processed_df.copy()

        # Group by ticker to ensure we don't mix tickers
        for ticker in df['ticker'].unique():
            mask = df['ticker'] == ticker

            # Create forward-looking lags (shifted backward in time)
            for lag in range(1, max_lag + 1):
                lag_col = f'{column}_lag{lag}'
                df.loc[mask, lag_col] = df.loc[mask, column].shift(-lag)

        # Drop rows where any lag is NaN (end of series)
        lag_columns = [f'{column}_lag{i}' for i in range(1, max_lag + 1)]
        initial_count = len(df)
        df = df.dropna(subset=lag_columns)
        removed = initial_count - len(df)

        print(f"Created {max_lag} lagged features")
        print(f"Removed {removed} bars at end of series (no future data)")

        self.processed_df = df
        return self

    def filter_by_session(self, sessions: List[str]) -> 'DataPreprocessor':
        """
        Filter data to include only specified market sessions.

        Args:
            sessions: List of sessions to include ('pre_market', 'regular', 'after_hours')

        Returns:
            Self for method chaining
        """
        if 'session' not in self.processed_df.columns:
            self.add_time_features()

        initial_count = len(self.processed_df)
        self.processed_df = self.processed_df[
            self.processed_df['session'].isin(sessions)
        ].copy()
        removed = initial_count - len(self.processed_df)

        print(f"Filtered to sessions: {sessions}")
        print(f"Removed {removed} bars from other sessions")

        return self

    def get_summary_statistics(self) -> pd.DataFrame:
        """
        Calculate summary statistics for percent changes by ticker.

        Returns:
            DataFrame with summary statistics
        """
        if self.processed_df is None:
            raise ValueError("Must call calculate_percent_change() first")

        stats = self.processed_df.groupby('ticker')['pct_change'].describe()
        stats['skew'] = self.processed_df.groupby('ticker')['pct_change'].skew()
        stats['kurtosis'] = self.processed_df.groupby('ticker')['pct_change'].apply(
            lambda x: x.kurtosis()
        )

        return stats

    def get_processed_data(self) -> pd.DataFrame:
        """
        Get the processed DataFrame.

        Returns:
            Processed DataFrame
        """
        if self.processed_df is None:
            raise ValueError("No processed data available. Run preprocessing steps first.")

        return self.processed_df.copy()

    def save_processed_data(self, filepath: str) -> None:
        """
        Save processed data to CSV.

        Args:
            filepath: Output file path
        """
        if self.processed_df is None:
            raise ValueError("No processed data to save")

        self.processed_df.to_csv(filepath, index=False)
        print(f"Saved processed data to: {filepath}")


def preprocess_pipeline(
    df: pd.DataFrame,
    max_lag: int = 4,
    sessions: Optional[List[str]] = None,
    save_path: Optional[str] = None
) -> pd.DataFrame:
    """
    Complete preprocessing pipeline.

    Args:
        df: Raw bar data
        max_lag: Maximum lag for feature creation
        sessions: Market sessions to include (None = all sessions)
        save_path: Path to save processed data (optional)

    Returns:
        Processed DataFrame
    """
    print("\n" + "="*60)
    print("PREPROCESSING PIPELINE")
    print("="*60 + "\n")

    preprocessor = DataPreprocessor(df)

    # Step 1: Calculate percent change
    print("Step 1: Calculating percent change...")
    preprocessor.calculate_percent_change()

    # Step 2: Add time features
    print("\nStep 2: Adding time features...")
    preprocessor.add_time_features()

    # Step 3: Filter by session if specified
    if sessions:
        print(f"\nStep 3: Filtering sessions...")
        preprocessor.filter_by_session(sessions)
    else:
        print("\nStep 3: Keeping all market sessions")

    # Step 4: Create lagged features
    print(f"\nStep 4: Creating lagged features (max_lag={max_lag})...")
    preprocessor.create_lagged_features(max_lag=max_lag)

    # Print summary statistics
    print("\n" + "-"*60)
    print("SUMMARY STATISTICS")
    print("-"*60)
    print(preprocessor.get_summary_statistics())

    # Save if requested
    if save_path:
        print("\n" + "-"*60)
        preprocessor.save_processed_data(save_path)

    processed_df = preprocessor.get_processed_data()

    print("\n" + "="*60)
    print(f"Preprocessing complete! Final shape: {processed_df.shape}")
    print("="*60 + "\n")

    return processed_df


def main():
    """Example usage of preprocessing module."""
    # This would typically load cached data
    print("This module is meant to be imported.")
    print("See main.py for full pipeline usage.")


if __name__ == '__main__':
    main()
