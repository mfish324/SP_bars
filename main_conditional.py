"""
Conditional Time-Window Correlation Analysis Pipeline

Analyzes correlations between time windows, but ONLY for days where the predictor
window shows a significant move (>=0.3%). Separate analysis for BIG UP vs BIG DOWN moves.

Usage:
    python main_conditional.py [--threshold 0.3] [--start-time HH:MM] [--end-time HH:MM]
"""

import argparse
import os
from datetime import datetime
from dotenv import load_dotenv

from src.data_retrieval import PolygonClient
from src.preprocessing import DataPreprocessor
from src.time_window_conditional import ConditionalTimeWindowAnalyzer
from src.visualization import CorrelationVisualizer


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Analyze conditional time-window correlations for significant moves"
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
        '--threshold',
        type=float,
        default=0.3,
        help='Minimum percent change threshold for predictor (default: 0.3)'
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

   CONDITIONAL Time-Window Correlation Analysis
   (Only BIG MOVES >= threshold)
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
    print(f"  Threshold: >={args.threshold}% (absolute value)")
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

    # Save processed data
    os.makedirs(args.output_dir, exist_ok=True)
    processed_file = os.path.join(args.output_dir, 'conditional_processed_data.csv')
    processed_data.to_csv(processed_file, index=False)
    print(f"Saved processed data to: {processed_file}")

    # =========================================================================
    # STEP 3: CONDITIONAL CORRELATION ANALYSIS
    # =========================================================================
    print("\n" + "="*70)
    print("STEP 3: CONDITIONAL TIME-WINDOW CORRELATION ANALYSIS")
    print("="*70 + "\n")

    # Initialize conditional analyzer
    analyzer = ConditionalTimeWindowAnalyzer(
        processed_data,
        threshold=args.threshold,
        start_time=args.start_time,
        end_time=args.end_time
    )

    # Compute conditional correlations for all tickers
    results = analyzer.compute_all_tickers(tickers=args.tickers)

    # Print summaries
    print("\n" + "="*70)
    print("CONDITIONAL CORRELATION ANALYSIS SUMMARY")
    print("="*70)

    for ticker in args.tickers:
        if ticker in results:
            # UP moves summary
            analyzer.print_summary(ticker, direction='up', top_n=args.top_n)

            # DOWN moves summary
            analyzer.print_summary(ticker, direction='down', top_n=args.top_n)

    # Export results
    analyzer.export_results(output_dir=args.output_dir)

    # =========================================================================
    # STEP 4: VISUALIZATION
    # =========================================================================
    visualizer = CorrelationVisualizer(output_dir=args.output_dir)
    visualizer.create_conditional_plots(analyzer, tickers=args.tickers)

    # =========================================================================
    # COMPLETION
    # =========================================================================
    print("\n" + "="*70)
    print("CONDITIONAL ANALYSIS COMPLETE!")
    print("="*70)
    print(f"\nAll results saved to: {os.path.abspath(args.output_dir)}/")
    print("\nGenerated files:")
    print("  - conditional_processed_data.csv")

    for ticker in args.tickers:
        print(f"\n  {ticker} - BIG UP MOVES (>={args.threshold}%):")
        print(f"    - conditional_UP_corr_{ticker}.csv")
        print(f"    - conditional_UP_pvalues_{ticker}.csv")
        print(f"    - conditional_UP_counts_{ticker}.csv")
        print(f"    - conditional_UP_top_{ticker}.csv")
        print(f"    - conditional_UP_heatmap_{ticker}.png")
        print(f"    - conditional_UP_top_{ticker}.png")

        print(f"\n  {ticker} - BIG DOWN MOVES (<=-{args.threshold}%):")
        print(f"    - conditional_DOWN_corr_{ticker}.csv")
        print(f"    - conditional_DOWN_pvalues_{ticker}.csv")
        print(f"    - conditional_DOWN_counts_{ticker}.csv")
        print(f"    - conditional_DOWN_top_{ticker}.csv")
        print(f"    - conditional_DOWN_heatmap_{ticker}.png")
        print(f"    - conditional_DOWN_top_{ticker}.png")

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
