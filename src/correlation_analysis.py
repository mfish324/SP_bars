"""
Correlation Analysis Module

Computes lag correlations between current bar and future bars.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from scipy import stats


class CorrelationAnalyzer:
    """Analyzer for computing lag correlations in time series data."""

    def __init__(self, df: pd.DataFrame):
        """
        Initialize analyzer with preprocessed data.

        Args:
            df: DataFrame with pct_change and lagged features
        """
        self.df = df.copy()
        self.correlation_results = {}

    def compute_lag_correlations(
        self,
        max_lag: int = 4,
        by_ticker: bool = True,
        by_session: bool = False
    ) -> pd.DataFrame:
        """
        Compute Pearson correlation between pct_change and its lags.

        Args:
            max_lag: Maximum lag to compute correlations for
            by_ticker: Compute separate correlations for each ticker
            by_session: Compute separate correlations for each market session

        Returns:
            DataFrame with correlation coefficients and p-values
        """
        results = []

        # Determine grouping columns
        group_cols = []
        if by_ticker:
            group_cols.append('ticker')
        if by_session:
            group_cols.append('session')

        if group_cols:
            groups = self.df.groupby(group_cols)
        else:
            # Single group for overall correlation
            groups = [('overall', self.df)]

        # Compute correlations for each group
        for group_key, group_df in groups:
            if isinstance(group_key, tuple):
                group_name = '_'.join(str(k) for k in group_key)
            else:
                group_name = str(group_key)

            for lag in range(1, max_lag + 1):
                lag_col = f'pct_change_lag{lag}'

                if lag_col not in group_df.columns:
                    continue

                # Remove NaN values for this specific correlation
                valid_data = group_df[['pct_change', lag_col]].dropna()

                if len(valid_data) < 30:  # Need minimum samples
                    continue

                # Compute Pearson correlation
                corr_coef, p_value = stats.pearsonr(
                    valid_data['pct_change'],
                    valid_data[lag_col]
                )

                result = {
                    'group': group_name,
                    'lag': lag,
                    'lag_minutes': lag * 15,
                    'correlation': corr_coef,
                    'p_value': p_value,
                    'n_samples': len(valid_data),
                    'significant': p_value < 0.05
                }

                # Add grouping information
                if by_ticker and by_session:
                    result['ticker'] = group_key[0] if isinstance(group_key, tuple) else group_key
                    result['session'] = group_key[1] if isinstance(group_key, tuple) else None
                elif by_ticker:
                    result['ticker'] = group_key[0] if isinstance(group_key, tuple) else group_key
                elif by_session:
                    result['session'] = group_key[0] if isinstance(group_key, tuple) else group_key

                results.append(result)

        results_df = pd.DataFrame(results)

        # Store results
        key = f"by_ticker={by_ticker}_by_session={by_session}"
        self.correlation_results[key] = results_df

        return results_df

    def compute_rolling_correlations(
        self,
        lag: int = 1,
        window: int = 1000,
        by_ticker: bool = True
    ) -> pd.DataFrame:
        """
        Compute rolling correlations over time to detect regime changes.

        Args:
            lag: Which lag to compute rolling correlation for
            window: Rolling window size (number of bars)
            by_ticker: Compute separately for each ticker

        Returns:
            DataFrame with rolling correlation time series
        """
        lag_col = f'pct_change_lag{lag}'

        if lag_col not in self.df.columns:
            raise ValueError(f"Lag column {lag_col} not found. Run preprocessing first.")

        results = []

        if by_ticker:
            groups = self.df.groupby('ticker')
        else:
            groups = [('overall', self.df)]

        for ticker, group_df in groups:
            # Compute rolling correlation
            rolling_corr = group_df[['pct_change', lag_col]].rolling(
                window=window,
                min_periods=int(window * 0.5)  # Require at least 50% of window
            ).corr().iloc[0::2, -1]  # Extract correlation between the two series

            # Create result dataframe
            result_df = pd.DataFrame({
                'timestamp': group_df['timestamp'].values,
                'ticker': ticker,
                'rolling_corr': rolling_corr.values,
                'lag': lag,
                'window': window
            })

            results.append(result_df)

        results_df = pd.concat(results, ignore_index=True)
        results_df = results_df.dropna(subset=['rolling_corr'])

        # Store results
        key = f"rolling_lag{lag}_window{window}"
        self.correlation_results[key] = results_df

        return results_df

    def get_correlation_matrix(
        self,
        tickers: Optional[List[str]] = None,
        max_lag: int = 4
    ) -> pd.DataFrame:
        """
        Create correlation matrix (tickers × lags) for heatmap visualization.

        Args:
            tickers: List of tickers to include (None = all)
            max_lag: Maximum lag to include

        Returns:
            Correlation matrix DataFrame
        """
        if tickers is None:
            tickers = self.df['ticker'].unique().tolist()

        # Compute correlations by ticker if not already done
        key = "by_ticker=True_by_session=False"
        if key not in self.correlation_results:
            self.compute_lag_correlations(max_lag=max_lag, by_ticker=True, by_session=False)

        corr_df = self.correlation_results[key]

        # Pivot to create matrix
        matrix = corr_df.pivot_table(
            index='ticker',
            columns='lag',
            values='correlation'
        )

        # Filter to requested tickers (only those that exist in the matrix)
        available_tickers = [t for t in tickers if t in matrix.index]
        if available_tickers:
            matrix = matrix.loc[available_tickers]

        # Rename columns to show minutes
        matrix.columns = [f'{lag*15}min' for lag in matrix.columns]

        return matrix

    def compare_tickers(self, lag: int = 1) -> pd.DataFrame:
        """
        Compare correlation at specific lag across all tickers.

        Args:
            lag: Which lag to compare

        Returns:
            DataFrame with ticker comparisons
        """
        key = "by_ticker=True_by_session=False"
        if key not in self.correlation_results:
            self.compute_lag_correlations(by_ticker=True, by_session=False)

        corr_df = self.correlation_results[key]
        comparison = corr_df[corr_df['lag'] == lag].copy()

        # Sort by correlation strength
        comparison = comparison.sort_values('correlation', ascending=False)

        return comparison[['ticker', 'correlation', 'p_value', 'n_samples', 'significant']]

    def get_summary_report(self, max_lag: int = 4) -> str:
        """
        Generate text summary report of correlation analysis.

        Args:
            max_lag: Maximum lag analyzed

        Returns:
            Formatted summary report string
        """
        report_lines = []
        report_lines.append("\n" + "="*70)
        report_lines.append("CORRELATION ANALYSIS SUMMARY REPORT")
        report_lines.append("="*70 + "\n")

        # Overall statistics
        report_lines.append("Dataset Statistics:")
        report_lines.append(f"  Total bars: {len(self.df):,}")
        report_lines.append(f"  Tickers: {', '.join(self.df['ticker'].unique())}")
        report_lines.append(f"  Date range: {self.df['timestamp'].min()} to {self.df['timestamp'].max()}")
        report_lines.append("")

        # Correlation by ticker
        key = "by_ticker=True_by_session=False"
        if key in self.correlation_results:
            corr_df = self.correlation_results[key]

            report_lines.append("Lag Correlations by Ticker:")
            report_lines.append("-" * 70)

            for ticker in sorted(self.df['ticker'].unique()):
                ticker_corr = corr_df[corr_df['ticker'] == ticker]

                report_lines.append(f"\n{ticker}:")
                for _, row in ticker_corr.iterrows():
                    sig_marker = "***" if row['p_value'] < 0.001 else "**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else ""
                    report_lines.append(
                        f"  Lag {row['lag']} ({row['lag_minutes']:>3}min): "
                        f"r = {row['correlation']:>7.4f} {sig_marker:3} "
                        f"(p={row['p_value']:.4f}, n={row['n_samples']:,})"
                    )

        # Correlation decay comparison
        report_lines.append("\n" + "-" * 70)
        report_lines.append("Correlation Decay Comparison:")
        report_lines.append("-" * 70)

        matrix = self.get_correlation_matrix(max_lag=max_lag)
        report_lines.append(matrix.to_string())

        report_lines.append("\n" + "="*70)
        report_lines.append("Note: *** p<0.001, ** p<0.01, * p<0.05")
        report_lines.append("="*70 + "\n")

        return "\n".join(report_lines)

    def export_results(self, output_dir: str) -> None:
        """
        Export all correlation results to CSV and Excel files.

        Args:
            output_dir: Directory to save results
        """
        import os
        os.makedirs(output_dir, exist_ok=True)

        # Export each result table
        for key, result_df in self.correlation_results.items():
            # CSV export
            csv_path = os.path.join(output_dir, f"correlations_{key}.csv")
            result_df.to_csv(csv_path, index=False)
            print(f"Saved: {csv_path}")

        # Export correlation matrix
        try:
            matrix = self.get_correlation_matrix()
            matrix_path = os.path.join(output_dir, "correlation_matrix.csv")
            matrix.to_csv(matrix_path)
            print(f"Saved: {matrix_path}")

            # Excel export with multiple sheets
            excel_path = os.path.join(output_dir, "correlation_results.xlsx")
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                matrix.to_excel(writer, sheet_name='Matrix')

                for key, result_df in self.correlation_results.items():
                    sheet_name = key[:31]  # Excel sheet name limit
                    result_df.to_excel(writer, sheet_name=sheet_name, index=False)

            print(f"Saved: {excel_path}")

        except Exception as e:
            print(f"Warning: Could not export to Excel: {e}")


def main():
    """Example usage."""
    print("This module is meant to be imported.")
    print("See main.py for full pipeline usage.")


if __name__ == '__main__':
    main()
