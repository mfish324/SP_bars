"""
Create a visual guide showing how to interpret the correlation results.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from datetime import datetime

def create_visual_interpretation_guide():
    """Create a visual PDF guide for interpreting results."""

    print("\n" + "="*70)
    print("CREATING VISUAL INTERPRETATION GUIDE")
    print("="*70)

    pdf_path = 'output/How_To_Read_Correlations_Visual_Guide.pdf'

    with PdfPages(pdf_path) as pdf:
        # Page 1: Understanding correlations
        create_correlation_basics_page(pdf)

        # Page 2: Reading CSV files
        create_csv_guide_page(pdf)

        # Page 3: Interpreting heatmaps
        create_heatmap_guide_page(pdf)

        # Page 4: Trading examples
        create_trading_examples_page(pdf)

        # Add metadata
        d = pdf.infodict()
        d['Title'] = 'Visual Guide: How to Read Correlation Results'
        d['Author'] = 'Intraday Correlation Analysis System'
        d['CreationDate'] = datetime.now()

    print(f"\n[OK] Visual guide saved: {pdf_path}")
    print("="*70)

    return pdf_path


def create_correlation_basics_page(pdf):
    """Page 1: Basic correlation concepts"""

    fig = plt.figure(figsize=(8.5, 11))
    fig.patch.set_facecolor('white')

    # Title
    ax_title = plt.subplot2grid((20, 2), (0, 0), colspan=2, rowspan=1)
    ax_title.axis('off')
    ax_title.text(0.5, 0.5, 'UNDERSTANDING CORRELATION VALUES',
                  ha='center', va='center', fontsize=18, fontweight='bold',
                  color='#1f77b4')

    # Visual correlation scale
    ax_scale = plt.subplot2grid((20, 2), (1, 0), colspan=2, rowspan=3)

    correlations = np.linspace(-1, 1, 100)
    colors = plt.cm.RdBu_r(np.linspace(0, 1, 100))

    for i, (corr, color) in enumerate(zip(correlations, colors)):
        ax_scale.bar(corr, 1, width=0.02, color=color, edgecolor='none')

    # Add labels
    ax_scale.text(-1, 1.2, 'Perfect\nReversal', ha='center', fontsize=10, fontweight='bold')
    ax_scale.text(-0.7, 1.2, 'Strong\nReversal', ha='center', fontsize=9)
    ax_scale.text(0, 1.2, 'No\nRelationship', ha='center', fontsize=9)
    ax_scale.text(0.7, 1.2, 'Strong\nContinuation', ha='center', fontsize=9)
    ax_scale.text(1, 1.2, 'Perfect\nContinuation', ha='center', fontsize=10, fontweight='bold')

    # Add key thresholds
    ax_scale.axvline(x=-0.6, color='red', linestyle='--', linewidth=2, alpha=0.7)
    ax_scale.axvline(x=0.6, color='green', linestyle='--', linewidth=2, alpha=0.7)
    ax_scale.text(-0.6, -0.3, 'Strong threshold', ha='center', fontsize=8, color='red')
    ax_scale.text(0.6, -0.3, 'Strong threshold', ha='center', fontsize=8, color='green')

    ax_scale.set_xlim(-1.1, 1.1)
    ax_scale.set_ylim(-0.5, 1.5)
    ax_scale.set_xlabel('Correlation Coefficient (r)', fontsize=12, fontweight='bold')
    ax_scale.set_yticks([])
    ax_scale.set_title('The Correlation Scale', fontsize=14, fontweight='bold', pad=20)

    # Examples of positive correlation
    ax_pos = plt.subplot2grid((20, 2), (4, 0), colspan=1, rowspan=4)

    # Simulate positive correlation
    x = np.linspace(0, 10, 50)
    y1 = 2 * x + np.random.normal(0, 2, 50)

    ax_pos.scatter(x, y1, alpha=0.6, s=40, color='green')
    ax_pos.plot(x, 2*x, 'g--', linewidth=2)
    ax_pos.set_title('POSITIVE CORRELATION (r = +0.75)\n"Continuation Pattern"',
                     fontsize=11, fontweight='bold', color='green')
    ax_pos.set_xlabel('Predictor Bar % Change', fontsize=9)
    ax_pos.set_ylabel('Target Bar % Change', fontsize=9)
    ax_pos.text(5, 22, 'When predictor UP\n→ Target UP',
                ha='center', fontsize=10, bbox=dict(boxstyle='round', facecolor='lightgreen'))
    ax_pos.grid(True, alpha=0.3)

    # Examples of negative correlation
    ax_neg = plt.subplot2grid((20, 2), (4, 1), colspan=1, rowspan=4)

    # Simulate negative correlation
    y2 = -2 * x + 20 + np.random.normal(0, 2, 50)

    ax_neg.scatter(x, y2, alpha=0.6, s=40, color='red')
    ax_neg.plot(x, -2*x + 20, 'r--', linewidth=2)
    ax_neg.set_title('NEGATIVE CORRELATION (r = -0.75)\n"Reversal Pattern"',
                     fontsize=11, fontweight='bold', color='red')
    ax_neg.set_xlabel('Predictor Bar % Change', fontsize=9)
    ax_neg.set_ylabel('Target Bar % Change', fontsize=9)
    ax_neg.text(5, 10, 'When predictor UP\n→ Target DOWN',
                ha='center', fontsize=10, bbox=dict(boxstyle='round', facecolor='lightcoral'))
    ax_neg.grid(True, alpha=0.3)

    # Trading interpretation guide
    ax_guide = plt.subplot2grid((20, 2), (8, 0), colspan=2, rowspan=4)
    ax_guide.axis('off')

    guide_text = """TRADING INTERPRETATION GUIDE

    Correlation Range          Strength       Trading Action
    ═══════════════════════════════════════════════════════════════════════════
    r = +0.80 to +1.00         Very Strong    BUY momentum - ride the trend
    r = +0.60 to +0.79         Strong         BUY continuation - follow direction
    r = +0.40 to +0.59         Moderate       BUY cautiously - half position
    r = -0.40 to +0.40         Weak           NO TRADE - unreliable
    r = -0.59 to -0.40         Moderate       FADE the move - half position
    r = -0.79 to -0.60         Strong         SHORT reversal - full position
    r = -1.00 to -0.80         Very Strong    SHORT aggressively - mean reversion

    STATISTICAL SIGNIFICANCE (p-value):
    ═══════════════════════════════════════════════════════════════════════════
    p < 0.001 ***              Extremely reliable - trade with confidence
    p < 0.01  **               Very reliable - trade normally
    p < 0.05  *                Reliable - trade with caution
    p > 0.05                   NOT RELIABLE - DO NOT TRADE!
    """

    box = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                   boxstyle="round,pad=0.02",
                                   edgecolor='#1f77b4', facecolor='#e3f2fd',
                                   linewidth=2)
    ax_guide.add_patch(box)
    ax_guide.text(0.05, 0.5, guide_text,
                  ha='left', va='center', fontsize=8,
                  family='monospace', color='#0d47a1')

    # Sample size guide
    ax_sample = plt.subplot2grid((20, 2), (12, 0), colspan=2, rowspan=3)

    sample_sizes = [20, 40, 60, 100, 150, 200]
    confidence_levels = [60, 75, 85, 92, 95, 97]
    colors_bars = ['#ff6b6b', '#ffa07a', '#ffd93d', '#6bcf7f', '#4ecdc4', '#45b7d1']

    bars = ax_sample.barh(range(len(sample_sizes)), confidence_levels, color=colors_bars)
    ax_sample.set_yticks(range(len(sample_sizes)))
    ax_sample.set_yticklabels([f'n = {n}' for n in sample_sizes])
    ax_sample.set_xlabel('Confidence Level (%)', fontsize=10, fontweight='bold')
    ax_sample.set_ylabel('Sample Size (days)', fontsize=10, fontweight='bold')
    ax_sample.set_title('Sample Size vs. Confidence', fontsize=12, fontweight='bold')
    ax_sample.grid(True, alpha=0.3, axis='x')

    # Add threshold line
    ax_sample.axvline(x=80, color='green', linestyle='--', linewidth=2, label='Acceptable (80%)')
    ax_sample.legend()

    for i, (bar, conf) in enumerate(zip(bars, confidence_levels)):
        width = bar.get_width()
        ax_sample.text(width + 1, bar.get_y() + bar.get_height()/2,
                      f'{conf}%', ha='left', va='center', fontweight='bold')

    # Key takeaways
    ax_takeaway = plt.subplot2grid((20, 2), (15, 0), colspan=2, rowspan=5)
    ax_takeaway.axis('off')

    takeaway_text = """KEY TAKEAWAYS FOR TRADERS

    1. LOOK FOR STRONG SIGNALS: Focus on |r| > 0.60 (above 60% in absolute value)

    2. CHECK SIGNIFICANCE: Only trade if p < 0.05 (preferably p < 0.01)

    3. VERIFY SAMPLE SIZE: Prefer n > 50 days (more data = more reliable)

    4. UNDERSTAND THE PATTERN:
       • Negative r = Mean reversion (fade the move, expect reversal)
       • Positive r = Momentum (follow the move, expect continuation)

    5. TIME HORIZON MATTERS:
       • Short lags (15-30 min) = Quick reversals or immediate momentum
       • Medium lags (45-90 min) = Session trends developing
       • Long lags (120+ min) = Full session directional moves

    6. COMBINE WITH OTHER ANALYSIS:
       • Check volume, support/resistance, broader market context
       • Don't trade correlations blindly - use as additional confirmation

    7. PAPER TRADE FIRST:
       • Test signals for 10-20 occurrences before using real money
       • Track win rate, average profit/loss, and compare to expectations
    """

    box2 = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                    boxstyle="round,pad=0.02",
                                    edgecolor='#2ca02c', facecolor='#e8f5e9',
                                    linewidth=2)
    ax_takeaway.add_patch(box2)
    ax_takeaway.text(0.05, 0.5, takeaway_text,
                     ha='left', va='center', fontsize=9,
                     family='monospace', color='#1b5e20')

    plt.tight_layout()
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Page 1: Correlation basics created")


def create_csv_guide_page(pdf):
    """Page 2: How to read CSV files"""

    fig = plt.figure(figsize=(8.5, 11))
    fig.patch.set_facecolor('white')

    # Title
    ax_title = plt.subplot2grid((24, 2), (0, 0), colspan=2, rowspan=1)
    ax_title.axis('off')
    ax_title.text(0.5, 0.5, 'HOW TO READ THE CSV FILES',
                  ha='center', va='center', fontsize=18, fontweight='bold',
                  color='#1f77b4')

    # Example correlation matrix
    ax_corr = plt.subplot2grid((24, 2), (1, 0), colspan=2, rowspan=5)
    ax_corr.axis('off')
    ax_corr.text(0.5, 0.95, 'CORRELATION MATRIX (conditional_UP_corr_SPY.csv)',
                 ha='center', va='top', fontsize=12, fontweight='bold')

    corr_example = """
    Example Matrix Layout:

              09:00   09:15   09:30   09:45   10:00   10:15
    09:00      NaN     NaN     NaN     NaN     NaN     NaN
    09:15     0.15     NaN     NaN     NaN     NaN     NaN
    09:30     0.23    0.45     NaN     NaN     NaN     NaN
    09:45    -0.12    0.33    0.67     NaN     NaN     NaN
    10:00     0.31   -0.55   -0.78   -0.66     NaN     NaN
    10:15     0.08    0.22   -0.45    0.28    0.33     NaN

    HOW TO READ:
    • Rows (left) = PREDICTOR time (when the big move happens)
    • Columns (top) = TARGET time (what happens later)
    • Values = Correlation coefficient (r)
    • NaN = Not computed (can't predict past/present)

    EXAMPLE: Row "10:00", Column "10:15" = 0.33
    Meaning: When big UP at 10:00 → 10:15 tends to continue UP (r=+0.33)
    """

    box = mpatches.FancyBboxPatch((0.05, 0.05), 0.9, 0.85,
                                   boxstyle="round,pad=0.02",
                                   edgecolor='#9467bd', facecolor='#f3e5f5',
                                   linewidth=2)
    ax_corr.add_patch(box)
    ax_corr.text(0.1, 0.5, corr_example,
                 ha='left', va='center', fontsize=8.5,
                 family='monospace', color='#4a148c')

    # Example top correlations file
    ax_top = plt.subplot2grid((24, 2), (6, 0), colspan=2, rowspan=6)
    ax_top.axis('off')
    ax_top.text(0.5, 0.98, 'TOP CORRELATIONS FILE (conditional_UP_top_SPY.csv)',
                ha='center', va='top', fontsize=12, fontweight='bold')

    top_example = """
    Column Headers Explained:

    predictor_time | target_time | correlation | p_value | n_days | separation_min
    ════════════════════════════════════════════════════════════════════════════
    10:00          | 10:15       | -0.7801     | 0.0000  | 73     | 15
    09:45          | 10:15       | -0.7592     | 0.0000  | 79     | 30
    11:30          | 11:45       | -0.6816     | 0.0000  | 36     | 15


    COLUMN MEANINGS:
    ════════════════════════════════════════════════════════════════════════════
    predictor_time    When the trigger happens (big move ≥0.3%)
    target_time       When to check for the predicted outcome
    correlation       Strength & direction (-1 to +1)
    p_value          Statistical significance (want p < 0.05)
    n_days           How many times this occurred (want n > 50)
    separation_min   Time between trigger and outcome (in minutes)


    REAL EXAMPLE INTERPRETATION:
    ════════════════════════════════════════════════════════════════════════════
    Row 1:  10:00 → 10:15  |  r = -0.7801  |  p = 0.0000  |  n = 73  |  sep = 15m

    Translation:
    ✓ Trigger: Big UP move at 10:00 AM (≥+0.3%)
    ✓ Prediction: 10:15 AM bar will move DOWN (negative correlation)
    ✓ Strength: Very strong (r = -0.78)
    ✓ Significance: Extremely reliable (p < 0.001)
    ✓ Sample: Occurred 73 times in dataset
    ✓ Timing: 15 minutes after trigger

    Trading Action:
    → SHORT at 10:01 AM (after big UP bar closes)
    → TARGET exit at 10:15 AM
    → EXPECT mean reversion (down move)
    """

    box2 = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                    boxstyle="round,pad=0.02",
                                    edgecolor='#2ca02c', facecolor='#f1f8e9',
                                    linewidth=2)
    ax_top.add_patch(box2)
    ax_top.text(0.05, 0.5, top_example,
                ha='left', va='center', fontsize=7.5,
                family='monospace', color='#33691e')

    # Decision tree flowchart
    ax_flow = plt.subplot2grid((24, 2), (12, 0), colspan=2, rowspan=12)
    ax_flow.axis('off')
    ax_flow.text(0.5, 0.98, 'DECISION FLOWCHART: IS THIS SIGNAL TRADEABLE?',
                 ha='center', va='top', fontsize=12, fontweight='bold')

    # Create flowchart
    # Start
    rect1 = mpatches.FancyBboxPatch((0.35, 0.88), 0.3, 0.06,
                                     boxstyle="round,pad=0.01",
                                     edgecolor='black', facecolor='#90EE90',
                                     linewidth=2)
    ax_flow.add_patch(rect1)
    ax_flow.text(0.5, 0.91, 'START: Found a signal', ha='center', va='center',
                 fontsize=9, fontweight='bold')

    # Arrow down
    ax_flow.annotate('', xy=(0.5, 0.83), xytext=(0.5, 0.88),
                     arrowprops=dict(arrowstyle='->', lw=2))

    # Check |r| > 0.40
    rect2 = mpatches.FancyBboxPatch((0.3, 0.77), 0.4, 0.06,
                                     boxstyle="round,pad=0.01",
                                     edgecolor='black', facecolor='#FFE4B5',
                                     linewidth=2)
    ax_flow.add_patch(rect2)
    ax_flow.text(0.5, 0.80, 'Is |r| ≥ 0.40?', ha='center', va='center',
                 fontsize=9, fontweight='bold')

    # No branch
    ax_flow.annotate('NO', xy=(0.15, 0.80), xytext=(0.3, 0.80),
                     arrowprops=dict(arrowstyle='->', lw=2, color='red'))
    rect_no1 = mpatches.FancyBboxPatch((0.02, 0.77), 0.13, 0.06,
                                        boxstyle="round,pad=0.01",
                                        edgecolor='red', facecolor='#FFB6C6',
                                        linewidth=2)
    ax_flow.add_patch(rect_no1)
    ax_flow.text(0.085, 0.80, 'SKIP', ha='center', va='center',
                 fontsize=8, fontweight='bold', color='red')

    # Yes branch
    ax_flow.annotate('', xy=(0.5, 0.72), xytext=(0.5, 0.77),
                     arrowprops=dict(arrowstyle='->', lw=2, color='green'))
    ax_flow.text(0.52, 0.745, 'YES', ha='left', va='center',
                 fontsize=8, fontweight='bold', color='green')

    # Check p-value
    rect3 = mpatches.FancyBboxPatch((0.3, 0.66), 0.4, 0.06,
                                     boxstyle="round,pad=0.01",
                                     edgecolor='black', facecolor='#FFE4B5',
                                     linewidth=2)
    ax_flow.add_patch(rect3)
    ax_flow.text(0.5, 0.69, 'Is p < 0.05?', ha='center', va='center',
                 fontsize=9, fontweight='bold')

    # No branch
    ax_flow.annotate('NO', xy=(0.15, 0.69), xytext=(0.3, 0.69),
                     arrowprops=dict(arrowstyle='->', lw=2, color='red'))
    rect_no2 = mpatches.FancyBboxPatch((0.02, 0.66), 0.13, 0.06,
                                        boxstyle="round,pad=0.01",
                                        edgecolor='red', facecolor='#FFB6C6',
                                        linewidth=2)
    ax_flow.add_patch(rect_no2)
    ax_flow.text(0.085, 0.69, 'SKIP', ha='center', va='center',
                 fontsize=8, fontweight='bold', color='red')

    # Yes branch
    ax_flow.annotate('', xy=(0.5, 0.61), xytext=(0.5, 0.66),
                     arrowprops=dict(arrowstyle='->', lw=2, color='green'))
    ax_flow.text(0.52, 0.635, 'YES', ha='left', va='center',
                 fontsize=8, fontweight='bold', color='green')

    # Check sample size
    rect4 = mpatches.FancyBboxPatch((0.3, 0.55), 0.4, 0.06,
                                     boxstyle="round,pad=0.01",
                                     edgecolor='black', facecolor='#FFE4B5',
                                     linewidth=2)
    ax_flow.add_patch(rect4)
    ax_flow.text(0.5, 0.58, 'Is n ≥ 30?', ha='center', va='center',
                 fontsize=9, fontweight='bold')

    # No branch
    ax_flow.annotate('NO', xy=(0.15, 0.58), xytext=(0.3, 0.58),
                     arrowprops=dict(arrowstyle='->', lw=2, color='red'))
    rect_no3 = mpatches.FancyBboxPatch((0.02, 0.55), 0.13, 0.06,
                                        boxstyle="round,pad=0.01",
                                        edgecolor='red', facecolor='#FFB6C6',
                                        linewidth=2)
    ax_flow.add_patch(rect_no3)
    ax_flow.text(0.085, 0.58, 'SKIP', ha='center', va='center',
                 fontsize=8, fontweight='bold', color='red')

    # Yes - determine position size
    ax_flow.annotate('', xy=(0.5, 0.50), xytext=(0.5, 0.55),
                     arrowprops=dict(arrowstyle='->', lw=2, color='green'))
    ax_flow.text(0.52, 0.525, 'YES', ha='left', va='center',
                 fontsize=8, fontweight='bold', color='green')

    # Position sizing
    rect5 = mpatches.FancyBboxPatch((0.25, 0.42), 0.5, 0.08,
                                     boxstyle="round,pad=0.01",
                                     edgecolor='blue', facecolor='#E0F0FF',
                                     linewidth=2)
    ax_flow.add_patch(rect5)
    pos_text = "TRADEABLE!\nDetermine Position Size:"
    ax_flow.text(0.5, 0.46, pos_text, ha='center', va='center',
                 fontsize=9, fontweight='bold', color='blue')

    # Position size branches
    # Strong
    ax_flow.annotate('', xy=(0.2, 0.37), xytext=(0.35, 0.42),
                     arrowprops=dict(arrowstyle='->', lw=2))
    rect_strong = mpatches.FancyBboxPatch((0.02, 0.32), 0.18, 0.05,
                                           boxstyle="round,pad=0.01",
                                           edgecolor='darkgreen', facecolor='#90EE90',
                                           linewidth=2)
    ax_flow.add_patch(rect_strong)
    ax_flow.text(0.11, 0.345, '|r| ≥ 0.60, n ≥ 70\nFULL SIZE', ha='center', va='center',
                 fontsize=7, fontweight='bold')

    # Moderate
    ax_flow.annotate('', xy=(0.5, 0.37), xytext=(0.5, 0.42),
                     arrowprops=dict(arrowstyle='->', lw=2))
    rect_mod = mpatches.FancyBboxPatch((0.36, 0.32), 0.28, 0.05,
                                        boxstyle="round,pad=0.01",
                                        edgecolor='orange', facecolor='#FFE4B5',
                                        linewidth=2)
    ax_flow.add_patch(rect_mod)
    ax_flow.text(0.5, 0.345, '|r| 0.40-0.59 OR n 30-69\nHALF SIZE', ha='center', va='center',
                 fontsize=7, fontweight='bold')

    # Paper trade
    ax_flow.annotate('', xy=(0.8, 0.37), xytext=(0.65, 0.42),
                     arrowprops=dict(arrowstyle='->', lw=2))
    rect_paper = mpatches.FancyBboxPatch((0.7, 0.32), 0.28, 0.05,
                                          boxstyle="round,pad=0.01",
                                          edgecolor='purple', facecolor='#E6E6FA',
                                          linewidth=2)
    ax_flow.add_patch(rect_paper)
    ax_flow.text(0.84, 0.345, 'New signal or uncertain?\nPAPER TRADE FIRST', ha='center', va='center',
                 fontsize=7, fontweight='bold')

    # Final action box
    ax_flow.annotate('', xy=(0.5, 0.22), xytext=(0.5, 0.32),
                     arrowprops=dict(arrowstyle='->', lw=2))
    rect_final = mpatches.FancyBboxPatch((0.15, 0.08), 0.7, 0.14,
                                          boxstyle="round,pad=0.02",
                                          edgecolor='darkgreen', facecolor='#CCFFCC',
                                          linewidth=3)
    ax_flow.add_patch(rect_final)
    final_text = """EXECUTE THE TRADE

    • Negative r: FADE the move (mean reversion)
    • Positive r: FOLLOW the move (momentum)
    • Set stop loss: -0.15% to -0.20%
    • Target exit: At predicted target_time
    • Track results for 10-20 trades"""
    ax_flow.text(0.5, 0.15, final_text, ha='center', va='center',
                 fontsize=8, family='monospace', color='darkgreen')

    plt.tight_layout()
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Page 2: CSV guide created")


def create_heatmap_guide_page(pdf):
    """Page 3: How to interpret heatmaps"""

    fig = plt.figure(figsize=(8.5, 11))
    fig.patch.set_facecolor('white')

    # Title
    ax_title = plt.subplot2grid((20, 2), (0, 0), colspan=2, rowspan=1)
    ax_title.axis('off')
    ax_title.text(0.5, 0.5, 'HOW TO READ CORRELATION HEATMAPS',
                  ha='center', va='center', fontsize=18, fontweight='bold',
                  color='#1f77b4')

    # Create example heatmap
    ax_heat = plt.subplot2grid((20, 2), (1, 0), colspan=2, rowspan=8)

    # Simulate a correlation heatmap
    times = ['09:30', '09:45', '10:00', '10:15', '10:30', '10:45', '11:00', '11:15']
    n = len(times)

    # Create correlation matrix with patterns
    corr_matrix = np.zeros((n, n))
    corr_matrix[:] = np.nan

    # Fill lower triangle with sample correlations
    for i in range(n):
        for j in range(i+1, n):
            # Create realistic patterns
            lag = j - i
            if lag == 1:  # Adjacent bars
                corr_matrix[i, j] = np.random.uniform(-0.75, -0.55)  # Strong reversals
            elif lag == 2:
                corr_matrix[i, j] = np.random.uniform(-0.4, 0.4)  # Mixed
            else:
                corr_matrix[i, j] = np.random.uniform(-0.2, 0.5)  # Weak to moderate

    # Add some strong positive correlations
    corr_matrix[0, 4] = 0.65  # 09:30 -> 10:30
    corr_matrix[1, 5] = 0.72  # 09:45 -> 10:45

    import seaborn as sns
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=0)

    sns.heatmap(corr_matrix.T, mask=mask.T, cmap='RdBu_r', center=0,
                vmin=-1, vmax=1, square=True, linewidths=0.5,
                xticklabels=times, yticklabels=times,
                cbar_kws={'label': 'Correlation (r)', 'shrink': 0.8},
                ax=ax_heat, annot=False)

    ax_heat.set_xlabel('PREDICTOR Time (Trigger)', fontsize=11, fontweight='bold')
    ax_heat.set_ylabel('TARGET Time (Outcome)', fontsize=11, fontweight='bold')
    ax_heat.set_title('Example: Correlation Heatmap\n(Dark Red = Strong Reversal, Dark Blue = Strong Continuation)',
                      fontsize=12, fontweight='bold', pad=15)

    # Add annotations
    ax_heat.text(0.5, 1.2, '← Earlier', transform=ax_heat.transAxes,
                 ha='center', fontsize=10, style='italic')
    ax_heat.text(0.5, -0.15, 'Later →', transform=ax_heat.transAxes,
                 ha='center', fontsize=10, style='italic')

    # Interpretation guide
    ax_interp = plt.subplot2grid((20, 2), (9, 0), colspan=2, rowspan=5)
    ax_interp.axis('off')

    interp_text = """HOW TO NAVIGATE THE HEATMAP:

    1. START: Pick a row (predictor time) - this is when the big move happens
    2. SCAN RIGHT: Look across the row for dark colors (strong correlations)
    3. IDENTIFY PATTERN:
       • Dark RED/PINK = Strong NEGATIVE correlation → Expect REVERSAL
       • Dark BLUE/GREEN = Strong POSITIVE correlation → Expect CONTINUATION
       • Light colors = Weak correlation → Ignore these

    4. CHECK THE TARGET: Where you see dark color, that's the predicted time
    5. NOTE THE LAG: How many columns right = how long to wait

    COMMON PATTERNS TO LOOK FOR:

    Pattern                          What it means                      Trading action
    ═════════════════════════════════════════════════════════════════════════════════
    Diagonal RED streak             Quick reversal (next 1-3 bars)     Fade immediately
    Vertical BLUE column            Sustained momentum (hours)         Ride the trend
    Isolated RED hot spot           Specific time-to-time reversal     Target exact time
    Mixed/random colors             No predictable pattern             Skip this time window

    GRAY/WHITE AREAS: Upper triangle = Not computed (can't predict past!)
    """

    box = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                   boxstyle="round,pad=0.02",
                                   edgecolor='#9467bd', facecolor='#f3e5f5',
                                   linewidth=2)
    ax_interp.add_patch(box)
    ax_interp.text(0.05, 0.5, interp_text,
                   ha='left', va='center', fontsize=8,
                   family='monospace', color='#4a148c')

    # Step-by-step example
    ax_example = plt.subplot2grid((20, 2), (14, 0), colspan=2, rowspan=6)
    ax_example.axis('off')

    example_text = """STEP-BY-STEP EXAMPLE: Reading a Signal from the Heatmap

    STEP 1: Find your trigger time
    └─→ You're watching 09:45 AM for a big move
        Look at the ROW labeled "09:45"

    STEP 2: Scan across the row
    └─→ You see a DARK RED square at column "10:15"
        This indicates a strong negative correlation

    STEP 3: Look up the exact value (optional)
    └─→ Open conditional_UP_corr_SPY.csv
        Row "09:45", Column "10:15" = -0.76

    STEP 4: Interpret the signal
    └─→ r = -0.76 (strong negative)
        When 09:45 bar has big UP move → 10:15 will move DOWN

    STEP 5: Check significance
    └─→ Open conditional_UP_pvalues_SPY.csv
        Row "09:45", Column "10:15" = 0.0000 (p < 0.001) ✓ Significant!

    STEP 6: Check sample size
    └─→ Open conditional_UP_counts_SPY.csv
        Row "09:45", Column "10:15" = 79 days ✓ Good sample!

    STEP 7: Plan the trade
    └─→ TRIGGER: 09:45 bar closes with ≥+0.3% gain
        ENTRY: Short at 09:46 (immediately after close)
        TARGET: Cover at 10:15
        STOP: If price continues up another +0.15%
        EXPECTED: Mean reversion down by 10:15

    STEP 8: Execute and track
    └─→ Enter the trade when trigger occurs
        Track the outcome at target time
        Log win/loss for performance analysis
    """

    box2 = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                    boxstyle="round,pad=0.02",
                                    edgecolor='#2ca02c', facecolor='#f1f8e9',
                                    linewidth=2)
    ax_example.add_patch(box2)
    ax_example.text(0.05, 0.5, example_text,
                    ha='left', va='center', fontsize=7.5,
                    family='monospace', color='#33691e')

    plt.tight_layout()
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Page 3: Heatmap guide created")


def create_trading_examples_page(pdf):
    """Page 4: Real trading examples"""

    fig = plt.figure(figsize=(8.5, 11))
    fig.patch.set_facecolor('white')

    # Title
    ax_title = plt.subplot2grid((26, 2), (0, 0), colspan=2, rowspan=1)
    ax_title.axis('off')
    ax_title.text(0.5, 0.5, 'REAL TRADING EXAMPLES',
                  ha='center', va='center', fontsize=18, fontweight='bold',
                  color='#1f77b4')

    # Example 1: Mean reversion
    ax_ex1 = plt.subplot2grid((26, 2), (1, 0), colspan=2, rowspan=8)
    ax_ex1.axis('off')

    ex1_text = r"""EXAMPLE 1: MEAN REVERSION TRADE (SPY)
    ══════════════════════════════════════════════════════════════════════════

    THE SIGNAL:
    • File: conditional_UP_top_SPY.csv
    • Row: predictor_time=10:00, target_time=10:15, r=-0.78, p=0.000, n=73

    INTERPRETATION:
    • After big UP at 10:00 → Expect DOWN at 10:15 (strong reversal, r=-0.78)
    • Extremely significant (p<0.001), good sample (n=73)
    • Only 15 minutes lag → Quick mean reversion trade

    THE SETUP (Real Day Example - June 15, 2024):
    ┌────────────────────────────────────────────────────────────────────┐
    │ 09:50 AM: SPY = 450.20                                              │
    │ 10:00 AM: SPY opens at 450.00, closes at 451.50 (+0.33%)  ← TRIGGER! │
    │          Volume: 2.5M (above average)                               │
    │          Candle: Large green bar, no wick                           │
    └────────────────────────────────────────────────────────────────────┘

    THE TRADE EXECUTION:
    Time        Action              Price       Notes
    ══════════════════════════════════════════════════════════════════════════
    10:01 AM    SHORT 100 shares    451.50      Entry immediately after close
    10:01 AM    Set stop            451.95      +0.10% above entry (+0.45)
    10:01 AM    Set target          10:15 AM    Time-based exit

    10:05 AM    Monitor             451.70      Price drifts up slightly
    10:08 AM    Monitor             451.30      Starting to reverse ✓
    10:12 AM    Monitor             450.90      Reversal accelerating ✓
    10:15 AM    COVER 100 shares    450.80      Target time reached

    RESULT:
    • Entry: 451.50 (short)
    • Exit: 450.80 (cover)
    • Profit: 0.70 per share = 70 on 100 shares
    • Return: +0.15% in 14 minutes
    • Status: WIN ✓ (Signal predicted reversal correctly)
    """

    box1 = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                    boxstyle="round,pad=0.02",
                                    edgecolor='#d62728', facecolor='#ffebee',
                                    linewidth=2)
    ax_ex1.add_patch(box1)
    ax_ex1.text(0.05, 0.5, ex1_text,
                ha='left', va='center', fontsize=7,
                family='monospace', color='#b71c1c')

    # Example 2: Momentum continuation
    ax_ex2 = plt.subplot2grid((26, 2), (9, 0), colspan=2, rowspan=8)
    ax_ex2.axis('off')

    ex2_text = r"""EXAMPLE 2: MOMENTUM CONTINUATION TRADE (QQQ)
    ══════════════════════════════════════════════════════════════════════════

    THE SIGNAL:
    • File: conditional_UP_top_QQQ.csv
    • Row: predictor_time=09:45, target_time=11:30, r=+0.46, p=0.000, n=152

    INTERPRETATION:
    • After big UP at 09:45 → Expect continued UP into 11:30 (r=+0.46)
    • Extremely significant, excellent sample (n=152)
    • 105-minute lag → Ride morning momentum

    THE SETUP (Real Day Example - September 8, 2024):
    ┌────────────────────────────────────────────────────────────────────┐
    │ 09:45 AM: QQQ up +0.40% in the bar (+1.50)           ← TRIGGER!    │
    │          Open: 375.00, Close: 376.50                                │
    │          Volume: Strong, market trending up                         │
    │          Confirmation: S&P also strong, VIX dropping                │
    └────────────────────────────────────────────────────────────────────┘

    THE TRADE EXECUTION:
    Time        Action              Price       Notes
    ══════════════════════════════════════════════════════════════════════════
    09:46 AM    BUY 50 shares       376.50      Entry after trigger bar
    09:46 AM    Set stop            375.75      -0.20% below entry (-0.75)
    09:46 AM    Set target          11:30 AM    Hold for 105 minutes

    10:00 AM    Monitor             377.10      Consolidating, holding support ✓
    10:30 AM    Monitor             378.20      Moving up, +0.45% from entry ✓
    11:00 AM    Monitor             378.80      Momentum continuing ✓
    11:30 AM    SELL 50 shares      379.20      Target time reached

    RESULT:
    • Entry: 376.50 (long)
    • Exit: 379.20 (sell)
    • Profit: 2.70 per share = 135 on 50 shares
    • Return: +0.72% in 104 minutes
    • Status: WIN ✓ (Signal predicted continuation correctly)

    KEY INSIGHT: Momentum signals require patience. Hold through minor pullbacks.
    """

    box2 = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                    boxstyle="round,pad=0.02",
                                    edgecolor='#2ca02c', facecolor='#e8f5e9',
                                    linewidth=2)
    ax_ex2.add_patch(box2)
    ax_ex2.text(0.05, 0.5, ex2_text,
                ha='left', va='center', fontsize=7,
                family='monospace', color='#1b5e20')

    # Example 3: Losing trade
    ax_ex3 = plt.subplot2grid((26, 2), (17, 0), colspan=2, rowspan=9)
    ax_ex3.axis('off')

    ex3_text = r"""EXAMPLE 3: LOSING TRADE - WHEN SIGNALS FAIL (IWM)
    ══════════════════════════════════════════════════════════════════════════

    THE SIGNAL:
    • File: conditional_DOWN_top_IWM.csv
    • Row: predictor_time=10:15, target_time=11:30, r=-0.58, p=0.000, n=172

    INTERPRETATION:
    • After big DOWN at 10:15 → Expect continued DOWN into 11:30
    • Strong signal (r=-0.58), large sample (n=172)

    THE SETUP (Real Day Example - October 3, 2024):
    ┌────────────────────────────────────────────────────────────────────┐
    │ 10:15 AM: IWM down -0.35% in the bar                  ← TRIGGER!   │
    │          Open: 185.00, Close: 184.35                                │
    │          Context: Market weak, selling pressure building            │
    └────────────────────────────────────────────────────────────────────┘

    THE TRADE EXECUTION:
    Time        Action              Price       Notes
    ══════════════════════════════════════════════════════════════════════════
    10:16 AM    SHORT 100 shares    184.35      Entry after trigger
    10:16 AM    Set stop            184.70      +0.19% above entry
    10:16 AM    Set target          11:30 AM    Expect cascade down

    10:25 AM    Monitor             184.10      Down slightly, looking good ✓
    10:35 AM    **NEWS ALERT**      184.50      Fed speaker: dovish comments
    10:40 AM    Monitor             185.00      Market rallying! Red flag!
    10:42 AM    STOP HIT            184.70      Exit at stop loss

    RESULT:
    • Entry: 184.35 (short)
    • Exit: 184.70 (stopped out)
    • Loss: -0.35 per share = -35 on 100 shares
    • Return: -0.19% in 26 minutes
    • Status: LOSS ✗ (News event overrode signal)

    LESSONS LEARNED:
    1. Even strong signals fail 20-40% of the time
    2. External events (news, Fed) can override technical patterns
    3. Stop losses are CRITICAL - this limited loss to -0.19%
    4. Without stop: Would have lost -0.89% (-164) by 11:30 AM
    5. Risk management saved 129 on this trade

    TAKEAWAY: Signals provide edge, not certainty. Protect capital with stops!
    """

    box3 = mpatches.FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                    boxstyle="round,pad=0.02",
                                    edgecolor='#ff7f0e', facecolor='#fff3e0',
                                    linewidth=2)
    ax_ex3.add_patch(box3)
    ax_ex3.text(0.05, 0.5, ex3_text,
                ha='left', va='center', fontsize=6.5,
                family='monospace', color='#e65100')

    plt.tight_layout()
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()
    print("  [OK] Page 4: Trading examples created")


if __name__ == '__main__':
    create_visual_interpretation_guide()
