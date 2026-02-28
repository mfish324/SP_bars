"""
Main Pipeline Script for Intraday 15-Min Bar Correlation Analysis

This script orchestrates the complete analysis pipeline:
1. Fetch data from Polygon.io
2. Preprocess data (percent change, lagged features)
3. Compute correlations
4. Generate visualizations
5. Export results

Usage:
    python main.py [--start-date YYYY-MM-DD] [--end-date YYYY-MM-DD] [--no-cache]
"""

import argparse
import os
from datetime import datetime
from dotenv import load_dotenv

from src.data_retrieval import PolygonClient
from src.preprocessing import preprocess_pipeline
from src.correlation_analysis import CorrelationAnalyzer
from src.visualization import CorrelationVisualizer


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Analyze 15-minute bar correlations for SPY, QQQ, and IWM"
    )

    parser.add_argument(
        '--start-date',
        type=str,
        default='2020-10-01',
        help='Start date in YYYY-MM-DD format (default: 2020-10-01)'
    )

    parser.add_argument(
        '--end-date',
        type=str,
        default=datetime.now().strftime('%Y-%m-%d'),
        help='End date in YYYY-MM-DD format (default: today)'
    )

    parser.add_argument(
        '--tickers',
        type=str,
        nargs='+',
        default=['SPY', 'QQQ', 'IWM'],
        help='List of tickers to analyze (default: SPY QQQ IWM)'
    )

    parser.add_argument(
        '--max-lag',
        type=int,
        default=4,
        help='Maximum lag in 15-min increments (default: 4 = 60 minutes)'
    )

    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Force re-download data (ignore cache)'
    )

    parser.add_argument(
        '--extended-hours',
        action='store_true',
        default=True,
        help='Include pre-market and after-hours data (default: True)'
    )

    parser.add_argument(
        '--sessions',
        type=str,
        nargs='+',
        default=None,
        help='Filter to specific sessions: pre_market, regular, after_hours (default: all)'
    )

    parser.add_argument(
        '--output-dir',
        type=str,
        default='output',
        help='Directory for output files (default: output)'
    )

    return parser.parse_args()


def main():
    """Main execution pipeline."""

    # ASCII art banner
    print("\n" + "="*70)
    print("""
     _____ _____     ____
    / ____|  __ \   |  _ \
   | (___ | |__) |  | |_) | __ _ _ __ ___
    \___ \|  ___/   |  _ < / _` | '__/ __|
    ____) | |       | |_) | (_| | |  \__ \\
   |_____/|_|       |____/ \__,_|_|  |___/

   15-Minute Intraday Bar Correlation Analysis
   SPY | QQQ | IWM
    """)
    print("="*70 + "\n")

    # Load environment variables
    load_dotenv()

    # Parse arguments
    args = parse_arguments()

    print("Configuration:")
    print(f"  Tickers: {', '.join(args.tickers)}")
    print(f"  Date range: {args.start_date} to {args.end_date}")
    print(f"  Max lag: {args.max_lag} bars ({args.max_lag * 15} minutes)")
    print(f"  Extended hours: {args.extended_hours}")
    print(f"  Sessions filter: {args.sessions or 'All'}")
    print(f"  Output directory: {args.output_dir}")
    print(f"  Cache: {'Disabled' if args.no_cache else 'Enabled'}")
    print()

    # =========================================================================
    # STEP 1: DATA RETRIEVAL
    # =========================================================================
    print("\n" + "="*70)
    print("STEP 1: DATA RETRIEVAL")
    print("="*70 + "\n")

    client = PolygonClient()

    cache_dir = None if args.no_cache else 'data'

    raw_data = client.fetch_multiple_tickers(
        tickers=args.tickers,
        start_date=args.start_date,
        end_date=args.end_date,
        cache_dir=cache_dir,
        extended_hours=args.extended_hours
    )

    print(f"\nRaw data shape: {raw_data.shape}")
    print(f"Columns: {raw_data.columns.tolist()}")

    # =========================================================================
    # STEP 2: PREPROCESSING
    # =========================================================================
    processed_data = preprocess_pipeline(
        df=raw_data,
        max_lag=args.max_lag,
        sessions=args.sessions,
        save_path=os.path.join(args.output_dir, 'processed_data.csv')
    )

    # =========================================================================
    # STEP 3: CORRELATION ANALYSIS
    # =========================================================================
    print("\n" + "="*70)
    print("STEP 3: CORRELATION ANALYSIS")
    print("="*70 + "\n")

    analyzer = CorrelationAnalyzer(processed_data)

    # Compute correlations by ticker
    print("Computing lag correlations by ticker...")
    corr_by_ticker = analyzer.compute_lag_correlations(
        max_lag=args.max_lag,
        by_ticker=True,
        by_session=False
    )
    print(f"[OK] Computed {len(corr_by_ticker)} correlation values")

    # Compute correlations by ticker and session (if not filtered)
    if args.sessions is None:
        print("\nComputing lag correlations by ticker and session...")
        corr_by_session = analyzer.compute_lag_correlations(
            max_lag=args.max_lag,
            by_ticker=True,
            by_session=True
        )
        print(f"[OK] Computed {len(corr_by_session)} correlation values")

    # Print summary report
    summary = analyzer.get_summary_report(max_lag=args.max_lag)
    print(summary)

    # Export results
    print("Exporting correlation results...")
    analyzer.export_results(args.output_dir)

    # =========================================================================
    # STEP 4: VISUALIZATION
    # =========================================================================
    visualizer = CorrelationVisualizer(output_dir=args.output_dir)
    visualizer.create_all_plots(processed_data, analyzer)

    # =========================================================================
    # COMPLETION
    # =========================================================================
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE!")
    print("="*70)
    print(f"\nAll results saved to: {os.path.abspath(args.output_dir)}/")
    print("\nGenerated files:")
    print("  - processed_data.csv")
    print("  - correlation_results.xlsx")
    print("  - correlation_matrix.csv")
    print("  - correlation_heatmap.png")
    print("  - correlation_decay.png")
    print("  - pct_change_distributions.png")
    print("  - correlation_comparison_lag1.png")
    print("  - rolling_correlation_lag1.png")
    if args.sessions is None:
        print("  - correlation_by_session.png")
    print("\n" + "="*70 + "\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user.")
    except Exception as e:
        print(f"\n\nERROR: {e}")
        import traceback
        traceback.print_exc()
