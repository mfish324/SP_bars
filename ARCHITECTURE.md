# Project Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│                         main.py (CLI)                            │
└─────────────────────────────────────────────────────────────────┘
                               │
                               │ orchestrates
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                        ANALYSIS PIPELINE                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Data        │  │  Preprocess  │  │  Correlation │          │
│  │  Retrieval   │─▶│  Transform   │─▶│  Analysis    │          │
│  │              │  │              │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         │                                     │                  │
│         │                                     │                  │
│         ▼                                     ▼                  │
│  ┌──────────────┐                    ┌──────────────┐          │
│  │    Cache     │                    │ Visualization│          │
│  │   (CSV)      │                    │   & Export   │          │
│  └──────────────┘                    └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                       EXTERNAL SERVICES                          │
│                      Polygon.io REST API                         │
└─────────────────────────────────────────────────────────────────┘
```

## Module Dependencies

```
main.py
  │
  ├─▶ data_retrieval.py
  │     └─▶ Polygon.io API
  │
  ├─▶ preprocessing.py
  │     └─▶ data_retrieval (output)
  │
  ├─▶ correlation_analysis.py
  │     └─▶ preprocessing (output)
  │
  └─▶ visualization.py
        └─▶ correlation_analysis (results)
```

## Data Flow

```
┌──────────────┐
│ Polygon.io   │
│   REST API   │
└──────┬───────┘
       │ HTTP GET requests
       │ 15-min aggregates
       ▼
┌──────────────┐
│ data_        │  Raw OHLCV data
│ retrieval.py │  [timestamp, open, high, low, close, volume]
└──────┬───────┘
       │ cache to CSV
       ▼
┌──────────────┐
│ data/        │  ticker_startdate_enddate_15min.csv
│ (cache)      │  [reused on subsequent runs]
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ preprocess   │  Percent changes + lagged features
│ ing.py       │  [pct_change, pct_change_lag1..4, session, hour]
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ correlation_ │  Pearson correlations + p-values
│ analysis.py  │  [ticker, lag, correlation, p_value, n_samples]
└──────┬───────┘
       │
       ├─▶ visualization.py ─▶ output/*.png
       │
       └─▶ export ─▶ output/*.csv, *.xlsx
```

## Key Classes & Responsibilities

### PolygonClient (data_retrieval.py)
**Purpose:** Interface with Polygon.io REST API

**Responsibilities:**
- Authenticate with API key
- Fetch historical 15-min aggregates
- Handle pagination for large date ranges
- Implement rate limiting
- Cache responses to disk

**Key Methods:**
- `fetch_aggregates(ticker, start_date, end_date)` → DataFrame
- `fetch_multiple_tickers(tickers, ...)` → DataFrame

### DataPreprocessor (preprocessing.py)
**Purpose:** Transform raw OHLCV data into analysis-ready format

**Responsibilities:**
- Calculate percent change per bar
- Create time-based features (hour, day, session)
- Generate lagged features for correlation
- Handle missing/invalid data
- Compute summary statistics

**Key Methods:**
- `calculate_percent_change()` → self
- `add_time_features()` → self
- `create_lagged_features(max_lag)` → self
- `get_processed_data()` → DataFrame

### CorrelationAnalyzer (correlation_analysis.py)
**Purpose:** Compute lag correlations and statistical tests

**Responsibilities:**
- Calculate Pearson correlations between bars
- Group by ticker and/or session
- Compute rolling correlations over time
- Generate correlation matrices
- Perform significance testing
- Export results

**Key Methods:**
- `compute_lag_correlations(max_lag, by_ticker, by_session)` → DataFrame
- `compute_rolling_correlations(lag, window)` → DataFrame
- `get_correlation_matrix()` → DataFrame
- `get_summary_report()` → str

### CorrelationVisualizer (visualization.py)
**Purpose:** Generate publication-quality plots

**Responsibilities:**
- Create heatmaps of correlation matrices
- Plot correlation decay curves
- Visualize rolling correlations
- Show distribution of percent changes
- Compare tickers and sessions
- Export high-resolution PNGs

**Key Methods:**
- `plot_correlation_heatmap(matrix)` → PNG
- `plot_correlation_decay(corr_df)` → PNG
- `plot_rolling_correlation(rolling_df)` → PNG
- `create_all_plots(processed_df, analyzer)` → multiple PNGs

## Configuration & Environment

### Environment Variables (.env)
```
POLYGON_API_KEY=your_api_key_here
```

### Command-Line Arguments
```
--start-date      Start date (YYYY-MM-DD)
--end-date        End date (YYYY-MM-DD)
--tickers         List of tickers to analyze
--max-lag         Maximum lag (15-min increments)
--no-cache        Force re-download
--extended-hours  Include pre/after-market
--sessions        Filter to specific sessions
--output-dir      Output directory path
```

## Output Schema

### processed_data.csv
```
timestamp, ticker, open, high, low, close, volume, vwap,
pct_change, hour, minute, day_of_week, date, session,
pct_change_lag1, pct_change_lag2, pct_change_lag3, pct_change_lag4
```

### correlation_results (Excel sheets)
**Matrix sheet:**
```
ticker, 15min, 30min, 45min, 60min
```

**by_ticker sheet:**
```
group, lag, lag_minutes, correlation, p_value, n_samples, significant, ticker
```

**by_session sheet:**
```
group, lag, lag_minutes, correlation, p_value, n_samples, significant, ticker, session
```

## Performance Characteristics

### Time Complexity
- **Data retrieval:** O(n) where n = number of API requests
- **Preprocessing:** O(m × k) where m = rows, k = lags
- **Correlation:** O(m × t × l) where t = tickers, l = lags
- **Visualization:** O(t × l) for static plots

### Space Complexity
- **Raw data:** ~400K rows × 8 cols = ~25MB in memory
- **Processed data:** ~400K rows × 18 cols = ~50MB in memory
- **Cached CSV:** ~30MB per ticker on disk

### Scaling Considerations
- API requests are bottleneck (rate-limited)
- Memory usage scales linearly with date range
- Cached data avoids redundant API calls
- Parallel ticker downloads possible (not implemented)

## Error Handling Strategy

### Levels of Error Handling

1. **API Level** (data_retrieval.py)
   - Network timeouts → retry with exponential backoff
   - Authentication errors → fail fast with clear message
   - Rate limiting → automatic delay insertion

2. **Data Level** (preprocessing.py)
   - Missing bars → log warning, continue
   - Invalid percent changes → remove rows, log count
   - NaN/Inf values → replace or remove

3. **Analysis Level** (correlation_analysis.py)
   - Insufficient samples → skip correlation, log warning
   - Numerical instability → use robust methods (scipy)

4. **Visualization Level** (visualization.py)
   - Missing data → skip plot, continue with others
   - Rendering errors → log error, continue pipeline

## Testing Strategy

### Unit Tests (not implemented, recommendations)
- Test each module independently
- Mock Polygon.io API responses
- Test edge cases (empty data, single bar, etc.)

### Integration Tests
- `test_setup.py` verifies:
  - Package installation
  - API key configuration
  - API connectivity
  - Directory structure

### Manual Testing
- Run with small date range first
- Verify output files generated
- Inspect plots for correctness

## Extension Points

### Adding New Metrics
1. Add calculation in `preprocessing.py`
2. Add correlation method in `correlation_analysis.py`
3. Add visualization in `visualization.py`

### Adding New Assets
1. Update `--tickers` argument
2. Ensure Polygon.io subscription includes data
3. No code changes needed

### Adding New Time Windows
1. Update `multiplier` in `fetch_aggregates()`
2. Adjust lag interpretation in correlation analysis
3. Update visualization labels

### Adding New Analyses
1. Create new module in `src/`
2. Import in `main.py`
3. Add to pipeline after correlation step

## Security Considerations

- API keys stored in `.env` (not committed to git)
- `.gitignore` prevents accidental commits
- No sensitive data in logs or outputs
- Read-only operations (no trading actions)

## Maintenance

### Regular Updates
- Check for new Polygon.io API versions
- Update package versions in `requirements.txt`
- Validate results against known benchmarks

### Cache Management
- Clear `data/` to force refresh
- Consider TTL for cached files (not implemented)
- Monitor disk usage for long date ranges

---

**Architecture Version:** 1.0.0
**Last Updated:** October 2024
**Design Pattern:** Pipeline Architecture (ETL + Analysis)
