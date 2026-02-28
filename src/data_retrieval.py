"""
Data Retrieval Module - Polygon.io API Client

This module handles fetching historical intraday 15-minute bars from Polygon.io,
including pre-market and after-hours data.
"""

import os
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
import pandas as pd
from tqdm import tqdm


class PolygonClient:
    """Client for interacting with Polygon.io REST API."""

    BASE_URL = "https://api.polygon.io"
    BARS_PER_REQUEST = 50000  # Polygon.io limit
    RATE_LIMIT_DELAY = 0.1  # 100ms between requests (well under Unlimited tier limits)

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Polygon client.

        Args:
            api_key: Polygon.io API key. If None, reads from POLYGON_API_KEY env var.
        """
        self.api_key = api_key or os.getenv('POLYGON_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Polygon API key not found. Set POLYGON_API_KEY environment variable "
                "or pass api_key parameter."
            )
        self.session = requests.Session()
        self.session.headers.update({'Authorization': f'Bearer {self.api_key}'})

    def fetch_aggregates(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        multiplier: int = 15,
        timespan: str = 'minute',
        extended_hours: bool = True
    ) -> pd.DataFrame:
        """
        Fetch aggregate bars for a ticker.

        Args:
            ticker: Stock ticker symbol (e.g., 'SPY')
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            multiplier: Size of timespan multiplier (default: 15 for 15-minute bars)
            timespan: Size of time window ('minute', 'hour', 'day')
            extended_hours: Include pre-market and after-hours data

        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume, vwap
        """
        endpoint = f"/v2/aggs/ticker/{ticker}/range/{multiplier}/{timespan}/{start_date}/{end_date}"
        params = {
            'adjusted': 'true',
            'sort': 'asc',
            'limit': self.BARS_PER_REQUEST
        }

        all_results = []
        next_url = None

        # Progress bar
        pbar = tqdm(desc=f"Fetching {ticker}", unit=" requests", leave=True)

        while True:
            try:
                if next_url:
                    # Use the next_url directly (already includes full URL)
                    response = self.session.get(next_url)
                else:
                    url = f"{self.BASE_URL}{endpoint}"
                    response = self.session.get(url, params=params)

                response.raise_for_status()
                data = response.json()

                # Check for results
                if 'results' in data and data['results']:
                    all_results.extend(data['results'])
                    pbar.update(1)
                    pbar.set_postfix({'bars': len(all_results)})

                # Check for pagination
                next_url = data.get('next_url')
                if not next_url:
                    break

                # Rate limiting
                time.sleep(self.RATE_LIMIT_DELAY)

            except requests.exceptions.RequestException as e:
                pbar.close()
                raise RuntimeError(f"Error fetching data for {ticker}: {e}")

        pbar.close()

        if not all_results:
            print(f"Warning: No data returned for {ticker} between {start_date} and {end_date}")
            return pd.DataFrame()

        # Convert to DataFrame
        df = pd.DataFrame(all_results)

        # Rename columns to standard format
        column_mapping = {
            't': 'timestamp',
            'o': 'open',
            'h': 'high',
            'l': 'low',
            'c': 'close',
            'v': 'volume',
            'vw': 'vwap',
            'n': 'transactions'
        }
        df = df.rename(columns=column_mapping)

        # Convert timestamp from milliseconds to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms', utc=True)
        df['timestamp'] = df['timestamp'].dt.tz_convert('America/New_York')

        # Add ticker column
        df['ticker'] = ticker

        # Sort by timestamp
        df = df.sort_values('timestamp').reset_index(drop=True)

        # Filter extended hours if needed
        if not extended_hours:
            df = self._filter_regular_hours(df)

        print(f"[OK] Fetched {len(df):,} bars for {ticker} ({df['timestamp'].min()} to {df['timestamp'].max()})")

        return df

    def _filter_regular_hours(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Filter DataFrame to only include regular trading hours (9:30 AM - 4:00 PM ET).

        Args:
            df: DataFrame with timestamp column

        Returns:
            Filtered DataFrame
        """
        df = df.copy()
        df['time'] = df['timestamp'].dt.time
        market_open = pd.Timestamp('09:30:00').time()
        market_close = pd.Timestamp('16:00:00').time()

        mask = (df['time'] >= market_open) & (df['time'] < market_close)
        return df[mask].drop(columns=['time']).reset_index(drop=True)

    def fetch_multiple_tickers(
        self,
        tickers: List[str],
        start_date: str,
        end_date: str,
        cache_dir: Optional[str] = None,
        **kwargs
    ) -> pd.DataFrame:
        """
        Fetch data for multiple tickers and combine into single DataFrame.

        Args:
            tickers: List of ticker symbols
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            cache_dir: Directory to cache CSV files (optional)
            **kwargs: Additional arguments passed to fetch_aggregates()

        Returns:
            Combined DataFrame with all tickers
        """
        all_data = []

        for ticker in tickers:
            # Check cache
            if cache_dir:
                os.makedirs(cache_dir, exist_ok=True)
                cache_file = os.path.join(
                    cache_dir,
                    f"{ticker}_{start_date}_{end_date}_15min.csv"
                )

                if os.path.exists(cache_file):
                    print(f"Loading {ticker} from cache: {cache_file}")
                    df = pd.read_csv(cache_file, parse_dates=['timestamp'])
                    df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True).dt.tz_convert('America/New_York')
                    all_data.append(df)
                    continue

            # Fetch from API
            df = self.fetch_aggregates(ticker, start_date, end_date, **kwargs)

            if not df.empty:
                all_data.append(df)

                # Save to cache
                if cache_dir:
                    df.to_csv(cache_file, index=False)
                    print(f"Cached to: {cache_file}")

        if not all_data:
            raise ValueError("No data retrieved for any ticker")

        # Combine all DataFrames
        combined = pd.concat(all_data, ignore_index=True)
        combined = combined.sort_values(['ticker', 'timestamp']).reset_index(drop=True)

        print(f"\n[OK] Total bars retrieved: {len(combined):,}")
        print(f"[OK] Date range: {combined['timestamp'].min()} to {combined['timestamp'].max()}")

        return combined


def main():
    """Example usage of PolygonClient."""
    from dotenv import load_dotenv
    load_dotenv()

    client = PolygonClient()

    # Fetch 15-minute bars for SPY, QQQ, IWM
    tickers = ['SPY', 'QQQ', 'IWM']
    start_date = '2020-10-01'
    end_date = datetime.now().strftime('%Y-%m-%d')

    df = client.fetch_multiple_tickers(
        tickers=tickers,
        start_date=start_date,
        end_date=end_date,
        cache_dir='data',
        extended_hours=True
    )

    print("\nSample data:")
    print(df.head(10))
    print(f"\nShape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")


if __name__ == '__main__':
    main()
