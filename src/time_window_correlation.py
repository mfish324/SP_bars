"""
Time-Window Correlation Analysis Module

Analyzes correlations between specific time-of-day windows (e.g., 9:00 AM vs 1:30 PM)
across all trading days, rather than sequential lag correlations.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from scipy import stats
from datetime import time


class TimeWindowCorrelationAnalyzer:
    """
    Analyzer for computing correlations between fixed time windows.

    For example: Does the 9:00 AM percent change correlate with
    the 1:30 PM percent change across all trading days?
    """

    def __init__(self, df: pd.DataFrame, start_time: str = "08:30", end_time: str = "16:00"):
        """
        Initialize analyzer with intraday data.

        Args:
            df: DataFrame with columns [timestamp, ticker, pct_change]
            start_time: Start time in HH:MM format (e.g., "08:30")
            end_time: End time in HH:MM format (e.g., "16:00")
        """
        self.df = df.copy()
        self.start_time = start_time
        self.end_time = end_time

        # Filter to specified time range
        self._filter_time_range()

        # Extract time windows
        self.time_windows = self._get_time_windows()

        # Results storage
        self.correlation_matrices = {}
        self.pvalue_matrices = {}

        print(f"\nTime-Window Correlation Analyzer initialized:")
        print(f"  Time range: {start_time} - {end_time}")
        print(f"  Number of time windows: {len(self.time_windows)}")
        print(f"  Total observations: {len(self.df):,}")

    def _filter_time_range(self):
        """Filter data to specified time range."""
        # Parse times
        start_hour, start_min = map(int, self.start_time.split(':'))
        end_hour, end_min = map(int, self.end_time.split(':'))

        start_minutes = start_hour * 60 + start_min
        end_minutes = end_hour * 60 + end_min

        # Add time_minutes column
        self.df['hour'] = self.df['timestamp'].dt.hour
        self.df['minute'] = self.df['timestamp'].dt.minute
        self.df['time_minutes'] = self.df['hour'] * 60 + self.df['minute']

        # Filter
        initial_count = len(self.df)
        self.df = self.df[
            (self.df['time_minutes'] >= start_minutes) &
            (self.df['time_minutes'] <= end_minutes)
        ].copy()

        print(f"Filtered to {self.start_time}-{self.end_time}: {initial_count:,} -> {len(self.df):,} bars")

    def _get_time_windows(self) -> List[str]:
        """Get list of unique time windows in HH:MM format."""
        # Create time string column
        self.df['time_str'] = self.df['timestamp'].dt.strftime('%H:%M')

        # Get unique times, sorted
        time_windows = sorted(self.df['time_str'].unique())

        return time_windows

    def _pivot_to_wide_format(self, ticker: str) -> pd.DataFrame:
        """
        Pivot data so each row is a trading day and columns are time windows.

        Args:
            ticker: Ticker symbol to pivot

        Returns:
            DataFrame where:
                - Index: trading dates
                - Columns: time windows (e.g., '09:00', '09:15', ...)
                - Values: percent change for that time window on that day
        """
        # Filter to ticker
        ticker_df = self.df[self.df['ticker'] == ticker].copy()

        # Extract date
        ticker_df['date'] = ticker_df['timestamp'].dt.date

        # Pivot: dates × time_windows
        wide_df = ticker_df.pivot_table(
            index='date',
            columns='time_str',
            values='pct_change',
            aggfunc='first'  # Should be only one value per date×time
        )

        # Drop any dates with missing time windows
        wide_df = wide_df.dropna()

        print(f"  {ticker}: {len(wide_df)} complete trading days")

        return wide_df

    def compute_time_window_correlations(
        self,
        ticker: str,
        method: str = 'pearson'
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Compute correlation matrix between all time windows for a ticker.

        Args:
            ticker: Ticker symbol
            method: Correlation method ('pearson', 'spearman', 'kendall')

        Returns:
            Tuple of (correlation_matrix, pvalue_matrix)
        """
        print(f"\nComputing time-window correlations for {ticker}...")

        # Get wide-format data
        wide_df = self._pivot_to_wide_format(ticker)

        if wide_df.empty or len(wide_df) < 30:
            print(f"  Warning: Insufficient data for {ticker} ({len(wide_df)} days)")
            return pd.DataFrame(), pd.DataFrame()

        # Compute correlation matrix
        if method == 'pearson':
            corr_matrix = wide_df.corr(method='pearson')
        elif method == 'spearman':
            corr_matrix = wide_df.corr(method='spearman')
        elif method == 'kendall':
            corr_matrix = wide_df.corr(method='kendall')
        else:
            raise ValueError(f"Unknown method: {method}")

        # Compute p-values
        pvalue_matrix = pd.DataFrame(
            np.nan,
            index=corr_matrix.index,
            columns=corr_matrix.columns
        )

        n_windows = len(corr_matrix)
        for i, time1 in enumerate(corr_matrix.index):
            for j, time2 in enumerate(corr_matrix.columns):
                if i <= j:  # Only compute upper triangle (symmetric)
                    if i == j:
                        pvalue_matrix.loc[time1, time2] = 0.0  # Diagonal
                    else:
                        # Compute p-value
                        _, p_value = stats.pearsonr(
                            wide_df[time1].dropna(),
                            wide_df[time2].dropna()
                        )
                        pvalue_matrix.loc[time1, time2] = p_value
                        pvalue_matrix.loc[time2, time1] = p_value  # Symmetric

        # Store results
        self.correlation_matrices[ticker] = corr_matrix
        self.pvalue_matrices[ticker] = pvalue_matrix

        print(f"  [OK] Computed {n_windows}×{n_windows} correlation matrix")
        print(f"  Sample size: {len(wide_df)} trading days")

        return corr_matrix, pvalue_matrix

    def compute_all_tickers(
        self,
        tickers: Optional[List[str]] = None
    ) -> Dict[str, Tuple[pd.DataFrame, pd.DataFrame]]:
        """
        Compute time-window correlations for all tickers.

        Args:
            tickers: List of tickers (None = all available)

        Returns:
            Dictionary mapping ticker -> (corr_matrix, pvalue_matrix)
        """
        if tickers is None:
            tickers = sorted(self.df['ticker'].unique())

        print("\n" + "="*70)
        print("COMPUTING TIME-WINDOW CORRELATIONS")
        print("="*70)

        results = {}
        for ticker in tickers:
            corr_matrix, pvalue_matrix = self.compute_time_window_correlations(ticker)
            results[ticker] = (corr_matrix, pvalue_matrix)

        return results

    def get_strongest_correlations(
        self,
        ticker: str,
        top_n: int = 20,
        exclude_diagonal: bool = True,
        min_separation_minutes: int = 15
    ) -> pd.DataFrame:
        """
        Get the strongest correlations for a ticker.

        Args:
            ticker: Ticker symbol
            top_n: Number of top correlations to return
            exclude_diagonal: Exclude self-correlations (always 1.0)
            min_separation_minutes: Minimum time separation to include

        Returns:
            DataFrame with columns [time1, time2, correlation, p_value, significant]
        """
        if ticker not in self.correlation_matrices:
            raise ValueError(f"No correlation matrix for {ticker}. Run compute_time_window_correlations() first.")

        corr_matrix = self.correlation_matrices[ticker]
        pvalue_matrix = self.pvalue_matrices[ticker]

        # Convert to long format
        correlations = []

        for i, time1 in enumerate(corr_matrix.index):
            for j, time2 in enumerate(corr_matrix.columns):
                if exclude_diagonal and i == j:
                    continue

                if i < j:  # Only upper triangle to avoid duplicates
                    # Calculate time separation
                    h1, m1 = map(int, time1.split(':'))
                    h2, m2 = map(int, time2.split(':'))
                    sep_minutes = abs((h2 * 60 + m2) - (h1 * 60 + m1))

                    if sep_minutes >= min_separation_minutes:
                        correlations.append({
                            'time1': time1,
                            'time2': time2,
                            'correlation': corr_matrix.loc[time1, time2],
                            'abs_correlation': abs(corr_matrix.loc[time1, time2]),
                            'p_value': pvalue_matrix.loc[time1, time2],
                            'separation_min': sep_minutes
                        })

        # Convert to DataFrame
        df = pd.DataFrame(correlations)

        if df.empty:
            return df

        # Add significance marker
        df['significant'] = df['p_value'] < 0.05

        # Sort by absolute correlation
        df = df.sort_values('abs_correlation', ascending=False)

        # Return top N
        return df.head(top_n)

    def export_results(self, output_dir: str = 'output') -> None:
        """
        Export correlation matrices to CSV files.

        Args:
            output_dir: Directory to save files
        """
        import os
        os.makedirs(output_dir, exist_ok=True)

        print("\n" + "="*70)
        print("EXPORTING TIME-WINDOW CORRELATION RESULTS")
        print("="*70 + "\n")

        for ticker in self.correlation_matrices.keys():
            # Export correlation matrix
            corr_file = os.path.join(output_dir, f'timewindow_corr_{ticker}.csv')
            self.correlation_matrices[ticker].to_csv(corr_file)
            print(f"Saved: {corr_file}")

            # Export p-value matrix
            pval_file = os.path.join(output_dir, f'timewindow_pvalues_{ticker}.csv')
            self.pvalue_matrices[ticker].to_csv(pval_file)
            print(f"Saved: {pval_file}")

            # Export top correlations
            top_corr = self.get_strongest_correlations(ticker, top_n=50)
            top_file = os.path.join(output_dir, f'timewindow_top_correlations_{ticker}.csv')
            top_corr.to_csv(top_file, index=False)
            print(f"Saved: {top_file}")

        print("\n" + "="*70)

    def print_summary(self, ticker: str, top_n: int = 10) -> None:
        """
        Print summary of strongest correlations for a ticker.

        Args:
            ticker: Ticker symbol
            top_n: Number of top correlations to display
        """
        if ticker not in self.correlation_matrices:
            print(f"No results for {ticker}")
            return

        print("\n" + "="*70)
        print(f"TOP {top_n} TIME-WINDOW CORRELATIONS: {ticker}")
        print("="*70 + "\n")

        top_corr = self.get_strongest_correlations(ticker, top_n=top_n)

        for idx, row in top_corr.iterrows():
            sig = "***" if row['p_value'] < 0.001 else "**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else ""
            print(f"{row['time1']} <-> {row['time2']}  |  "
                  f"r = {row['correlation']:>7.4f} {sig:3}  |  "
                  f"p = {row['p_value']:.4f}  |  "
                  f"sep = {row['separation_min']:>3.0f} min")

        print("\n" + "="*70)


def main():
    """Example usage."""
    print("This module is meant to be imported.")
    print("See main_timewindow.py for full pipeline usage.")


if __name__ == '__main__':
    main()
