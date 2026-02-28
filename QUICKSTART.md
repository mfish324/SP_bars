# Quick Start Guide

Get up and running in 3 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Set Up API Key

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Polygon.io API key:
   ```
   POLYGON_API_KEY=your_actual_key_here
   ```

   Don't have an API key? Get one at: https://polygon.io/dashboard/api-keys

## Step 3: Run the Analysis

```bash
python main.py
```

That's it! The script will:
- ✓ Download ~4 years of 15-min bar data for SPY, QQQ, IWM
- ✓ Calculate percent changes and lag correlations
- ✓ Generate visualizations
- ✓ Export results to `output/` directory

**First run takes 5-10 minutes** (downloading data). Subsequent runs are much faster (~1 minute) using cached data.

## What You'll Get

### In the `output/` directory:

**Data Files:**
- `processed_data.csv` - Full processed dataset
- `correlation_results.xlsx` - All correlation results
- `correlation_matrix.csv` - Correlation matrix

**Visualizations:**
- `correlation_heatmap.png` - Heatmap of correlations
- `correlation_decay.png` - Line plot showing decay
- `pct_change_distributions.png` - Percent change histograms
- `correlation_comparison_lag1.png` - Bar chart comparison
- `rolling_correlation_lag1.png` - Time series of rolling correlation
- `correlation_by_session.png` - Pre-market vs. regular vs. after-hours

## Quick Tips

### Use cached data for faster runs
```bash
python main.py  # Uses cache from previous run
```

### Force fresh data download
```bash
python main.py --no-cache
```

### Analyze specific date range
```bash
python main.py --start-date 2023-01-01 --end-date 2023-12-31
```

### Regular trading hours only
```bash
python main.py --sessions regular
```

### Analyze longer lags (up to 2 hours)
```bash
python main.py --max-lag 8
```

## Need Help?

- Read the full [README.md](README.md) for detailed documentation
- Check that your `.env` file has the correct API key
- Ensure you have Python 3.8 or higher: `python --version`

## Example Output

```
================================================================================
STEP 1: DATA RETRIEVAL
================================================================================

Fetching SPY: 100%|████████████████████| 8 requests [00:02<00:00, 3.2 requests/s]
✓ Fetched 132,456 bars for SPY

Fetching QQQ: 100%|████████████████████| 8 requests [00:02<00:00, 3.1 requests/s]
✓ Fetched 132,441 bars for QQQ

Fetching IWM: 100%|████████████████████| 8 requests [00:02<00:00, 3.2 requests/s]
✓ Fetched 132,438 bars for IWM

✓ Total bars retrieved: 397,335

================================================================================
STEP 2: PREPROCESSING
================================================================================

Step 1: Calculating percent change...
Removed 0 bars with invalid percent change values

Step 2: Adding time features...

Step 3: Keeping all market sessions

Step 4: Creating lagged features (max_lag=4)...
Created 4 lagged features
Removed 12 bars at end of series (no future data)

SUMMARY STATISTICS
--------------------------------------------------------------------------------
              count      mean       std       min       25%       50%  ...
ticker
IWM      132,426.0  0.000529  0.351234 -8.234567 -0.123456  0.000012  ...
QQQ      132,429.0  0.001234  0.412345 -7.654321 -0.134567  0.000123  ...
SPY      132,444.0  0.000876  0.298765 -6.789012 -0.112345  0.000098  ...

================================================================================
Preprocessing complete! Final shape: (397,299, 18)
================================================================================

================================================================================
STEP 3: CORRELATION ANALYSIS
================================================================================

Computing lag correlations by ticker...
✓ Computed 12 correlation values

[... detailed correlation results ...]

================================================================================
GENERATING VISUALIZATIONS
================================================================================

1. Creating correlation heatmap...
Saved: output/correlation_heatmap.png

2. Creating correlation decay plot...
Saved: output/correlation_decay.png

[... more visualizations ...]

================================================================================
ANALYSIS COMPLETE!
================================================================================

All results saved to: C:\Users\matto\projects\SP_bars\output\
```

Happy analyzing! 📊
