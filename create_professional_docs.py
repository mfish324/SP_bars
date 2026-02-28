"""
Create professional, well-formatted strategy documents.
Clean layout, consistent formatting, easy to read.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
import numpy as np
from datetime import datetime
import seaborn as sns

# Configure matplotlib for better text rendering
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9


def create_strategy_document():
    """Create professional 2-page strategy document."""

    print("\n" + "="*70)
    print("CREATING PROFESSIONAL STRATEGY DOCUMENT")
    print("="*70)

    pdf_path = 'output/Strategy_Document_Professional.pdf'

    with PdfPages(pdf_path) as pdf:
        create_page_1_strategy(pdf)
        create_page_2_strategy(pdf)

        # Metadata
        d = pdf.infodict()
        d['Title'] = 'Predictive Correlation Trading Strategy'
        d['Author'] = 'Correlation Analysis System'
        d['CreationDate'] = datetime.now()

    print(f"\n[OK] Professional strategy document: {pdf_path}")
    print("="*70)
    return pdf_path


def create_page_1_strategy(pdf):
    """Page 1: Overview and Top Signals"""

    fig, axes = plt.subplots(5, 1, figsize=(8.5, 11),
                             gridspec_kw={'height_ratios': [1, 1.5, 2, 2, 2]})
    fig.patch.set_facecolor('white')

    # === HEADER ===
    axes[0].axis('off')
    axes[0].text(0.5, 0.6, 'PREDICTIVE CORRELATION TRADING STRATEGY',
                 ha='center', va='center', fontsize=20, fontweight='bold',
                 color='#1a237e')
    axes[0].text(0.5, 0.2, 'Intraday 15-Minute Bar Analysis: SPY, QQQ, IWM',
                 ha='center', va='center', fontsize=11, color='#455a64')

    # === KEY FINDINGS ===
    axes[1].axis('off')
    axes[1].text(0.05, 0.95, 'EXECUTIVE SUMMARY', fontsize=14,
                 fontweight='bold', color='#1a237e', va='top')

    summary = """• Analysis of 5 years of data (Oct 2020 - Oct 2025) reveals strong predictive patterns
• Filtering for significant moves (≥0.3%) increases correlation strength dramatically
• Morning session (9:45-11:30) exhibits strongest mean reversion signals
• Correlations range from r = -0.79 to +0.77 with high statistical significance
• IWM provides most opportunities (602 qualifying days) due to higher volatility"""

    axes[1].text(0.08, 0.75, summary, fontsize=9.5, va='top',
                 linespacing=1.6, color='#37474f')

    # Box around summary
    rect = mpatches.Rectangle((0.04, 0.05), 0.92, 0.92,
                              fill=False, edgecolor='#1a237e',
                              linewidth=1.5, transform=axes[1].transAxes)
    axes[1].add_patch(rect)

    # === SPY TOP SIGNALS ===
    axes[2].axis('off')
    axes[2].text(0.05, 0.95, 'SPY: TOP PREDICTIVE SIGNALS',
                 fontsize=12, fontweight='bold', color='#c62828', va='top')

    try:
        df_up = pd.read_csv('output/conditional_UP_top_SPY.csv').head(3)
        df_down = pd.read_csv('output/conditional_DOWN_top_SPY.csv').head(3)

        y_pos = 0.80
        axes[2].text(0.08, y_pos, 'BIG UP MOVES (≥+0.3%)',
                     fontsize=10, fontweight='bold', color='#2e7d32')
        y_pos -= 0.12

        for _, row in df_up.iterrows():
            direction = 'Continuation' if row['correlation'] > 0 else 'Reversal'
            text = f"  {row['predictor_time']} → {row['target_time']}:  r={row['correlation']:.3f}  (n={int(row['n_days'])}, {direction})"
            axes[2].text(0.10, y_pos, text, fontsize=9, family='monospace', color='#1b5e20')
            y_pos -= 0.10

        y_pos -= 0.08
        axes[2].text(0.08, y_pos, 'BIG DOWN MOVES (≤-0.3%)',
                     fontsize=10, fontweight='bold', color='#c62828')
        y_pos -= 0.12

        for _, row in df_down.iterrows():
            direction = 'Continuation' if row['correlation'] < 0 else 'Reversal'
            text = f"  {row['predictor_time']} → {row['target_time']}:  r={row['correlation']:.3f}  (n={int(row['n_days'])}, {direction})"
            axes[2].text(0.10, y_pos, text, fontsize=9, family='monospace', color='#b71c1c')
            y_pos -= 0.10

    except Exception as e:
        axes[2].text(0.5, 0.5, 'Data loading error', ha='center', va='center')

    # === QQQ TOP SIGNALS ===
    axes[3].axis('off')
    axes[3].text(0.05, 0.95, 'QQQ: TOP PREDICTIVE SIGNALS',
                 fontsize=12, fontweight='bold', color='#e65100', va='top')

    try:
        df_up = pd.read_csv('output/conditional_UP_top_QQQ.csv').head(3)
        df_down = pd.read_csv('output/conditional_DOWN_top_QQQ.csv').head(3)

        y_pos = 0.80
        axes[3].text(0.08, y_pos, 'BIG UP MOVES (≥+0.3%)',
                     fontsize=10, fontweight='bold', color='#2e7d32')
        y_pos -= 0.12

        for _, row in df_up.iterrows():
            direction = 'Continuation' if row['correlation'] > 0 else 'Reversal'
            text = f"  {row['predictor_time']} → {row['target_time']}:  r={row['correlation']:.3f}  (n={int(row['n_days'])}, {direction})"
            axes[3].text(0.10, y_pos, text, fontsize=9, family='monospace', color='#1b5e20')
            y_pos -= 0.10

        y_pos -= 0.08
        axes[3].text(0.08, y_pos, 'BIG DOWN MOVES (≤-0.3%)',
                     fontsize=10, fontweight='bold', color='#c62828')
        y_pos -= 0.12

        for _, row in df_down.iterrows():
            direction = 'Continuation' if row['correlation'] < 0 else 'Reversal'
            text = f"  {row['predictor_time']} → {row['target_time']}:  r={row['correlation']:.3f}  (n={int(row['n_days'])}, {direction})"
            axes[3].text(0.10, y_pos, text, fontsize=9, family='monospace', color='#b71c1c')
            y_pos -= 0.10

    except Exception as e:
        axes[3].text(0.5, 0.5, 'Data loading error', ha='center', va='center')

    # === IWM TOP SIGNALS ===
    axes[4].axis('off')
    axes[4].text(0.05, 0.95, 'IWM: TOP PREDICTIVE SIGNALS',
                 fontsize=12, fontweight='bold', color='#6a1b9a', va='top')

    try:
        df_up = pd.read_csv('output/conditional_UP_top_IWM.csv').head(3)
        df_down = pd.read_csv('output/conditional_DOWN_top_IWM.csv').head(3)

        y_pos = 0.80
        axes[4].text(0.08, y_pos, 'BIG UP MOVES (≥+0.3%)',
                     fontsize=10, fontweight='bold', color='#2e7d32')
        y_pos -= 0.12

        for _, row in df_up.iterrows():
            direction = 'Continuation' if row['correlation'] > 0 else 'Reversal'
            text = f"  {row['predictor_time']} → {row['target_time']}:  r={row['correlation']:.3f}  (n={int(row['n_days'])}, {direction})"
            axes[4].text(0.10, y_pos, text, fontsize=9, family='monospace', color='#1b5e20')
            y_pos -= 0.10

        y_pos -= 0.08
        axes[4].text(0.08, y_pos, 'BIG DOWN MOVES (≤-0.3%)',
                     fontsize=10, fontweight='bold', color='#c62828')
        y_pos -= 0.12

        for _, row in df_down.iterrows():
            direction = 'Continuation' if row['correlation'] < 0 else 'Reversal'
            text = f"  {row['predictor_time']} → {row['target_time']}:  r={row['correlation']:.3f}  (n={int(row['n_days'])}, {direction})"
            axes[4].text(0.10, y_pos, text, fontsize=9, family='monospace', color='#b71c1c')
            y_pos -= 0.10

    except Exception as e:
        axes[4].text(0.5, 0.5, 'Data loading error', ha='center', va='center')

    plt.tight_layout(pad=1.5)
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Page 1 created")


def create_page_2_strategy(pdf):
    """Page 2: Trading Strategies and Risk Management"""

    fig, axes = plt.subplots(5, 1, figsize=(8.5, 11),
                             gridspec_kw={'height_ratios': [1, 2.5, 1.5, 2, 2]})
    fig.patch.set_facecolor('white')

    # === HEADER ===
    axes[0].axis('off')
    axes[0].text(0.5, 0.5, 'TRADING STRATEGIES & IMPLEMENTATION',
                 ha='center', va='center', fontsize=16, fontweight='bold',
                 color='#1a237e')

    # === CORE STRATEGIES ===
    axes[1].axis('off')
    axes[1].text(0.05, 0.98, 'FOUR CORE TRADING STRATEGIES',
                 fontsize=12, fontweight='bold', color='#1a237e', va='top')

    strategies = """
1. MORNING REVERSAL (9:45-10:15)
   Pattern: Strong negative correlation after big UP moves at 9:45 or 10:00
   Signal: r = -0.55 to -0.78 | Sample: 73-152 days
   Trade: SHORT immediately after big UP bar closes, cover by 10:15

2. MOMENTUM CONTINUATION (9:45-11:30)
   Pattern: Positive correlation indicating sustained morning trends
   Signal: r = +0.45 to +0.65 | Sample: 69-152 days
   Trade: BUY after big UP at 9:45, hold through 11:30 if sustained

3. AFTERNOON CASCADE (10:15-13:00)
   Pattern: Negative correlation after mid-morning DOWN moves
   Signal: r = -0.47 to -0.74 | Sample: 71-134 days
   Trade: SHORT after 10:15 DOWN, cover by 11:30-13:00

4. LATE DAY REVERSAL (14:00-15:30)
   Pattern: Positive correlation indicating recovery from afternoon dips
   Signal: r = +0.41 to +0.48 | Sample: 39-68 days
   Trade: BUY dips in 14:00-14:30 window, exit near close"""

    axes[1].text(0.06, 0.87, strategies, fontsize=9, va='top',
                 linespacing=1.5, family='monospace', color='#263238')

    rect = mpatches.Rectangle((0.04, 0.01), 0.92, 0.97,
                              fill=False, edgecolor='#2e7d32',
                              linewidth=1.5, transform=axes[1].transAxes)
    axes[1].add_patch(rect)

    # === SAMPLE SIZE CHART ===
    ax_chart = axes[2]
    tickers = ['SPY', 'QQQ', 'IWM']
    up_moves = [87, 213, 277]
    down_moves = [96, 225, 325]

    x = np.arange(len(tickers))
    width = 0.35

    bars1 = ax_chart.bar(x - width/2, up_moves, width, label='UP moves (≥+0.3%)',
                         color='#43a047', alpha=0.9)
    bars2 = ax_chart.bar(x + width/2, down_moves, width, label='DOWN moves (≤-0.3%)',
                         color='#e53935', alpha=0.9)

    ax_chart.set_ylabel('Trading Days with Signal', fontweight='bold')
    ax_chart.set_title('Sample Sizes by Ticker (Oct 2020 - Oct 2025)',
                       fontweight='bold', pad=10)
    ax_chart.set_xticks(x)
    ax_chart.set_xticklabels(tickers, fontweight='bold')
    ax_chart.legend(loc='upper left', frameon=True, shadow=True)
    ax_chart.grid(True, alpha=0.2, axis='y')
    ax_chart.spines['top'].set_visible(False)
    ax_chart.spines['right'].set_visible(False)

    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax_chart.text(bar.get_x() + bar.get_width()/2., height + 5,
                         f'{int(height)}', ha='center', va='bottom',
                         fontsize=9, fontweight='bold')

    # === RISK MANAGEMENT ===
    axes[3].axis('off')
    axes[3].text(0.05, 0.98, 'RISK MANAGEMENT FRAMEWORK',
                 fontsize=12, fontweight='bold', color='#1a237e', va='top')

    risk = """
Entry Criteria:
  • Wait for 15-minute bar to CLOSE with ≥0.3% move (never enter mid-bar)
  • Confirm volume above average for that time window
  • Check VIX and broader market context before entry

Position Sizing:
  • Strong signals (|r| > 0.60, n > 70):  Full position size
  • Moderate signals (|r| 0.40-0.60):    Half position size
  • All others:                           Paper trade only

Stop Loss Rules:
  • Mean reversion trades:  -0.15% to -0.20% stop
  • Momentum trades:        -0.20% to -0.25% stop
  • Time-based stop:        Exit by 15:45 (avoid close volatility)

Exit Strategy:
  • Primary target: Exit at predicted time window (e.g., 10:15, 11:30)
  • Profit target:  Consider partial exit if +0.50% before target
  • Never hold:     Past target time hoping for additional gains"""

    axes[3].text(0.06, 0.87, risk, fontsize=9, va='top',
                 linespacing=1.5, family='monospace', color='#263238')

    rect = mpatches.Rectangle((0.04, 0.01), 0.92, 0.97,
                              fill=False, edgecolor='#d32f2f',
                              linewidth=1.5, transform=axes[3].transAxes)
    axes[3].add_patch(rect)

    # === IMPORTANT NOTES ===
    axes[4].axis('off')
    axes[4].text(0.05, 0.98, 'CRITICAL CONSIDERATIONS',
                 fontsize=12, fontweight='bold', color='#1a237e', va='top')

    notes = """
Statistical Significance:
  Only trade signals with p < 0.05 (preferably p < 0.01)
  All top signals shown have p < 0.001 (extremely significant)

Correlation Interpretation:
  • Negative r (reversal):     Fade the move, expect opposite direction
  • Positive r (continuation): Follow the move, expect same direction
  • |r| > 0.60:                Strong signal, high confidence
  • |r| 0.40-0.60:             Moderate signal, reduced position

Market Regime Awareness:
  • Correlations derived from Oct 2020 - Oct 2025 data
  • Market regimes change - monitor live performance monthly
  • News events (FOMC, NFP) can override technical patterns
  • Best performance in normal volatility (VIX 15-30)

Implementation Path:
  1. Paper trade for 2-4 weeks to validate signals in current market
  2. Start with SPY (most liquid, tightest spreads)
  3. Focus on highest correlation signals (|r| > 0.60) initially
  4. Track win rate and compare to expected correlation strength
  5. Expand to QQQ/IWM once comfortable with methodology"""

    axes[4].text(0.06, 0.86, notes, fontsize=8.5, va='top',
                 linespacing=1.5, family='monospace', color='#263238')

    rect = mpatches.Rectangle((0.04, 0.01), 0.92, 0.97,
                              fill=False, edgecolor='#f57c00',
                              linewidth=1.5, transform=axes[4].transAxes)
    axes[4].add_patch(rect)

    plt.tight_layout(pad=1.5)
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Page 2 created")


def create_interpretation_guide():
    """Create professional interpretation guide."""

    print("\n" + "="*70)
    print("CREATING PROFESSIONAL INTERPRETATION GUIDE")
    print("="*70)

    pdf_path = 'output/Interpretation_Guide_Professional.pdf'

    with PdfPages(pdf_path) as pdf:
        create_page_1_guide(pdf)
        create_page_2_guide(pdf)

        # Metadata
        d = pdf.infodict()
        d['Title'] = 'How to Read Correlation Analysis Results'
        d['Author'] = 'Correlation Analysis System'
        d['CreationDate'] = datetime.now()

    print(f"\n[OK] Professional interpretation guide: {pdf_path}")
    print("="*70)
    return pdf_path


def create_page_1_guide(pdf):
    """Page 1: Understanding Correlations"""

    fig, axes = plt.subplots(4, 1, figsize=(8.5, 11),
                             gridspec_kw={'height_ratios': [1, 2, 3, 3]})
    fig.patch.set_facecolor('white')

    # === HEADER ===
    axes[0].axis('off')
    axes[0].text(0.5, 0.5, 'HOW TO READ CORRELATION ANALYSIS RESULTS',
                 ha='center', va='center', fontsize=18, fontweight='bold',
                 color='#1a237e')

    # === CORRELATION SCALE ===
    ax = axes[1]
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(0, 2)
    ax.axis('off')

    # Draw correlation bar
    correlations = np.linspace(-1, 1, 200)
    colors = plt.cm.RdBu_r(np.linspace(0, 1, 200))

    for i, (corr, color) in enumerate(zip(correlations, colors)):
        ax.add_patch(mpatches.Rectangle((corr, 0.5), 0.01, 0.4,
                                        color=color, ec='none'))

    # Labels
    ax.text(-1, 0.95, 'STRONG\nREVERSAL', ha='center', va='bottom',
            fontsize=10, fontweight='bold', color='#b71c1c')
    ax.text(-0.5, 0.95, 'Moderate\nReversal', ha='center', va='bottom',
            fontsize=9, color='#c62828')
    ax.text(0, 0.95, 'No\nRelationship', ha='center', va='bottom',
            fontsize=9, color='#546e7a')
    ax.text(0.5, 0.95, 'Moderate\nContinuation', ha='center', va='bottom',
            fontsize=9, color='#2e7d32')
    ax.text(1, 0.95, 'STRONG\nCONTINUATION', ha='center', va='bottom',
            fontsize=10, fontweight='bold', color='#1b5e20')

    # Threshold lines
    ax.plot([-0.6, -0.6], [0.5, 0.9], 'r--', linewidth=2, alpha=0.7)
    ax.plot([0.6, 0.6], [0.5, 0.9], 'g--', linewidth=2, alpha=0.7)
    ax.text(-0.6, 0.42, 'Strong\nThreshold', ha='center', fontsize=8, color='#b71c1c')
    ax.text(0.6, 0.42, 'Strong\nThreshold', ha='center', fontsize=8, color='#1b5e20')

    # Axis
    ax.plot([-1.05, 1.05], [0.5, 0.5], 'k-', linewidth=1)
    ax.text(0, 0.25, 'Correlation Coefficient (r)', ha='center',
            fontsize=11, fontweight='bold')

    # Value markers
    for val in [-1, -0.5, 0, 0.5, 1]:
        ax.plot([val, val], [0.48, 0.52], 'k-', linewidth=2)
        ax.text(val, 0.05, f'{val:+.1f}', ha='center', fontsize=9)

    # === INTERPRETATION TABLE ===
    axes[2].axis('off')
    axes[2].text(0.5, 0.98, 'CORRELATION INTERPRETATION GUIDE',
                 ha='center', va='top', fontsize=13, fontweight='bold',
                 color='#1a237e')

    # Create table
    table_data = [
        ['r Value', 'Strength', 'Pattern', 'Trading Action'],
        ['-1.00 to -0.80', 'Very Strong', 'Reversal', 'SHORT after UP / BUY after DOWN'],
        ['-0.79 to -0.60', 'Strong', 'Reversal', 'Fade the move (full position)'],
        ['-0.59 to -0.40', 'Moderate', 'Reversal', 'Fade the move (half position)'],
        ['-0.39 to +0.39', 'Weak', 'Random', 'DO NOT TRADE'],
        ['+0.40 to +0.59', 'Moderate', 'Continuation', 'Follow move (half position)'],
        ['+0.60 to +0.79', 'Strong', 'Continuation', 'Follow move (full position)'],
        ['+0.80 to +1.00', 'Very Strong', 'Continuation', 'BUY after UP / SHORT after DOWN'],
    ]

    table = axes[2].table(cellText=table_data, cellLoc='left', loc='center',
                          bbox=[0.05, 0.05, 0.9, 0.85])
    table.auto_set_font_size(False)
    table.set_fontsize(9)

    # Style header
    for i in range(4):
        cell = table[(0, i)]
        cell.set_facecolor('#1a237e')
        cell.set_text_props(weight='bold', color='white')

    # Style rows
    for i in range(1, 8):
        for j in range(4):
            cell = table[(i, j)]
            if i % 2 == 0:
                cell.set_facecolor('#f5f5f5')
            else:
                cell.set_facecolor('white')

            # Color code by strength
            if i in [1, 2]:  # Strong negative
                cell.set_edgecolor('#e57373')
            elif i == 7 or i == 6:  # Strong positive
                cell.set_edgecolor('#81c784')

    # === STATISTICAL SIGNIFICANCE ===
    axes[3].axis('off')
    axes[3].text(0.5, 0.98, 'STATISTICAL SIGNIFICANCE (p-value)',
                 ha='center', va='top', fontsize=13, fontweight='bold',
                 color='#1a237e')

    sig_text = """
The p-value tells you whether the correlation is statistically reliable or just random chance.

  p < 0.001  (***):  Extremely significant - Very high confidence
                      Trade with full confidence based on correlation strength

  p < 0.01   (**):   Very significant - High confidence
                      Trade normally with appropriate position sizing

  p < 0.05   (*):    Significant - Acceptable confidence
                      Trade with caution, consider reduced position size

  p > 0.05:          NOT SIGNIFICANT - Unreliable
                      DO NOT TRADE - Correlation may be random chance

SAMPLE SIZE (n):
  The number of trading days used to calculate the correlation.
  Larger samples (n > 70) are more reliable than small samples (n < 30).

  n > 100:   Excellent - Very reliable
  n 50-100:  Good - Reliable
  n 30-50:   Marginal - Use caution
  n < 30:    Poor - Avoid trading unless r is very strong

COMBINED CRITERIA:
  Only trade signals that meet ALL of these:
    ✓ |r| ≥ 0.40 (moderate correlation or stronger)
    ✓ p < 0.05 (statistically significant)
    ✓ n ≥ 30 (adequate sample size)

  For highest confidence, look for:
    ✓ |r| ≥ 0.60 (strong correlation)
    ✓ p < 0.01 (very significant)
    ✓ n ≥ 70 (large sample)"""

    axes[3].text(0.06, 0.88, sig_text, fontsize=9, va='top',
                 linespacing=1.6, family='monospace', color='#263238')

    rect = mpatches.Rectangle((0.04, 0.01), 0.92, 0.97,
                              fill=False, edgecolor='#1976d2',
                              linewidth=1.5, transform=axes[3].transAxes)
    axes[3].add_patch(rect)

    plt.tight_layout(pad=1.5)
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Guide Page 1 created")


def create_page_2_guide(pdf):
    """Page 2: Reading the Files"""

    fig, axes = plt.subplots(3, 1, figsize=(8.5, 11),
                             gridspec_kw={'height_ratios': [1, 4, 4]})
    fig.patch.set_facecolor('white')

    # === HEADER ===
    axes[0].axis('off')
    axes[0].text(0.5, 0.5, 'READING THE OUTPUT FILES',
                 ha='center', va='center', fontsize=18, fontweight='bold',
                 color='#1a237e')

    # === CSV FILES EXPLANATION ===
    axes[1].axis('off')
    axes[1].text(0.05, 0.98, 'CSV FILES: WHAT EACH FILE CONTAINS',
                 fontsize=13, fontweight='bold', color='#1a237e', va='top')

    csv_text = """
FILE 1: conditional_UP_top_SPY.csv (or QQQ, IWM)
  ★ START HERE - This is the most important file!

  Contains: Top 20 correlations sorted by strength (|r|)
  Columns:
    • predictor_time:  When the trigger signal occurs (e.g., "10:00")
    • target_time:     When to check the predicted outcome (e.g., "10:15")
    • correlation:     Strength and direction (e.g., -0.78 = strong reversal)
    • p_value:         Statistical significance (want p < 0.05)
    • n_days:          Sample size - how many times this occurred
    • separation_min:  Time lag in minutes (e.g., 15, 30, 60)

  How to use:
    1. Sort by abs(correlation) to find strongest signals
    2. Filter for p_value < 0.05 (significant)
    3. Filter for n_days ≥ 30 (adequate sample)
    4. Negative r = Reversal, Positive r = Continuation


FILE 2: conditional_UP_corr_SPY.csv
  Contains: Full 31×31 correlation matrix (all time pairs)
  Structure: Rows = Predictor time, Columns = Target time
  Values: Correlation coefficients (-1 to +1)
  NaN values: Upper triangle (can't predict the past)

  How to use:
    • Find your predictor time (row)
    • Scan across to future times (columns)
    • Look for strong values (|r| > 0.60)


FILE 3: conditional_UP_pvalues_SPY.csv
  Contains: Statistical significance for each correlation
  Structure: Same layout as correlation matrix
  Values: p-values (0 to 1)

  How to use:
    • Cross-reference with correlation matrix
    • Only trust correlations where p < 0.05
    • p < 0.001 is ideal for trading


FILE 4: conditional_UP_counts_SPY.csv
  Contains: Sample sizes (number of days) for each correlation
  Structure: Same layout as correlation matrix
  Values: Day counts (e.g., 30, 50, 100)

  How to use:
    • Check sample size for your signal
    • Prefer n > 50 for reliability
    • Be cautious with n < 30

Replace "UP" with "DOWN" to analyze signals after big down moves (≤-0.3%)."""

    axes[1].text(0.06, 0.90, csv_text, fontsize=8.3, va='top',
                 linespacing=1.5, family='monospace', color='#263238')

    rect = mpatches.Rectangle((0.04, 0.01), 0.92, 0.97,
                              fill=False, edgecolor='#2e7d32',
                              linewidth=1.5, transform=axes[1].transAxes)
    axes[1].add_patch(rect)

    # === PRACTICAL EXAMPLE ===
    axes[2].axis('off')
    axes[2].text(0.05, 0.98, 'STEP-BY-STEP EXAMPLE: FINDING A TRADE',
                 fontsize=13, fontweight='bold', color='#1a237e', va='top')

    example_text = """
SCENARIO: You want to find a tradeable signal for SPY

STEP 1: Open conditional_UP_top_SPY.csv in Excel or similar
  → This shows the top 20 signals after big UP moves

STEP 2: Look at the first row (strongest signal):
  predictor_time:  10:00
  target_time:     10:15
  correlation:     -0.7801
  p_value:         0.0000
  n_days:          73
  separation_min:  15

STEP 3: Interpret the signal:
  ✓ When SPY has a big UP move at 10:00 AM (≥+0.3%)
  ✓ The 10:15 AM bar tends to move DOWN (r = -0.78, strong reversal)
  ✓ This is extremely significant (p < 0.001)
  ✓ It happened 73 times in our 5-year dataset
  ✓ Time lag is only 15 minutes (quick trade)

STEP 4: Plan the trade:
  Entry:    Wait for 10:00 AM bar to close with ≥+0.3% gain
            SHORT SPY at 10:01 AM (immediately after close)

  Target:   Cover position at 10:15 AM
            Expect downward movement (mean reversion)

  Stop:     If price continues up another +0.15%
            Exit to limit losses

  Size:     Full position (r = -0.78 is very strong, n = 73 is good)

STEP 5: Monitor live:
  • Track this signal for 10-20 occurrences
  • Calculate your actual win rate
  • Compare to expected (r = -0.78 suggests ~78% directional accuracy)
  • Adjust strategy if live results differ significantly

STEP 6: Expand to other signals:
  • Review rows 2-5 in the top file for alternative signals
  • Check conditional_DOWN_top_SPY.csv for down move signals
  • Repeat for QQQ and IWM once comfortable with SPY"""

    axes[2].text(0.06, 0.89, example_text, fontsize=8.3, va='top',
                 linespacing=1.5, family='monospace', color='#263238')

    rect = mpatches.Rectangle((0.04, 0.01), 0.92, 0.97,
                              fill=False, edgecolor='#d32f2f',
                              linewidth=1.5, transform=axes[2].transAxes)
    axes[2].add_patch(rect)

    plt.tight_layout(pad=1.5)
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Guide Page 2 created")


if __name__ == '__main__':
    create_strategy_document()
    create_interpretation_guide()
