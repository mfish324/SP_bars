# Predictive Correlation Analysis - Results Summary

This directory contains a complete intraday correlation analysis system for SPY, QQQ, and IWM using Polygon.io data.

---

## 📊 Quick Start: Where to Begin

### **1. Start Here: Strategy Document**
📄 **[Predictive_Correlation_Strategy.pdf](output/Predictive_Correlation_Strategy.pdf)** (73 KB)
- **2-page executive summary** with key tradeable insights
- Top predictive signals for each ticker
- 4 core trading strategies with risk management
- Color-coded visualizations and statistics

### **2. Learn to Read the Data**
📄 **[How_To_Read_Correlations_Visual_Guide.pdf](output/How_To_Read_Correlations_Visual_Guide.pdf)** (104 KB)
- **4-page visual guide** with examples and flowcharts
- How to interpret correlation values (r, p-values, sample sizes)
- Step-by-step instructions for reading CSV files and heatmaps
- Real trading examples (wins and losses)

📄 **[HOW_TO_READ_RESULTS.md](HOW_TO_READ_RESULTS.md)**
- **Comprehensive text guide** with detailed explanations
- Quick reference cheat sheets
- Trading decision flowcharts
- FAQ section

---

## 📁 Output Files Structure

### **CSV Files** (Data Tables)

For each ticker (SPY, QQQ, IWM) and direction (UP, DOWN), you'll find:

| File Pattern | Contains | Use For |
|-------------|----------|---------|
| `conditional_UP_top_{TICKER}.csv` | **⭐ START HERE** - Top 20 correlations sorted by strength | Finding the best trading signals |
| `conditional_UP_corr_{TICKER}.csv` | Full correlation matrix (31×31) | Detailed analysis of all time pairs |
| `conditional_UP_pvalues_{TICKER}.csv` | Statistical significance (p-values) | Verifying signal reliability |
| `conditional_UP_counts_{TICKER}.csv` | Sample sizes (n days) | Checking data quality |

Replace `UP` with `DOWN` for signals after big down moves (≤-0.3%).

**Example:** `conditional_UP_top_SPY.csv` = Top signals for SPY after big UP moves

### **Visualization Files** (Charts & Heatmaps)

| File Pattern | Shows | Best For |
|-------------|-------|----------|
| `conditional_UP_heatmap_{TICKER}.png` | Color-coded 31×31 correlation matrix | Visual pattern recognition |
| `conditional_UP_top_{TICKER}.png` | Bar chart of top 20 correlations | Quick signal comparison |

---

## 🎯 Top Trading Signals (Quick Reference)

### **SPY - Best Signals**

**Mean Reversion Opportunities:**
- **10:00 → 10:15** (r = -0.78, n=73) - Short after big UP at 10:00, cover at 10:15
- **09:45 → 10:15** (r = -0.76, n=79) - Short after big UP at 9:45, cover at 10:15

**Momentum Opportunities:**
- **09:45 → 11:30** (r = +0.65, n=79) - Buy big UP at 9:45, hold to 11:30

### **QQQ - Best Signals**

**Mean Reversion:**
- **09:45 → 10:15** (r = -0.59, n=152) - Short after big UP at 9:45
- **10:00 → 10:15** (r = -0.55, n=146) - Short after big UP at 10:00

**Momentum:**
- **13:15 → 13:45** (r = +0.77, n=39) - Afternoon momentum continuation
- **09:45 → 11:30** (r = +0.46, n=152) - Morning momentum ride

### **IWM - Best Signals**

**Mean Reversion:**
- **09:00 → 11:30** (r = -0.79, n=30) - Strong pre-market reversal signal
- **10:00 → 10:15** (r = -0.63, n=201) - Classic morning fade

**Momentum:**
- **13:15 → 13:45** (r = +0.64, n=50) - Afternoon continuation
- **11:30 → 16:00** (r = +0.50, n=76) - Midday to close trend

---

## 📈 Sample Sizes by Ticker

| Ticker | UP Moves (≥+0.3%) | DOWN Moves (≤-0.3%) | Total | Volatility |
|--------|------------------|---------------------|-------|------------|
| **SPY** | 87 days | 96 days | 183 | Low |
| **QQQ** | 213 days | 225 days | 438 | Medium |
| **IWM** | 277 days | 325 days | 602 | **High** ✓ |

**Insight:** IWM provides the most trading opportunities due to higher volatility.

---

## 🔧 Running the Analysis

### **Re-run the Full Analysis**
```bash
python main_conditional.py
```
This will:
1. Fetch data from Polygon.io (or load from cache)
2. Calculate correlations for all tickers and directions
3. Generate all CSV files and visualizations
4. Save results to `output/` directory

### **Generate Documentation**
```bash
# Create strategy document
python create_strategy_document.py

# Create visual guide
python create_visual_guide.py
```

---

## 📊 Understanding the Analysis

### **What is "Predictive" Correlation?**

This analysis is **forward-looking only**:
- **Predictor time** < **Target time** (always)
- Example: "10:00 → 10:15" means if big move at 10:00, what happens at 10:15?
- We NEVER look backward (no 10:15 → 10:00)

### **What Triggers a Signal?**

A signal triggers when a 15-minute bar shows:
- **UP signal:** ≥+0.3% gain (close > open by 0.3%+)
- **DOWN signal:** ≤-0.3% loss (close < open by 0.3%+)

### **How to Read Correlation Values**

| r Value | Interpretation | Trading Action |
|---------|----------------|----------------|
| **r = -0.80 to -0.60** | Strong reversal | **SHORT** after UP, **BUY** after DOWN |
| **r = -0.59 to -0.40** | Moderate reversal | Fade the move (smaller position) |
| **r = +0.40 to +0.59** | Moderate continuation | Follow the move (smaller position) |
| **r = +0.60 to +0.80** | Strong continuation | **BUY** after UP, **SHORT** after DOWN |

### **Statistical Significance**

Always check p-value:
- **p < 0.001 (⭐⭐⭐):** Extremely reliable - trade with confidence
- **p < 0.01 (⭐⭐):** Very reliable - trade normally
- **p < 0.05 (⭐):** Reliable - trade with caution
- **p > 0.05:** NOT reliable - **DO NOT TRADE**

---

## ⚠️ Risk Management Rules

### **Entry Criteria**
1. Wait for 15-min bar to **close** with ≥0.3% move
2. Confirm volume is above average for that time
3. Check broader market context (VIX, sector trends)

### **Position Sizing**
- **Strong signals** (|r| > 0.60, n > 70): Full position size
- **Moderate signals** (|r| 0.40-0.60, n 30-70): Half position size
- **Weak signals** (|r| < 0.40): Paper trade only

### **Stop Losses** (CRITICAL!)
- **Mean reversion trades:** -0.15% to -0.20% stop
- **Momentum trades:** -0.20% to -0.25% stop
- **Time stop:** Exit by 15:45 to avoid close volatility

### **Profit Targets**
- **Primary:** Exit at predicted target time (e.g., 10:15, 11:30)
- **Secondary:** If hit +0.50% profit before target, consider taking partial
- **Never:** Hold past target time hoping for more

---

## 📅 Data Details

- **Source:** Polygon.io REST API
- **Date range:** October 1, 2020 - October 16, 2025
- **Timeframe:** 15-minute bars
- **Trading hours:** 8:30 AM - 4:00 PM ET (regular session only)
- **Total bars analyzed:** 116,317 bars
- **Cache location:** `data/` directory (CSV files)

---

## 🔄 Update Schedule

**Recommended:** Re-run analysis monthly to update with latest data
```bash
# Delete cache to force fresh download
rm data/*_15min.csv

# Re-run analysis
python main_conditional.py
```

This ensures correlations reflect current market regime.

---

## 📖 Additional Resources

### **Python Modules**
- `src/data_retrieval.py` - Polygon.io API client with caching
- `src/preprocessing.py` - Data transformation and feature engineering
- `src/time_window_conditional.py` - Predictive correlation engine
- `src/visualization.py` - Charting and heatmap generation

### **Main Scripts**
- `main_conditional.py` - Full analysis orchestrator
- `create_strategy_document.py` - Generate strategy PDF
- `create_visual_guide.py` - Generate interpretation guide PDF

### **Configuration**
- `.env` - Store your Polygon.io API key (POLYGON_API_KEY=your_key)
- `requirements.txt` - Python dependencies

---

## 🎓 Learning Path

**Beginner:**
1. Read [Predictive_Correlation_Strategy.pdf](output/Predictive_Correlation_Strategy.pdf)
2. Open `conditional_UP_top_SPY.csv` and identify top 3 signals
3. Paper trade for 2 weeks

**Intermediate:**
1. Read [HOW_TO_READ_RESULTS.md](HOW_TO_READ_RESULTS.md)
2. Explore heatmaps to find hidden signals
3. Compare SPY vs QQQ vs IWM patterns

**Advanced:**
1. Read full correlation matrices to understand time-of-day patterns
2. Backtest custom combinations of signals
3. Modify `time_window_conditional.py` for different thresholds

---

## ❓ Common Questions

**Q: Why aren't correlations perfect (r=1.0)?**
A: Markets are noisy. Even strong signals (r=0.7) provide significant edge.

**Q: Can I trade every signal?**
A: No! Focus on |r| > 0.60, p < 0.01, n > 50. Quality over quantity.

**Q: What if a signal stops working?**
A: Market regimes change. Track live performance and stop trading signals that degrade.

**Q: Should I use real money immediately?**
A: No! Paper trade for 10-20 occurrences first to validate.

**Q: Can I combine multiple signals?**
A: Yes! If multiple time windows predict the same outcome, confidence increases.

---

## 📞 Support

For issues or questions:
- Review documentation in this directory
- Check the visual guide PDF
- Examine example trades in the guides

---

**Good luck with your trading!** 🚀

Remember: Past correlations don't guarantee future results. Always use proper risk management.

---

*Generated by Predictive Correlation Analysis System v1.0*
*Last updated: October 16, 2025*
