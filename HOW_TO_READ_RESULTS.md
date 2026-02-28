# How to Read the Correlation Results

This guide explains how to interpret all the outputs from the predictive correlation analysis.

---

## Table of Contents
1. [Understanding the Correlation Values](#understanding-correlation-values)
2. [Reading the CSV Files](#reading-csv-files)
3. [Interpreting the Heatmaps](#interpreting-heatmaps)
4. [Using the Top Correlations Charts](#top-correlations-charts)
5. [Practical Trading Examples](#practical-examples)

---

## Understanding Correlation Values

### What is Pearson Correlation (r)?

The correlation coefficient **r** measures how two variables move together:

- **r = +1.0**: Perfect positive correlation (when one goes up, the other always goes up)
- **r = +0.7**: Strong positive correlation (usually move together)
- **r = +0.5**: Moderate positive correlation (often move together)
- **r = 0.0**: No correlation (movements are independent)
- **r = -0.5**: Moderate negative correlation (often move opposite)
- **r = -0.7**: Strong negative correlation (usually move opposite)
- **r = -1.0**: Perfect negative correlation (when one goes up, the other always goes down)

### Strength Guidelines

| |r| Value | Interpretation | Trading Usefulness |
|-----------|----------------|-------------------|
| 0.00-0.19 | Very weak | Not tradeable |
| 0.20-0.39 | Weak | Marginal |
| 0.40-0.59 | Moderate | Tradeable |
| 0.60-0.79 | Strong | Highly tradeable |
| 0.80-1.00 | Very strong | Excellent signal |

### Statistical Significance (p-value)

The **p-value** tells you if the correlation is real or just random chance:

- **p < 0.001**: Extremely significant (***) - Very reliable
- **p < 0.01**: Very significant (**) - Reliable
- **p < 0.05**: Significant (*) - Acceptable
- **p > 0.05**: Not significant - Don't trade this!

**Rule of thumb:** Only trade signals where p < 0.05

---

## Reading the CSV Files

### File Types Generated

For each ticker (SPY, QQQ, IWM) and direction (UP, DOWN), you get 4 CSV files:

#### 1. **Correlation Matrix** (`conditional_UP_corr_SPY.csv`)

**What it contains:** The correlation coefficient between every time window pair.

**Structure:**
```
           08:30    08:45    09:00    09:15    09:30
08:30       NaN      NaN      NaN      NaN      NaN
08:45      0.23      NaN      NaN      NaN      NaN
09:00      0.15     0.31      NaN      NaN      NaN
09:15     -0.12     0.18     0.45      NaN      NaN
09:30      0.08    -0.22     0.33     0.67      NaN
```

**How to read it:**
- **Rows** = Predictor time (the trigger signal)
- **Columns** = Target time (what happens later)
- **Values** = Correlation strength
- **NaN** = Not computed (can't predict the past or present)

**Example:**
- Row "09:00", Column "09:30" = 0.33
- **Meaning:** When there's a big UP move at 9:00 AM, the 9:30 AM bar has a moderate positive correlation (r=0.33) - tends to continue moving up.

#### 2. **P-Values Matrix** (`conditional_UP_pvalues_SPY.csv`)

**What it contains:** Statistical significance for each correlation.

**Structure:** Same layout as correlation matrix, but values are p-values.

**How to read it:**
```
           08:30    08:45    09:00    09:15
08:45      0.12      NaN      NaN      NaN
09:00      0.31     0.02      NaN      NaN
09:15      0.45     0.18     0.001     NaN
```

**Example:**
- Row "09:00", Column "09:15" = 0.001
- **Meaning:** The correlation is extremely significant (p=0.001 means 99.9% confidence)

**Trading rule:** Only trade correlations where p < 0.05 (5% significance level)

#### 3. **Sample Counts Matrix** (`conditional_UP_counts_SPY.csv`)

**What it contains:** How many trading days were used to calculate each correlation.

**Structure:** Same layout, but values are day counts (n).

**How to read it:**
```
           08:30    08:45    09:00    09:15
08:45        15      NaN      NaN      NaN
09:00        20       18      NaN      NaN
09:15        25       22       28      NaN
```

**Example:**
- Row "09:00", Column "09:15" = 28
- **Meaning:** There were 28 trading days where 9:00 AM had a ≥0.3% UP move, and we measured the correlation with the 9:15 AM bar.

**Trading rule:** Prefer signals with n > 50 days (more reliable). Be cautious with n < 30 days.

#### 4. **Top Correlations** (`conditional_UP_top_SPY.csv`)

**What it contains:** Pre-sorted list of the strongest correlations.

**Structure:**
```csv
predictor_time,target_time,correlation,abs_correlation,p_value,n_days,separation_min,significant
10:00,10:15,-0.7801,0.7801,0.0000,73,15,True
09:45,10:15,-0.7592,0.7592,0.0000,79,30,True
11:30,11:45,-0.6816,0.6816,0.0000,36,15,True
```

**Column Explanations:**

| Column | Meaning | Example | Interpretation |
|--------|---------|---------|----------------|
| **predictor_time** | When the big move happens | 10:00 | The trigger signal time |
| **target_time** | What time to watch next | 10:15 | The predicted outcome time |
| **correlation** | Strength & direction | -0.7801 | Strong negative (reversal) |
| **abs_correlation** | Strength only | 0.7801 | Ignore sign, just strength |
| **p_value** | Statistical significance | 0.0000 | Extremely significant |
| **n_days** | Sample size | 73 | Based on 73 occurrences |
| **separation_min** | Time lag | 15 | 15 minutes between signals |
| **significant** | Meets p<0.05? | True | Yes, tradeable |

**How to use this file:**
1. Sort by `abs_correlation` (descending) to find strongest signals
2. Filter for `significant == True`
3. Filter for `n_days >= 50` for more reliable signals
4. Look at `separation_min` to understand the time horizon

---

## Interpreting the Heatmaps

### What the Heatmap Shows

The heatmap is a visual representation of the correlation matrix.

**Example:** `conditional_UP_heatmap_SPY.png`

```
         08:30  08:45  09:00  09:15  09:30 ...
08:30     ■      □      □      □      □
08:45     █      ■      □      □      □
09:00     ▓      █      ■      □      □
09:15     ░      ▓      █      ■      □
09:30     █      ░      ▓      █      ■
```

### Color Coding

- **Dark Red/Pink**: Strong negative correlation (reversal signal)
- **Light colors**: Weak correlation (ignore these)
- **Dark Blue/Green**: Strong positive correlation (continuation signal)
- **Gray/Blank**: Not computed (NaN values)

### How to Read It

1. **Find a predictor time** (row on left side)
2. **Scan across to future times** (columns to the right)
3. **Look for dark colors** (strong correlations)

### Key Patterns to Look For

#### Pattern 1: **Diagonal Streaks** (Adjacent Time Windows)
```
         10:00  10:15  10:30  10:45
10:00      ■     🔴     🟠     🟡
10:15      □      ■     🔴     🟠
```
- **Meaning:** Strong correlations with the next 1-3 bars
- **Trading:** Short-term momentum or reversal trades

#### Pattern 2: **Vertical Bands** (One Time Predicts Many)
```
         11:00  11:15  11:30  11:45  12:00
09:45     🔵     🔵     🔵     🔵     🔵
10:00     ░      ░      ░      ░      ░
```
- **Meaning:** A move at 9:45 predicts behavior for the next 2+ hours
- **Trading:** Longer-term swing trades

#### Pattern 3: **Hot Spots** (Isolated Strong Signals)
```
         13:00  13:15  13:30  13:45
11:30     ░      ░      🔴     ░
```
- **Meaning:** Specific time-to-time relationship
- **Trading:** Targeted trade at exact time windows

### Example Interpretation

**Scenario:** Looking at SPY UP moves heatmap

1. **Row: 09:45** (after a big UP move at 9:45 AM)
2. **Column: 10:15** = Dark Red (r = -0.76)
3. **Interpretation:**
   - When SPY has a big UP move at 9:45 AM
   - The 10:15 AM bar tends to move DOWN (reversal)
   - This is a **strong negative correlation** (r=-0.76)
   - **Trade:** Fade the 9:45 rally, short around 10:00, cover by 10:15

---

## Top Correlations Charts

### What the Bar Chart Shows

**Example:** `conditional_UP_top_SPY.png`

This is a horizontal bar chart showing the top 20 correlations by strength.

### How to Read It

**Bar Components:**
```
10:00 -> 10:15  ████████████████████  r=-0.78 (p=0.000, n=73)
```

- **Label (left):** "10:00 -> 10:15" = Signal at 10:00, outcome at 10:15
- **Bar length:** Longer = stronger correlation
- **Bar color:**
  - Red/Pink = Negative correlation (reversal)
  - Blue/Green = Positive correlation (continuation)
- **Text (right):**
  - r = correlation strength
  - p = significance
  - n = sample size

### Example Interpretation

**Top bar shows:**
```
10:00 -> 10:15  ████████████  r=-0.78 (p=0.000, n=73, sep=15min)
```

**Translation:**
- **Signal:** Big UP move at 10:00 AM (≥+0.3%)
- **Prediction:** 10:15 AM bar will likely move DOWN
- **Strength:** r=-0.78 (very strong reversal)
- **Confidence:** p=0.000 (extremely significant)
- **History:** Occurred 73 times in the dataset
- **Time lag:** 15 minutes later

**Trading Action:**
1. Wait for 10:00 AM bar to close with ≥+0.3% gain
2. Enter SHORT position at 10:01-10:02
3. Target exit at 10:15 AM
4. Stop loss if price continues up another +0.15%

---

## Practical Examples

### Example 1: Mean Reversion Trade (SPY)

**Looking at:** `conditional_UP_top_SPY.csv`

**Top Signal:**
```
predictor_time: 10:00
target_time: 10:15
correlation: -0.7801
p_value: 0.0000
n_days: 73
separation_min: 15
```

**Step-by-step interpretation:**

1. **The Setup:**
   - Watch SPY at 10:00 AM
   - If the 10:00 bar closes with ≥+0.3% gain from its open, we have a trigger

2. **The Prediction:**
   - The correlation is **-0.78** (strong negative)
   - This means the 10:15 AM bar will likely move in the **opposite direction**
   - It's a **mean reversion** signal

3. **The Confidence:**
   - p-value = 0.0000 (p < 0.001)
   - This happened 73 times in ~5 years
   - Extremely reliable signal

4. **The Trade:**
   - **Entry:** Short SPY at 10:01 AM (right after the big up bar closes)
   - **Target:** Cover at 10:15 AM
   - **Expected:** The 10:15 bar will be down, giving you profit
   - **Stop:** If price goes up another +0.15%, exit (you were wrong)

5. **Real Example:**
   ```
   10:00 AM: SPY opens at 450.00, closes at 451.50 (+0.33%) ← TRIGGER
   10:01 AM: You short at 451.50
   10:15 AM: SPY closes at 450.80 (-0.15% from 10:00 close) ← PROFIT
   Result: You made $0.70/share = +0.15% profit
   ```

### Example 2: Momentum Continuation Trade (QQQ)

**Looking at:** `conditional_UP_top_QQQ.csv`

**Signal:**
```
predictor_time: 09:45
target_time: 11:30
correlation: +0.4554
p_value: 0.0000
n_days: 152
separation_min: 105
```

**Interpretation:**

1. **The Setup:**
   - Big UP move at 9:45 AM (≥+0.3%)

2. **The Prediction:**
   - Correlation is **+0.46** (moderate positive)
   - The 11:30 AM bar will likely **continue moving up**
   - It's a **momentum continuation** signal

3. **The Confidence:**
   - p-value = 0.0000 (extremely significant)
   - 152 occurrences (very large sample)
   - High reliability

4. **The Trade:**
   - **Entry:** Buy QQQ at 9:46 AM
   - **Hold:** Through the morning session
   - **Target:** Exit around 11:30 AM
   - **Expected:** Continued upward movement
   - **Stop:** If price drops -0.20% from entry, exit

5. **Real Example:**
   ```
   09:45 AM: QQQ up +0.35% ← TRIGGER
   09:46 AM: You buy at 375.00
   11:30 AM: QQQ is now up +0.80% from open ← TARGET REACHED
   Result: You made +0.45% profit (0.80% - 0.35%)
   ```

### Example 3: Using the Heatmap to Find Hidden Signals

**Looking at:** `conditional_DOWN_heatmap_IWM.png`

**What you see:** Dark red square at row "10:15", column "11:30"

**Look up the details in:** `conditional_DOWN_corr_IWM.csv`
```
Row 10:15, Column 11:30: -0.5807
```

**Check significance in:** `conditional_DOWN_pvalues_IWM.csv`
```
Row 10:15, Column 11:30: 0.0000 (p < 0.001) ✓ Significant
```

**Check sample size in:** `conditional_DOWN_counts_IWM.csv`
```
Row 10:15, Column 11:30: 172 days ✓ Large sample
```

**Interpretation:**
- **Signal:** Big DOWN move at 10:15 AM (≤-0.3%)
- **Prediction:** 11:30 AM will continue moving DOWN (r=-0.58)
- **Time lag:** 75 minutes (11:30 - 10:15)
- **Trade:** This is a momentum cascade - short the weakness

**The Trade:**
```
10:15 AM: IWM down -0.35% in the bar ← TRIGGER
10:16 AM: Short IWM at 185.00
11:30 AM: IWM continues down, now at 184.20 (-0.43% additional)
Result: Profit = 185.00 - 184.20 = $0.80/share
```

---

## Quick Reference Cheat Sheet

### Positive Correlation (r > 0)
- **Meaning:** Continuation pattern
- **If predictor UP:** Target will likely be UP
- **If predictor DOWN:** Target will likely be DOWN
- **Trade:** Follow the direction (momentum trade)

### Negative Correlation (r < 0)
- **Meaning:** Reversal pattern
- **If predictor UP:** Target will likely be DOWN
- **If predictor DOWN:** Target will likely be UP
- **Trade:** Fade the move (mean reversion trade)

### Strength Thresholds
- **|r| > 0.60:** Strong signal - Trade with full size
- **|r| 0.40-0.60:** Moderate signal - Trade with half size
- **|r| < 0.40:** Weak signal - Don't trade or paper trade only

### Sample Size Thresholds
- **n > 100:** Excellent sample - High confidence
- **n 50-100:** Good sample - Normal confidence
- **n 30-50:** Marginal sample - Lower position size
- **n < 30:** Poor sample - Avoid trading

### P-Value Thresholds
- **p < 0.001:** Trade with confidence
- **p < 0.01:** Trade normally
- **p < 0.05:** Trade with caution
- **p > 0.05:** DO NOT TRADE (not statistically significant)

---

## Common Questions

**Q: Why are there NaN values in the correlation matrix?**

A: These represent time pairs where the target time is before or equal to the predictor time. Since the analysis is **predictive** (forward-looking only), we only compute correlations for future time windows. You can't predict the past!

**Q: What's the difference between UP and DOWN files?**

A:
- **UP files** analyze what happens after a big UP move (≥+0.3%)
- **DOWN files** analyze what happens after a big DOWN move (≤-0.3%)
- Different directional moves have different patterns

**Q: Why do different tickers have different sample sizes?**

A: More volatile ETFs have more big moves:
- SPY: Less volatile → fewer ≥0.3% days (~90 days)
- QQQ: Moderate volatility → more days (~220 days)
- IWM: Most volatile → most days (~300 days)

**Q: Should I trade every signal in the top 20?**

A: No! Focus on:
- |r| > 0.60 (strong correlations)
- p < 0.01 (very significant)
- n > 50 (adequate sample)
- Signals that fit your trading style and time availability

**Q: How do I know if a signal is still working?**

A: Track it for 2-4 weeks paper trading:
- Win rate should be >60% for strong signals
- Average win should exceed average loss
- If performance degrades, the regime may have changed

**Q: Can I combine multiple signals?**

A: Yes! Example:
- If 9:45 UP (r=-0.76 to 10:15) AND 10:00 UP (r=-0.78 to 10:15)
- You have TWO signals pointing to same reversal at 10:15
- This is a higher-confidence trade (but don't double position size)

---

## Next Steps

1. **Start with one ticker:** Begin with SPY (most liquid, tightest spreads)
2. **Focus on strong signals:** |r| > 0.60, p < 0.01, n > 70
3. **Paper trade first:** Track performance for 10-20 occurrences
4. **Keep a journal:** Record each trade and outcome
5. **Compare results:** Does your live performance match the historical correlations?
6. **Adjust strategy:** Based on what you learn in real-time

---

## File Location Reference

All files are in the `output/` directory:

### SPY Files
- `conditional_UP_corr_SPY.csv` - Correlation matrix (UP moves)
- `conditional_UP_pvalues_SPY.csv` - P-values (UP moves)
- `conditional_UP_counts_SPY.csv` - Sample sizes (UP moves)
- `conditional_UP_top_SPY.csv` - **START HERE** - Top 20 signals (UP)
- `conditional_UP_heatmap_SPY.png` - Visual heatmap (UP moves)
- `conditional_UP_top_SPY.png` - Bar chart of top signals (UP)
- (Same 6 files for DOWN moves)

### QQQ Files
- (Same structure as SPY, replace SPY with QQQ)

### IWM Files
- (Same structure as SPY, replace SPY with IWM)

### Strategy Document
- `Predictive_Correlation_Strategy.pdf` - Executive summary and trading strategies

---

**Good luck with your trading!**

Remember: Past correlations don't guarantee future results. Always use proper risk management, position sizing, and stop losses.
