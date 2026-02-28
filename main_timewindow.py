"""
Time-Window Correlation Analysis Pipeline

Analyzes correlations between specific time-of-day windows (e.g., 9:00 AM vs 1:30 PM)
for SPY, QQQ, and IWM using cached 15-minute bar data.

Usage:
    python main_timewindow.py [--start-time HH:MM] [--end-time HH:MM] [--tickers TICKER ...]
"""

import argparse
import os
from datetime import datetime
from dotenv import load_dotenv

from src.data_retrieval import PolygonClient
from src.preprocessing import DataPreprocessor
from src.time_window_correlation import TimeWindowCorrelationAnalyzer
from src.visualization import CorrelationVisualizer


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Analyze time-window correlations for intraday 15-minute bars"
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
        '--start-time',
        type=str,
        default='08:30',
        help='Start time in HH:MM format (default: 08:30)'
    )

    parser.add_argument(
        '--end-time',
        type=str,
        default='16:00',
        help='End time in HH:MM format (default: 16:00)'
    )

    parser.add_argument(
        '--tickers',
        type=str,
        nargs='+',
        default=['SPY', 'QQQ', 'IWM'],
        help='List of tickers to analyze (default: SPY QQQ IWM)'
    )

    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Force re-download data (ignore cache)'
    )

    parser.add_argument(
        '--output-dir',
        type=str,
        default='output',
        help='Directory for output files (default: output)'
    )

    parser.add_argument(
        '--top-n',
        type=int,
        default=20,
        help='Number of top correlations to display (default: 20)'
    )

    return parser.parse_args()


def main():
    """Main execution pipeline."""

    # ASCII art banner
    print("\n" + "="*70)
    print("""
     _____ _____     ____
    / ____|  __ \   |  _    | (___ | |__) |  | |_) | __ _ _ __ ___
    \___ \|  ___/   |  _ < / _` | '__/ __|
    ____) | |       | |_) | (_| | |  \__ \\
   |_____/|_|       |____/ \__,_|_|  |___/

   Time-Window Correlation Analysis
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
    print(f"  Time window: {args.start_time} - {args.end_time}")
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
        extended_hours=True  # Fetch all data, we'll filter in preprocessing
    )

    print(f"\nRaw data shape: {raw_data.shape}")

    # =========================================================================
    # STEP 2: PREPROCESSING
    # =========================================================================
    print("\n" + "="*70)
    print("STEP 2: PREPROCESSING")
    print("="*70 + "\n")

    print("Calculating percent changes...")
    preprocessor = DataPreprocessor(raw_data)
    preprocessor.calculate_percent_change()
    preprocessor.add_time_features()

    processed_data = preprocessor.get_processed_data()

    print(f"\nProcessed data shape: {processed_data.shape}")
    print(f"Columns: {processed_data.columns.tolist()}")

    # Save processed data
    os.makedirs(args.output_dir, exist_ok=True)
    processed_file = os.path.join(args.output_dir, 'timewindow_processed_data.csv')
    processed_data.to_csv(processed_file, index=False)
    print(f"\nSaved processed data to: {processed_file}")

    # =========================================================================
    # STEP 3: TIME-WINDOW CORRELATION ANALYSIS
    # =========================================================================
    print("\n" + "="*70)
    print("STEP 3: TIME-WINDOW CORRELATION ANALYSIS")
    print("="*70 + "\n")

    # Initialize analyzer
    analyzer = TimeWindowCorrelationAnalyzer(
        processed_data,
        start_time=args.start_time,
        end_time=args.end_time
    )

    # Compute correlations for all tickers
    results = analyzer.compute_all_tickers(tickers=args.tickers)

    # Print summary for each ticker
    print("\n" + "="*70)
    print("CORRELATION ANALYSIS SUMMARY")
    print("="*70)

    for ticker in args.tickers:
        if ticker in results:
            analyzer.print_summary(ticker, top_n=args.top_n)

    # Export results
    analyzer.export_results(output_dir=args.output_dir)

    # =========================================================================
    # STEP 4: VISUALIZATION
    # =========================================================================
    visualizer = CorrelationVisualizer(output_dir=args.output_dir)
    visualizer.create_time_window_plots(analyzer, tickers=args.tickers)

    # =========================================================================
    # COMPLETION
    # =========================================================================
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE!")
    print("="*70)
    print(f"\nAll results saved to: {os.path.abspath(args.output_dir)}/")
    print("\nGenerated files:")
    print("  - timewindow_processed_data.csv")

    for ticker in args.tickers:
        print(f"\n  {ticker}:")
        print(f"    - timewindow_corr_{ticker}.csv")
        print(f"    - timewindow_pvalues_{ticker}.csv")
        print(f"    - timewindow_top_correlations_{ticker}.csv")
        print(f"    - timewindow_heatmap_{ticker}.png")
        print(f"    - timewindow_top_{ticker}.png")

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
