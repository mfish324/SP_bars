"""
Quick test to verify the correlation matrix fix.

This creates a small synthetic dataset and tests the correlation analysis.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add src to path
import sys
sys.path.insert(0, 'src')

from preprocessing import DataPreprocessor
from correlation_analysis import CorrelationAnalyzer


def create_test_data(n_bars=1000):
    """Create synthetic test data."""
    print("Creating synthetic test data...")

    data = []
    base_time = datetime(2023, 1, 1, 9, 30)

    for ticker in ['SPY', 'QQQ', 'IWM']:
        for i in range(n_bars):
            timestamp = base_time + timedelta(minutes=15*i)
            open_price = 100 + np.random.randn() * 0.5
            close_price = open_price + np.random.randn() * 0.5

            data.append({
                'timestamp': timestamp,
                'ticker': ticker,
                'open': open_price,
                'high': max(open_price, close_price) + abs(np.random.randn() * 0.1),
                'low': min(open_price, close_price) - abs(np.random.randn() * 0.1),
                'close': close_price,
                'volume': np.random.randint(1000000, 10000000),
                'vwap': (open_price + close_price) / 2
            })

    df = pd.DataFrame(data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    print(f"[OK] Created {len(df)} rows")
    return df


def test_preprocessing(df):
    """Test preprocessing module."""
    print("\nTesting preprocessing...")

    preprocessor = DataPreprocessor(df)
    preprocessor.calculate_percent_change()
    preprocessor.add_time_features()
    preprocessor.create_lagged_features(max_lag=4)

    processed_df = preprocessor.get_processed_data()
    print(f"[OK] Preprocessed data shape: {processed_df.shape}")
    print(f"[OK] Columns: {processed_df.columns.tolist()}")

    return processed_df


def test_correlation_analysis(df):
    """Test correlation analysis module."""
    print("\nTesting correlation analysis...")

    analyzer = CorrelationAnalyzer(df)

    # Test 1: Compute correlations by ticker
    print("  1. Computing correlations by ticker...")
    corr_df = analyzer.compute_lag_correlations(max_lag=4, by_ticker=True, by_session=False)
    print(f"     [OK] Computed {len(corr_df)} correlation values")
    print(f"     [OK] Columns: {corr_df.columns.tolist()}")

    # Test 2: Get correlation matrix (this was the failing part)
    print("  2. Creating correlation matrix...")
    try:
        matrix = analyzer.get_correlation_matrix(max_lag=4)
        print(f"     [OK] Matrix shape: {matrix.shape}")
        print(f"     [OK] Matrix index: {matrix.index.tolist()}")
        print(f"     [OK] Matrix columns: {matrix.columns.tolist()}")
        print("\n     Correlation Matrix:")
        print(matrix.to_string())
    except Exception as e:
        print(f"     [X] FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Test 3: Compare tickers
    print("\n  3. Comparing tickers at lag 1...")
    comparison = analyzer.compare_tickers(lag=1)
    print(f"     [OK] Comparison shape: {comparison.shape}")
    print(comparison.to_string())

    return True


def main():
    """Run all tests."""
    print("="*60)
    print("CORRELATION ANALYSIS FIX VERIFICATION")
    print("="*60 + "\n")

    # Create test data
    df = create_test_data(n_bars=1000)

    # Test preprocessing
    processed_df = test_preprocessing(df)

    # Test correlation analysis
    success = test_correlation_analysis(processed_df)

    print("\n" + "="*60)
    if success:
        print("[OK] ALL TESTS PASSED!")
        print("\nThe fix is working correctly. You can now run:")
        print("  python main.py")
    else:
        print("[X] TESTS FAILED")
        print("\nPlease check the error messages above.")
    print("="*60 + "\n")

    return 0 if success else 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
