# SP_bars: Intraday 15-Min Bar Correlation Analysis

A quantitative analysis tool for examining autocorrelation patterns in intraday 15-minute bars for SPY, QQQ, and IWM using Polygon.io data.

## Overview

This project analyzes whether percent changes in 15-minute bars exhibit predictive power for subsequent bars. It computes lag correlations (at 15, 30, 45, and 60-minute intervals) and generates comprehensive visualizations and statistical reports.

**Key Features:**
- Fetches historical intraday data from Polygon.io (Oct 2020 - Present)
- Includes pre-market and after-hours data
- Calculates percent change for each 15-minute bar
- Computes lag correlations (1-4 bars ahead)
- Generates publication-quality visualizations
- Exports results to CSV and Excel formats
- Smart caching to avoid redundant API calls

## Project Structure

```
SP_bars/
├── src/
│   ├── __init__.py
│   ├── data_retrieval.py        # Polygon.io API client
│   ├── preprocessing.py          # Data cleaning & feature engineering
│   ├── correlation_analysis.py   # Correlation computation
│   └── visualization.py          # Plotting & heatmaps
├── data/                          # Cached raw data (auto-generated)
├── output/                        # Results and plots (auto-generated)
├── main.py                        # Main pipeline orchestrator
├── requirements.txt               # Python dependencies
├── .env.example                   # API key template
└── README.md                      # This file
```

## Installation

### Prerequisites
- Python 3.8+
- Polygon.io API key (Unlimited tier recommended for historical data)

### Setup

1. **Clone or download this repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API key**

   Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your Polygon.io API key:
   ```
   POLYGON_API_KEY=your_actual_api_key_here
   ```

   Get your API key from: https://polygon.io/dashboard/api-keys

## Usage

### Basic Usage

Run the complete analysis with default parameters:

```bash
python main.py
```

This will:
1. Fetch 15-min bars for SPY, QQQ, IWM from Oct 1, 2020 to present
2. Calculate percent changes and lag correlations
3. Generate all visualizations
4. Export results to the `output/` directory

### Advanced Options

```bash
python main.py --start-date 2023-01-01 --end-date 2023-12-31 --max-lag 6
```

**Available arguments:**

| Argument | Description | Default |
|----------|-------------|---------|
| `--start-date` | Start date (YYYY-MM-DD) | 2020-10-01 |
| `--end-date` | End date (YYYY-MM-DD) | Today |
| `--tickers` | Tickers to analyze | SPY QQQ IWM |
| `--max-lag` | Max lag (15-min increments) | 4 (60 min) |
| `--no-cache` | Force re-download data | False |
| `--extended-hours` | Include pre/after-market | True |
| `--sessions` | Filter sessions (pre_market, regular, after_hours) | All |
| `--output-dir` | Output directory | output |

**Examples:**

```bash
# Analyze only regular trading hours
python main.py --sessions regular

# Analyze custom date range with longer lags
python main.py --start-date 2022-01-01 --max-lag 8

# Force fresh data download
python main.py --no-cache

# Analyze different tickers
python main.py --tickers SPY DIA TLT
```

## Output Files

After running the analysis, the following files are generated in `output/`:

### Data Files
- **`processed_data.csv`** - Complete processed dataset with lag features
- **`correlation_results.xlsx`** - Multi-sheet workbook with all correlation results
- **`correlation_matrix.csv`** - Correlation matrix (tickers × lags)

### Visualizations
- **`correlation_heatmap.png`** - Heatmap showing correlation decay across tickers
- **`correlation_decay.png`** - Line plot of correlation vs. lag
- **`pct_change_distributions.png`** - Histograms of percent changes
- **`correlation_comparison_lag1.png`** - Bar chart comparing 15-min lag correlations
- **`rolling_correlation_lag1.png`** - Time series of rolling correlation
- **`correlation_by_session.png`** - Session-specific correlations (if applicable)

## Interpretation Guide

### Correlation Values

- **Positive correlation (>0)**: Current bar movement predicts similar future movement (momentum)
- **Negative correlation (<0)**: Current bar movement predicts opposite future movement (mean reversion)
- **Near-zero correlation (~0)**: No predictive relationship (random walk)

### Statistical Significance

Results include p-values to assess significance:
- `***` p < 0.001 (highly significant)
- `**` p < 0.01 (very significant)
- `*` p < 0.05 (significant)

### Typical Findings

In efficient markets, you would expect:
1. **Weak correlations** - Most correlations should be near zero
2. **Rapid decay** - Any correlation should diminish quickly with lag
3. **Session differences** - Pre/after-market may show different patterns than regular hours

## Module Documentation

### data_retrieval.py

**`PolygonClient`** - Interfaces with Polygon.io REST API

Key methods:
- `fetch_aggregates(ticker, start_date, end_date)` - Fetch bars for single ticker
- `fetch_multiple_tickers(tickers, start_date, end_date, cache_dir)` - Batch fetch with caching

Features:
- Automatic pagination for large date ranges
- Rate limiting to respect API constraints
- Progress bars with `tqdm`
- CSV caching to avoid redundant requests

### preprocessing.py

**`DataPreprocessor`** - Handles data transformation

Key methods:
- `calculate_percent_change()` - Compute (close - open) / open × 100
- `add_time_features()` - Extract hour, session, day-of-week
- `create_lagged_features(max_lag)` - Create forward-looking lag columns
- `get_summary_statistics()` - Descriptive stats by ticker

### correlation_analysis.py

**`CorrelationAnalyzer`** - Computes correlations

Key methods:
- `compute_lag_correlations(max_lag, by_ticker, by_session)` - Pearson correlations
- `compute_rolling_correlations(lag, window)` - Time-varying correlations
- `get_correlation_matrix()` - Pivot table for heatmap
- `get_summary_report()` - Formatted text report

### visualization.py

**`CorrelationVisualizer`** - Creates plots

Key methods:
- `plot_correlation_heatmap(matrix)` - Seaborn heatmap
- `plot_correlation_decay(corr_df)` - Line plot of decay
- `plot_rolling_correlation(rolling_df)` - Time series plot
- `create_all_plots(processed_df, analyzer)` - Generate all standard plots

## Performance Considerations

### Data Volume
- SPY/QQQ/IWM from Oct 2020 to present: ~400K bars total
- Each ticker: ~130K bars (~4 years × ~252 days × ~26 bars/day)
- Extended hours increases volume by ~30-40%

### API Limits
- Polygon.io Unlimited tier: No rate limits (in practice, ~1000 req/min)
- Script includes 100ms delay between requests (well within limits)
- First run downloads all data; subsequent runs use cache

### Caching
- Raw data cached in `data/` directory as CSV files
- Cache key: `{ticker}_{start_date}_{end_date}_15min.csv`
- Delete cache files to force re-download

### Runtime
- First run (with download): 5-10 minutes
- Subsequent runs (using cache): 30-60 seconds

## Troubleshooting

### "Polygon API key not found"
- Ensure `.env` file exists in project root
- Verify `POLYGON_API_KEY=your_key` is set correctly
- Check for typos or extra spaces

### "No data returned for ticker"
- Verify ticker symbol is correct
- Check date range is valid (markets closed on weekends/holidays)
- Ensure Polygon.io subscription includes historical data

### Import errors
- Run `pip install -r requirements.txt`
- Verify Python version >= 3.8

### Memory issues
- Reduce date range with `--start-date` and `--end-date`
- Reduce `--max-lag` value
- Filter to specific sessions with `--sessions regular`

## Scientific Notes

### Autocorrelation in Financial Data

**Efficient Market Hypothesis (EMH)** suggests price changes should be uncorrelated (random walk). However, microstructure effects can introduce short-term autocorrelation:

1. **Bid-ask bounce** - Creates negative autocorrelation at very short lags
2. **Momentum/herding** - Can create positive autocorrelation intraday
3. **Liquidity shocks** - Temporary impact that mean-reverts

### Intraday vs. Daily

Intraday correlations differ from daily returns:
- Higher noise-to-signal ratio
- Microstructure effects dominate
- Session-specific patterns (open/close volatility)

### Multiple Testing Concern

When computing many correlations, some will appear significant by chance. Consider:
- Bonferroni correction for family-wise error rate
- Focus on consistent patterns across tickers
- Economic significance vs. statistical significance

## Contributing

This is a research/analysis tool. Feel free to:
- Add new ETFs or assets
- Implement additional correlation metrics (Spearman, Kendall)
- Add volatility-adjusted correlations
- Incorporate volume or spread data

## License

This project is provided as-is for educational and research purposes.

## Disclaimer

This tool is for research and educational purposes only. Past correlations do not guarantee future results. Do not use this for trading decisions without thorough validation and risk management.

## References

- Polygon.io API Documentation: https://polygon.io/docs/stocks
- Pandas Time Series Analysis: https://pandas.pydata.org/docs/user_guide/timeseries.html
- Market Microstructure Theory: O'Hara, M. (1995). *Market Microstructure Theory*

## Contact & Support

For issues, questions, or suggestions:
- Check Polygon.io documentation for API-related questions
- Review the code comments for implementation details
- Consult the scientific literature on market microstructure

---

**Built with:** Python, pandas, numpy, matplotlib, seaborn, requests

**Data source:** Polygon.io

**Author:** Quantitative Analysis Pipeline

**Version:** 1.0.0
