"""
Conditional Time-Window Correlation Analysis Module (PREDICTIVE)

Analyzes FORWARD-LOOKING correlations: when a time window shows a significant move
(>=0.3% up or down), what happens in FUTURE time windows on the same day?

This is truly predictive - only looks at time windows AFTER the big move.
Separate analysis for big UP moves vs big DOWN moves.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from scipy import stats


class ConditionalTimeWindowAnalyzer:
    """
    Analyzer for computing conditional correlations based on significant moves.

    Filters predictor windows by magnitude (>=0.3%) and direction (up vs down),
    then computes correlations with all other time windows on those same days.
    """

    def __init__(
        self,
        df: pd.DataFrame,
        threshold: float = 0.3,
        start_time: str = "08:30",
        end_time: str = "16:00"
    ):
        """
        Initialize conditional analyzer.

        Args:
            df: DataFrame with columns [timestamp, ticker, pct_change]
            threshold: Minimum absolute percent change for predictor (default: 0.3%)
            start_time: Start time in HH:MM format
            end_time: End time in HH:MM format
        """
        self.df = df.copy()
        self.threshold = threshold
        self.start_time = start_time
        self.end_time = end_time

        # Filter to specified time range
        self._filter_time_range()

        # Extract time windows
        self.time_windows = self._get_time_windows()

        # Results storage
        self.up_correlations = {}  # ticker -> (corr_matrix, pvalue_matrix, sample_counts)
        self.down_correlations = {}  # ticker -> (corr_matrix, pvalue_matrix, sample_counts)

        print(f"\nPREDICTIVE Conditional Time-Window Analyzer initialized:")
        print(f"  Time range: {start_time} - {end_time}")
        print(f"  Threshold: >={threshold}% (absolute value)")
        print(f"  Number of time windows: {len(self.time_windows)}")
        print(f"  Total observations: {len(self.df):,}")
        print(f"  Mode: FORWARD-LOOKING ONLY (predictive)")

    def _filter_time_range(self):
        """Filter data to specified time range."""
        # Parse times
        start_hour, start_min = map(int, self.start_time.split(':'))
        end_hour, end_min = map(int, self.end_time.split(':'))

        start_minutes = start_hour * 60 + start_min
        end_minutes = end_hour * 60 + end_min

        # Add time_minutes column if not present
        if 'hour' not in self.df.columns:
            self.df['hour'] = self.df['timestamp'].dt.hour
        if 'minute' not in self.df.columns:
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
        # Create time string column if not present
        if 'time_str' not in self.df.columns:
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
                - Columns: time windows
                - Values: percent change for that time window on that day
        """
        # Filter to ticker
        ticker_df = self.df[self.df['ticker'] == ticker].copy()

        # Extract date if not present
        if 'date' not in ticker_df.columns:
            ticker_df['date'] = ticker_df['timestamp'].dt.date

        # Pivot: dates x time_windows
        wide_df = ticker_df.pivot_table(
            index='date',
            columns='time_str',
            values='pct_change',
            aggfunc='first'
        )

        # Drop any dates with missing time windows
        wide_df = wide_df.dropna()

        return wide_df

    def compute_conditional_correlations(
        self,
        ticker: str,
        direction: str = 'up'
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Compute conditional correlation matrix for a ticker and direction.

        Args:
            ticker: Ticker symbol
            direction: 'up' for positive moves >=+threshold, 'down' for negative moves <=-threshold

        Returns:
            Tuple of (correlation_matrix, pvalue_matrix, sample_count_matrix)
        """
        print(f"\nComputing PREDICTIVE conditional correlations for {ticker} ({direction.upper()} moves >={self.threshold}%)...")

        # Get wide-format data
        wide_df = self._pivot_to_wide_format(ticker)

        if wide_df.empty or len(wide_df) < 10:
            print(f"  Warning: Insufficient data for {ticker} ({len(wide_df)} days)")
            return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

        # Initialize result matrices
        n_windows = len(self.time_windows)
        corr_matrix = pd.DataFrame(
            np.nan,
            index=self.time_windows,
            columns=self.time_windows
        )
        pvalue_matrix = pd.DataFrame(
            np.nan,
            index=self.time_windows,
            columns=self.time_windows
        )
        sample_count_matrix = pd.DataFrame(
            0,
            index=self.time_windows,
            columns=self.time_windows
        )

        # Compute correlations for each predictor time window
        total_correlations = 0

        for predictor_time in self.time_windows:
            # Filter days where predictor meets threshold
            if direction == 'up':
                condition = wide_df[predictor_time] >= self.threshold
            else:  # down
                condition = wide_df[predictor_time] <= -self.threshold

            filtered_days = wide_df[condition]
            n_days = len(filtered_days)

            if n_days < 10:  # Need minimum sample size
                continue

            # Compute correlation with each target time window (ONLY FUTURE)
            for target_time in self.time_windows:
                # Calculate time difference in minutes
                pred_h, pred_m = map(int, predictor_time.split(':'))
                targ_h, targ_m = map(int, target_time.split(':'))
                pred_minutes = pred_h * 60 + pred_m
                targ_minutes = targ_h * 60 + targ_m

                # ONLY look forward in time (skip current and past)
                if targ_minutes <= pred_minutes:
                    continue

                # Get valid data (no NaNs)
                valid_data = filtered_days[[predictor_time, target_time]].dropna()

                if len(valid_data) < 10:
                    continue

                # Compute Pearson correlation
                try:
                    corr_coef, p_value = stats.pearsonr(
                        valid_data[predictor_time],
                        valid_data[target_time]
                    )

                    corr_matrix.loc[predictor_time, target_time] = corr_coef
                    pvalue_matrix.loc[predictor_time, target_time] = p_value
                    sample_count_matrix.loc[predictor_time, target_time] = len(valid_data)
                    total_correlations += 1

                except Exception as e:
                    # Handle any numerical issues
                    continue

        print(f"  [OK] Computed {total_correlations} correlations")
        print(f"  Sample: {sample_count_matrix.max().max():.0f} max days with significant moves")

        return corr_matrix, pvalue_matrix, sample_count_matrix

    def compute_all_tickers(
        self,
        tickers: Optional[List[str]] = None
    ) -> Dict[str, Dict[str, Tuple]]:
        """
        Compute conditional correlations for all tickers and both directions.

        Args:
            tickers: List of tickers (None = all available)

        Returns:
            Dictionary: {ticker: {'up': (corr, pval, counts), 'down': (corr, pval, counts)}}
        """
        if tickers is None:
            tickers = sorted(self.df['ticker'].unique())

        print("\n" + "="*70)
        print("COMPUTING CONDITIONAL TIME-WINDOW CORRELATIONS")
        print("="*70)

        results = {}

        for ticker in tickers:
            results[ticker] = {}

            # UP moves
            corr_up, pval_up, count_up = self.compute_conditional_correlations(ticker, direction='up')
            self.up_correlations[ticker] = (corr_up, pval_up, count_up)
            results[ticker]['up'] = (corr_up, pval_up, count_up)

            # DOWN moves
            corr_down, pval_down, count_down = self.compute_conditional_correlations(ticker, direction='down')
            self.down_correlations[ticker] = (corr_down, pval_down, count_down)
            results[ticker]['down'] = (corr_down, pval_down, count_down)

        return results

    def get_strongest_conditional_correlations(
        self,
        ticker: str,
        direction: str = 'up',
        top_n: int = 20,
        exclude_diagonal: bool = True,
        min_samples: int = 30
    ) -> pd.DataFrame:
        """
        Get strongest conditional correlations for a ticker and direction.

        Args:
            ticker: Ticker symbol
            direction: 'up' or 'down'
            top_n: Number of top correlations to return
            exclude_diagonal: Exclude self-correlations
            min_samples: Minimum number of days required

        Returns:
            DataFrame with columns [predictor_time, target_time, correlation, p_value, n_days]
        """
        if direction == 'up':
            storage = self.up_correlations
        else:
            storage = self.down_correlations

        if ticker not in storage:
            raise ValueError(f"No results for {ticker} {direction}. Run compute_all_tickers() first.")

        corr_matrix, pvalue_matrix, count_matrix = storage[ticker]

        # Convert to long format
        correlations = []

        for predictor_time in corr_matrix.index:
            for target_time in corr_matrix.columns:
                # Calculate time separation
                h1, m1 = map(int, predictor_time.split(':'))
                h2, m2 = map(int, target_time.split(':'))
                sep_minutes = (h2 * 60 + m2) - (h1 * 60 + m1)

                # ONLY forward-looking (skip current and past)
                if sep_minutes <= 0:
                    continue

                if exclude_diagonal and predictor_time == target_time:
                    continue

                n_samples = count_matrix.loc[predictor_time, target_time]
                if n_samples < min_samples:
                    continue

                correlation = corr_matrix.loc[predictor_time, target_time]
                if pd.isna(correlation):
                    continue

                correlations.append({
                    'predictor_time': predictor_time,
                    'target_time': target_time,
                    'correlation': correlation,
                    'abs_correlation': abs(correlation),
                    'p_value': pvalue_matrix.loc[predictor_time, target_time],
                    'n_days': int(n_samples),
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

        return df.head(top_n)

    def export_results(self, output_dir: str = 'output') -> None:
        """
        Export conditional correlation matrices to CSV files.

        Args:
            output_dir: Directory to save files
        """
        import os
        os.makedirs(output_dir, exist_ok=True)

        print("\n" + "="*70)
        print("EXPORTING CONDITIONAL CORRELATION RESULTS")
        print("="*70 + "\n")

        for ticker in self.up_correlations.keys():
            # UP moves
            corr_up, pval_up, count_up = self.up_correlations[ticker]

            corr_file = os.path.join(output_dir, f'conditional_UP_corr_{ticker}.csv')
            corr_up.to_csv(corr_file)
            print(f"Saved: {corr_file}")

            pval_file = os.path.join(output_dir, f'conditional_UP_pvalues_{ticker}.csv')
            pval_up.to_csv(pval_file)
            print(f"Saved: {pval_file}")

            count_file = os.path.join(output_dir, f'conditional_UP_counts_{ticker}.csv')
            count_up.to_csv(count_file)
            print(f"Saved: {count_file}")

            # TOP correlations for UP
            top_up = self.get_strongest_conditional_correlations(ticker, direction='up', top_n=50)
            top_file = os.path.join(output_dir, f'conditional_UP_top_{ticker}.csv')
            top_up.to_csv(top_file, index=False)
            print(f"Saved: {top_file}")

            # DOWN moves
            corr_down, pval_down, count_down = self.down_correlations[ticker]

            corr_file = os.path.join(output_dir, f'conditional_DOWN_corr_{ticker}.csv')
            corr_down.to_csv(corr_file)
            print(f"Saved: {corr_file}")

            pval_file = os.path.join(output_dir, f'conditional_DOWN_pvalues_{ticker}.csv')
            pval_down.to_csv(pval_file)
            print(f"Saved: {pval_file}")

            count_file = os.path.join(output_dir, f'conditional_DOWN_counts_{ticker}.csv')
            count_down.to_csv(count_file)
            print(f"Saved: {count_file}")

            # TOP correlations for DOWN
            top_down = self.get_strongest_conditional_correlations(ticker, direction='down', top_n=50)
            top_file = os.path.join(output_dir, f'conditional_DOWN_top_{ticker}.csv')
            top_down.to_csv(top_file, index=False)
            print(f"Saved: {top_file}")

            print()

        print("="*70)

    def print_summary(self, ticker: str, direction: str = 'up', top_n: int = 10) -> None:
        """
        Print summary of strongest conditional correlations.

        Args:
            ticker: Ticker symbol
            direction: 'up' or 'down'
            top_n: Number of top correlations to display
        """
        if direction == 'up':
            storage = self.up_correlations
        else:
            storage = self.down_correlations

        if ticker not in storage:
            print(f"No results for {ticker} {direction}")
            return

        print("\n" + "="*70)
        print(f"TOP {top_n} CONDITIONAL CORRELATIONS: {ticker} (BIG {direction.upper()} MOVES >={self.threshold}%)")
        print("="*70 + "\n")

        top_corr = self.get_strongest_conditional_correlations(ticker, direction=direction, top_n=top_n)

        if top_corr.empty:
            print("No significant correlations found.")
            return

        for idx, row in top_corr.iterrows():
            sig = "***" if row['p_value'] < 0.001 else "**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else ""
            direction_marker = "+" if row['correlation'] > 0 else "-"

            print(f"{row['predictor_time']} -> {row['target_time']}  |  "
                  f"r = {row['correlation']:>7.4f} {sig:3} ({direction_marker})  |  "
                  f"p = {row['p_value']:.4f}  |  "
                  f"n = {row['n_days']:>4} days  |  "
                  f"sep = {row['separation_min']:>3.0f} min")

        print("\n" + "="*70)


def main():
    """Example usage."""
    print("This module is meant to be imported.")
    print("See main_conditional.py for full pipeline usage.")


if __name__ == '__main__':
    main()
