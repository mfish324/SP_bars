# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SP_bars is a quantitative analysis tool that examines autocorrelation patterns in intraday 15-minute bars for SPY, QQQ, and IWM ETFs using Polygon.io data. It computes lag correlations and generates visualizations and statistical reports.

## Setup & Environment

- Python virtual environment: `SPvenv/` (activate before running)
- API key: set `POLYGON_API_KEY` in `.env` (see `.env.example`)
- Install deps: `pip install -r requirements.txt`
- Key dependencies: pandas, numpy, matplotlib, seaborn, requests, scipy, tqdm, python-dotenv, openpyxl

## Running the Analysis

```bash
# Main lag-correlation pipeline (default: SPY/QQQ/IWM, Oct 2020–present)
python main.py

# With options
python main.py --start-date 2023-01-01 --end-date 2023-12-31 --max-lag 6 --no-cache

# Time-window analysis (correlation between specific times of day)
python main_timewindow.py --start-time 09:30 --end-time 13:30

# Conditional analysis (only significant moves >= threshold)
python main_conditional.py --threshold 0.3
```

## Verification & Testing

```bash
# Verify setup (packages, API key, connectivity)
python test_setup.py

# Test correlation logic with synthetic data
python test_fix.py
```

There is no formal test suite or test runner. Tests are standalone scripts.

## Architecture

Pipeline architecture (ETL + Analysis) with four core modules in `src/`:

1. **`data_retrieval.py`** — `PolygonClient`: fetches 15-min OHLCV bars from Polygon.io REST API with pagination, rate limiting (100ms delay), and CSV caching to `data/`
2. **`preprocessing.py`** — `DataPreprocessor` + `preprocess_pipeline()`: calculates percent change per bar, adds time features (hour, session, day-of-week), creates forward-looking lagged features
3. **`correlation_analysis.py`** — `CorrelationAnalyzer`: computes Pearson lag correlations with p-values, rolling correlations, correlation matrices; exports to CSV/Excel
4. **`visualization.py`** — `CorrelationVisualizer`: generates heatmaps, decay plots, distribution histograms, session comparisons as PNGs

Additional analysis modules:
- **`time_window_correlation.py`** — `TimeWindowCorrelationAnalyzer`: correlations between specific time-of-day windows (used by `main_timewindow.py`)
- **`time_window_conditional.py`** — `ConditionalTimeWindowAnalyzer`: conditional correlations filtered to significant moves (used by `main_conditional.py`)
- **`utils.py`** — shared utilities

Data flows: Polygon API → `data/` (CSV cache) → preprocessing → correlation analysis → `output/` (CSVs, Excel, PNGs)

## Key Patterns

- Each `main*.py` is an independent pipeline entry point that orchestrates the full workflow
- `preprocessing.py` exports both a class (`DataPreprocessor`) and a convenience function (`preprocess_pipeline`); `main.py` uses the function, other mains use the class directly
- Raw data is cached as `data/{ticker}_{start}_{end}_15min.csv`; use `--no-cache` to force re-download
- All output goes to `output/` by default (configurable via `--output-dir`)

## User Preferences

- Do NOT use Docker. Prefer native/local installations.
