"""
Visualization Module

Creates charts, heatmaps, and plots for correlation analysis results.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, List, Dict
import warnings

warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10


class CorrelationVisualizer:
    """Visualizer for correlation analysis results."""

    def __init__(self, output_dir: str = 'output'):
        """
        Initialize visualizer.

        Args:
            output_dir: Directory to save plots
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def plot_correlation_heatmap(
        self,
        correlation_matrix: pd.DataFrame,
        title: str = "Lag Correlation Heatmap",
        filename: Optional[str] = None
    ) -> None:
        """
        Create heatmap of correlations (tickers × lags).

        Args:
            correlation_matrix: Matrix with tickers as rows, lags as columns
            title: Plot title
            filename: Output filename (optional)
        """
        fig, ax = plt.subplots(figsize=(10, 6))

        # Create heatmap
        sns.heatmap(
            correlation_matrix,
            annot=True,
            fmt='.4f',
            cmap='RdBu_r',
            center=0,
            vmin=-0.1,
            vmax=0.1,
            cbar_kws={'label': 'Correlation Coefficient'},
            linewidths=0.5,
            ax=ax
        )

        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Time Lag', fontsize=12)
        ax.set_ylabel('Ticker', fontsize=12)

        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def plot_correlation_decay(
        self,
        corr_df: pd.DataFrame,
        title: str = "Correlation Decay by Ticker",
        filename: Optional[str] = None
    ) -> None:
        """
        Plot correlation vs. lag for each ticker (line plot).

        Args:
            corr_df: DataFrame with columns [ticker, lag, correlation]
            title: Plot title
            filename: Output filename (optional)
        """
        fig, ax = plt.subplots(figsize=(12, 6))

        # Plot line for each ticker
        for ticker in corr_df['ticker'].unique():
            ticker_data = corr_df[corr_df['ticker'] == ticker]
            ax.plot(
                ticker_data['lag_minutes'],
                ticker_data['correlation'],
                marker='o',
                linewidth=2,
                markersize=8,
                label=ticker
            )

        # Add zero reference line
        ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.3)

        ax.set_xlabel('Time Lag (minutes)', fontsize=12)
        ax.set_ylabel('Correlation Coefficient', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.legend(fontsize=11, loc='best')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def plot_rolling_correlation(
        self,
        rolling_df: pd.DataFrame,
        lag: int = 1,
        title: Optional[str] = None,
        filename: Optional[str] = None
    ) -> None:
        """
        Plot rolling correlation over time.

        Args:
            rolling_df: DataFrame with columns [timestamp, ticker, rolling_corr]
            lag: Lag value for title
            title: Plot title (optional)
            filename: Output filename (optional)
        """
        if title is None:
            title = f"Rolling Correlation (Lag {lag}, 15-min bars)"

        fig, ax = plt.subplots(figsize=(14, 6))

        # Plot each ticker
        for ticker in rolling_df['ticker'].unique():
            ticker_data = rolling_df[rolling_df['ticker'] == ticker]
            ax.plot(
                ticker_data['timestamp'],
                ticker_data['rolling_corr'],
                label=ticker,
                linewidth=1.5,
                alpha=0.8
            )

        # Add zero reference line
        ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.3)

        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Rolling Correlation', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.legend(fontsize=11, loc='best')
        ax.grid(True, alpha=0.3)

        # Rotate x-axis labels
        plt.xticks(rotation=45, ha='right')

        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def plot_pct_change_distributions(
        self,
        df: pd.DataFrame,
        title: str = "Percent Change Distributions by Ticker",
        filename: Optional[str] = None
    ) -> None:
        """
        Plot histogram/KDE of percent changes for each ticker.

        Args:
            df: DataFrame with columns [ticker, pct_change]
            title: Plot title
            filename: Output filename (optional)
        """
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        tickers = sorted(df['ticker'].unique())

        for i, ticker in enumerate(tickers):
            ax = axes[i]
            ticker_data = df[df['ticker'] == ticker]['pct_change']

            # Histogram
            ax.hist(
                ticker_data,
                bins=100,
                alpha=0.6,
                color='steelblue',
                edgecolor='black',
                density=True
            )

            # KDE overlay
            ticker_data.plot.kde(ax=ax, color='red', linewidth=2)

            # Statistics
            mean = ticker_data.mean()
            std = ticker_data.std()
            ax.axvline(mean, color='green', linestyle='--', linewidth=2, label=f'Mean: {mean:.4f}%')

            ax.set_title(f'{ticker}', fontsize=12, fontweight='bold')
            ax.set_xlabel('Percent Change (%)', fontsize=10)
            ax.set_ylabel('Density', fontsize=10)
            ax.legend(fontsize=9)
            ax.grid(True, alpha=0.3)

            # Limit x-axis for better visualization (exclude extreme outliers)
            ax.set_xlim(ticker_data.quantile(0.001), ticker_data.quantile(0.999))

        fig.suptitle(title, fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def plot_correlation_by_session(
        self,
        corr_df: pd.DataFrame,
        title: str = "Correlation by Market Session",
        filename: Optional[str] = None
    ) -> None:
        """
        Plot correlation comparison across market sessions.

        Args:
            corr_df: DataFrame with columns [ticker, session, lag, correlation]
            title: Plot title
            filename: Output filename (optional)
        """
        if 'session' not in corr_df.columns:
            print("No session data available for plotting")
            return

        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        tickers = sorted(corr_df['ticker'].unique())
        sessions = sorted(corr_df['session'].unique())

        for i, ticker in enumerate(tickers):
            ax = axes[i]
            ticker_data = corr_df[corr_df['ticker'] == ticker]

            for session in sessions:
                session_data = ticker_data[ticker_data['session'] == session]
                if not session_data.empty:
                    ax.plot(
                        session_data['lag_minutes'],
                        session_data['correlation'],
                        marker='o',
                        linewidth=2,
                        markersize=6,
                        label=session.replace('_', ' ').title()
                    )

            ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.3)
            ax.set_title(f'{ticker}', fontsize=12, fontweight='bold')
            ax.set_xlabel('Time Lag (minutes)', fontsize=10)
            ax.set_ylabel('Correlation', fontsize=10)
            ax.legend(fontsize=9)
            ax.grid(True, alpha=0.3)

        fig.suptitle(title, fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def plot_comparison_bars(
        self,
        comparison_df: pd.DataFrame,
        lag: int = 1,
        title: Optional[str] = None,
        filename: Optional[str] = None
    ) -> None:
        """
        Create bar chart comparing correlation across tickers at specific lag.

        Args:
            comparison_df: DataFrame with columns [ticker, correlation]
            lag: Lag value for title
            title: Plot title (optional)
            filename: Output filename (optional)
        """
        if title is None:
            title = f"Correlation Comparison at Lag {lag} ({lag*15} minutes)"

        fig, ax = plt.subplots(figsize=(8, 6))

        # Bar plot
        bars = ax.bar(
            comparison_df['ticker'],
            comparison_df['correlation'],
            color=['steelblue', 'lightcoral', 'seagreen'],
            edgecolor='black',
            linewidth=1.5
        )

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width()/2.,
                height,
                f'{height:.4f}',
                ha='center',
                va='bottom',
                fontsize=10,
                fontweight='bold'
            )

        # Zero reference line
        ax.axhline(y=0, color='black', linestyle='--', linewidth=1)

        ax.set_ylabel('Correlation Coefficient', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def create_all_plots(
        self,
        processed_df: pd.DataFrame,
        analyzer
    ) -> None:
        """
        Generate all standard plots for the analysis.

        Args:
            processed_df: Preprocessed data
            analyzer: CorrelationAnalyzer instance with computed results
        """
        print("\n" + "="*60)
        print("GENERATING VISUALIZATIONS")
        print("="*60 + "\n")

        # 1. Correlation heatmap
        print("1. Creating correlation heatmap...")
        matrix = analyzer.get_correlation_matrix()
        self.plot_correlation_heatmap(
            matrix,
            title="15-Min Bar Lag Correlations: SPY, QQQ, IWM",
            filename="correlation_heatmap.png"
        )

        # 2. Correlation decay line plot
        print("2. Creating correlation decay plot...")
        key = "by_ticker=True_by_session=False"
        if key in analyzer.correlation_results:
            corr_df = analyzer.correlation_results[key]
            self.plot_correlation_decay(
                corr_df,
                title="Correlation Decay: Impact of Current Bar on Future Bars",
                filename="correlation_decay.png"
            )

        # 3. Percent change distributions
        print("3. Creating percent change distributions...")
        self.plot_pct_change_distributions(
            processed_df,
            title="Intraday 15-Min Bar Percent Change Distributions",
            filename="pct_change_distributions.png"
        )

        # 4. Comparison bars for lag 1
        print("4. Creating comparison bar chart...")
        comparison = analyzer.compare_tickers(lag=1)
        self.plot_comparison_bars(
            comparison,
            lag=1,
            title="Correlation at 15-Minute Lag",
            filename="correlation_comparison_lag1.png"
        )

        # 5. Rolling correlation (if available)
        print("5. Creating rolling correlation plot...")
        try:
            rolling_df = analyzer.compute_rolling_correlations(lag=1, window=1000)
            self.plot_rolling_correlation(
                rolling_df,
                lag=1,
                title="Rolling Correlation Over Time (1000-bar window, Lag 1)",
                filename="rolling_correlation_lag1.png"
            )
        except Exception as e:
            print(f"   Skipped rolling correlation: {e}")

        # 6. Correlation by session (if available)
        key_session = "by_ticker=True_by_session=True"
        if key_session in analyzer.correlation_results:
            print("6. Creating correlation by session plot...")
            corr_session_df = analyzer.correlation_results[key_session]
            self.plot_correlation_by_session(
                corr_session_df,
                title="Correlation by Market Session (Pre-market, Regular, After-hours)",
                filename="correlation_by_session.png"
            )

        print("\n" + "="*60)
        print(f"All visualizations saved to: {self.output_dir}/")
        print("="*60 + "\n")


    def plot_time_window_heatmap(
        self,
        correlation_matrix: pd.DataFrame,
        ticker: str,
        title: Optional[str] = None,
        filename: Optional[str] = None,
        annotate: bool = False
    ) -> None:
        """
        Create heatmap of time-window correlations.

        Args:
            correlation_matrix: Matrix where both rows and columns are time windows
            ticker: Ticker symbol
            title: Plot title (optional)
            filename: Output filename (optional)
            annotate: Whether to show correlation values in cells
        """
        if title is None:
            title = f"Time-Window Correlations: {ticker}"

        # Determine figure size based on matrix size
        n_windows = len(correlation_matrix)
        figsize = max(12, n_windows * 0.4), max(10, n_windows * 0.35)
        fig, ax = plt.subplots(figsize=figsize)

        # Create heatmap
        sns.heatmap(
            correlation_matrix,
            annot=annotate,
            fmt='.2f' if annotate else '',
            cmap='RdBu_r',
            center=0,
            vmin=-0.3,
            vmax=0.3,
            cbar_kws={'label': 'Correlation Coefficient'},
            linewidths=0.1 if n_windows < 50 else 0,
            ax=ax,
            square=True
        )

        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Time Window', fontsize=12)
        ax.set_ylabel('Time Window', fontsize=12)

        # Rotate labels for readability
        ax.set_xticklabels(ax.get_xticklabels(), rotation=90, ha='right', fontsize=8)
        ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=8)

        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def plot_time_window_top_correlations(
        self,
        top_corr_df: pd.DataFrame,
        ticker: str,
        top_n: int = 20,
        title: Optional[str] = None,
        filename: Optional[str] = None
    ) -> None:
        """
        Create bar chart of top time-window correlations.

        Args:
            top_corr_df: DataFrame with columns [time1, time2, correlation, p_value]
            ticker: Ticker symbol
            top_n: Number of top correlations to show
            title: Plot title (optional)
            filename: Output filename (optional)
        """
        if title is None:
            title = f"Top {top_n} Time-Window Correlations: {ticker}"

        # Limit to top N
        plot_df = top_corr_df.head(top_n).copy()

        # Create labels
        plot_df['label'] = plot_df['time1'] + ' <-> ' + plot_df['time2']

        # Determine colors based on positive/negative
        colors = ['steelblue' if x > 0 else 'lightcoral' for x in plot_df['correlation']]

        fig, ax = plt.subplots(figsize=(12, max(8, top_n * 0.4)))

        # Horizontal bar chart
        bars = ax.barh(
            range(len(plot_df)),
            plot_df['correlation'],
            color=colors,
            edgecolor='black',
            linewidth=1
        )

        # Set y-tick labels
        ax.set_yticks(range(len(plot_df)))
        ax.set_yticklabels(plot_df['label'], fontsize=9)

        # Add zero reference line
        ax.axvline(x=0, color='black', linestyle='-', linewidth=1)

        # Add value labels
        for i, (idx, row) in enumerate(plot_df.iterrows()):
            sig = "***" if row['p_value'] < 0.001 else "**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else ""
            label = f"{row['correlation']:.4f} {sig}"
            x_pos = row['correlation'] + (0.01 if row['correlation'] > 0 else -0.01)
            ha = 'left' if row['correlation'] > 0 else 'right'
            ax.text(x_pos, i, label, va='center', ha=ha, fontsize=8, fontweight='bold')

        ax.set_xlabel('Correlation Coefficient', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='x')
        ax.invert_yaxis()  # Highest correlation at top

        plt.tight_layout()

        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")

        plt.close()

    def create_time_window_plots(
        self,
        analyzer,
        tickers: List[str]
    ) -> None:
        """
        Generate all time-window correlation plots.

        Args:
            analyzer: TimeWindowCorrelationAnalyzer instance
            tickers: List of tickers to plot
        """
        print("\n" + "="*70)
        print("GENERATING TIME-WINDOW VISUALIZATIONS")
        print("="*70 + "\n")

        for ticker in tickers:
            if ticker not in analyzer.correlation_matrices:
                print(f"Skipping {ticker} - no correlation matrix available")
                continue

            print(f"Creating visualizations for {ticker}...")

            # 1. Full correlation heatmap
            print(f"  1. Time-window correlation heatmap...")
            corr_matrix = analyzer.correlation_matrices[ticker]
            self.plot_time_window_heatmap(
                corr_matrix,
                ticker=ticker,
                filename=f'timewindow_heatmap_{ticker}.png',
                annotate=False  # Too many cells to annotate
            )

            # 2. Top correlations bar chart
            print(f"  2. Top correlations bar chart...")
            top_corr = analyzer.get_strongest_correlations(ticker, top_n=20)
            if not top_corr.empty:
                self.plot_time_window_top_correlations(
                    top_corr,
                    ticker=ticker,
                    top_n=20,
                    filename=f'timewindow_top_{ticker}.png'
                )

        print("\n" + "="*70)
        print(f"All visualizations saved to: {self.output_dir}/")
        print("="*70 + "\n")

    def create_conditional_plots(
        self,
        analyzer,
        tickers: List[str]
    ) -> None:
        """
        Generate all conditional correlation plots (UP and DOWN moves).

        Args:
            analyzer: ConditionalTimeWindowAnalyzer instance
            tickers: List of tickers to plot
        """
        print("\n" + "="*70)
        print("GENERATING CONDITIONAL VISUALIZATIONS")
        print("="*70 + "\n")

        for ticker in tickers:
            # Check if results exist
            if ticker not in analyzer.up_correlations or ticker not in analyzer.down_correlations:
                print(f"Skipping {ticker} - no correlation matrices available")
                continue

            print(f"Creating visualizations for {ticker}...")

            # UP MOVES
            print(f"  1. BIG UP moves (>=+{analyzer.threshold}%) heatmap...")
            corr_up, _, _ = analyzer.up_correlations[ticker]
            if not corr_up.empty:
                self.plot_time_window_heatmap(
                    corr_up,
                    ticker=ticker,
                    title=f"Conditional Correlations: {ticker} (After BIG UP Move >=+{analyzer.threshold}%)",
                    filename=f'conditional_UP_heatmap_{ticker}.png',
                    annotate=False
                )

            print(f"  2. BIG UP moves top correlations...")
            top_up = analyzer.get_strongest_conditional_correlations(ticker, direction='up', top_n=20)
            if not top_up.empty:
                # Rename columns to match expected format for plot_time_window_top_correlations
                top_up_plot = top_up.rename(columns={'predictor_time': 'time1', 'target_time': 'time2'})
                self.plot_time_window_top_correlations(
                    top_up_plot,
                    ticker=ticker,
                    top_n=20,
                    title=f"Top Correlations After BIG UP Move (>=+{analyzer.threshold}%): {ticker}",
                    filename=f'conditional_UP_top_{ticker}.png'
                )

            # DOWN MOVES
            print(f"  3. BIG DOWN moves (<=-{analyzer.threshold}%) heatmap...")
            corr_down, _, _ = analyzer.down_correlations[ticker]
            if not corr_down.empty:
                self.plot_time_window_heatmap(
                    corr_down,
                    ticker=ticker,
                    title=f"Conditional Correlations: {ticker} (After BIG DOWN Move <=-{analyzer.threshold}%)",
                    filename=f'conditional_DOWN_heatmap_{ticker}.png',
                    annotate=False
                )

            print(f"  4. BIG DOWN moves top correlations...")
            top_down = analyzer.get_strongest_conditional_correlations(ticker, direction='down', top_n=20)
            if not top_down.empty:
                # Rename columns to match expected format
                top_down_plot = top_down.rename(columns={'predictor_time': 'time1', 'target_time': 'time2'})
                self.plot_time_window_top_correlations(
                    top_down_plot,
                    ticker=ticker,
                    top_n=20,
                    title=f"Top Correlations After BIG DOWN Move (<=-{analyzer.threshold}%): {ticker}",
                    filename=f'conditional_DOWN_top_{ticker}.png'
                )

            print()

        print("="*70)
        print(f"All visualizations saved to: {self.output_dir}/")
        print("="*70 + "\n")


def main():
    """Example usage."""
    print("This module is meant to be imported.")
    print("See main.py for full pipeline usage.")


if __name__ == '__main__':
    main()
