"""
Marketing Budget Scenario Model
=================================
Models different budget allocation scenarios across marketing channels,
showing projected revenue outcomes and diminishing returns curves.

Mirrors real-world budget forecasting work done in media planning and
e-commerce advertising strategy.

Usage:
    python budget_model.py
    (No external data needed — uses simulated channel data)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({'figure.dpi': 120, 'font.family': 'sans-serif'})
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Channel Configuration ──────────────────────────────────────────────────
# Each channel has: base_roas, saturation_point, current_spend
# ROAS = Return on Ad Spend (revenue / spend)
# Saturation point = spend level where returns start significantly diminishing

CHANNELS = {
    "Google Shopping":     {"base_roas": 8.5,  "saturation": 500_000, "current_spend": 180_000},
    "Google Search":       {"base_roas": 6.2,  "saturation": 300_000, "current_spend": 120_000},
    "Performance Max":     {"base_roas": 7.1,  "saturation": 400_000, "current_spend": 90_000},
    "Meta (Social)":       {"base_roas": 3.8,  "saturation": 250_000, "current_spend": 150_000},
    "Display/Retargeting": {"base_roas": 2.9,  "saturation": 150_000, "current_spend": 60_000},
}

TOTAL_BUDGET = sum(c["current_spend"] for c in CHANNELS.values())


# ── Core Model: Diminishing Returns ───────────────────────────────────────
def channel_revenue(spend, base_roas, saturation):
    """
    Models diminishing returns using a logarithmic response curve:

        revenue = (base_roas × saturation) × log(1 + spend / saturation)

    A logarithm grows fast at first then slows — exactly how advertising
    works. Your first $10K reaches your most interested customers and converts
    well. By the time you've spent $400K, you're reaching people who've seen
    your ads many times and marginal return is tiny.

    The scale factor (base_roas × saturation) anchors the curve to realistic
    revenue numbers. For Google Shopping: 8.5 × 500,000 = 4,250,000.

    Example — Google Shopping at $180K spend:
        scale = 8.5 × 500,000 = 4,250,000
        log(1 + 180,000/500,000) = log(1.36) = 0.307
        revenue = 4,250,000 × 0.307 = ~$1.3M  (ROAS ~7.2x)
    """
    if spend <= 0:
        return 0
    scale = base_roas * saturation
    return scale * np.log1p(spend / saturation)


def marginal_roas(spend, base_roas, saturation, delta=1000):
    """
    Incremental revenue per additional $1K spend at current spend level.

        marginal ROAS = (revenue at spend + $1K) − (revenue at spend) / $1K

    Answers: "if I add one more $1,000 to this channel right now, how much
    extra revenue do I get?" This drives the Optimised scenario — always put
    the next dollar where marginal ROAS is highest.
    """
    return (channel_revenue(spend + delta, base_roas, saturation) -
            channel_revenue(spend, base_roas, saturation)) / delta


# ── Scenario Builder ───────────────────────────────────────────────────────
def build_scenarios(channels, total_budget):
    """
    Build 4 budget allocation scenarios:
    1. Current (baseline)
    2. Conservative (-20% total)
    3. Aggressive (+30% total)
    4. Optimised (same budget, reallocated to highest marginal ROAS)
    """
    scenarios = {}

    # 1. Current
    scenarios["Current"] = {ch: data["current_spend"] for ch, data in channels.items()}

    # 2. Conservative — cut proportionally
    scenarios["Conservative (-20%)"] = {
        ch: data["current_spend"] * 0.8 for ch, data in channels.items()
    }

    # 3. Aggressive — grow proportionally
    scenarios["Aggressive (+30%)"] = {
        ch: data["current_spend"] * 1.3 for ch, data in channels.items()
    }

    # 4. Optimised — reallocate same budget to highest marginal ROAS channels
    # Iteratively allocate $5K increments to whichever channel has highest mROAS
    optimised_spend = {ch: 10_000 for ch in channels}  # Floor spend per channel
    remaining = total_budget - sum(optimised_spend.values())
    increment = 5_000

    while remaining >= increment:
        best_channel = max(
            channels.keys(),
            key=lambda ch: marginal_roas(
                optimised_spend[ch],
                channels[ch]["base_roas"],
                channels[ch]["saturation"]
            )
        )
        optimised_spend[best_channel] += increment
        remaining -= increment

    scenarios["Optimised (same budget)"] = optimised_spend

    return scenarios


# ── Revenue Calculator ─────────────────────────────────────────────────────
def calculate_scenario_revenue(scenarios, channels):
    results = []
    for scenario_name, allocations in scenarios.items():
        total_spend = sum(allocations.values())
        total_revenue = sum(
            channel_revenue(
                allocations[ch],
                channels[ch]["base_roas"],
                channels[ch]["saturation"]
            )
            for ch in channels
        )
        overall_roas = total_revenue / total_spend if total_spend > 0 else 0
        results.append({
            "Scenario": scenario_name,
            "Total Spend": total_spend,
            "Total Revenue": total_revenue,
            "Overall ROAS": overall_roas,
            "Incremental vs Current": total_revenue - calculate_baseline_revenue(channels)
        })
    return pd.DataFrame(results)


def calculate_baseline_revenue(channels):
    return sum(
        channel_revenue(data["current_spend"], data["base_roas"], data["saturation"])
        for data in channels.values()
    )


# ── Plot 1: Scenario Comparison ────────────────────────────────────────────
def plot_scenario_comparison(results_df):
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    colors = sns.color_palette("Blues_d", len(results_df))

    for ax, col, label, fmt in zip(
        axes,
        ["Total Spend", "Total Revenue", "Overall ROAS"],
        ["Total Budget ($)", "Projected Revenue ($)", "Blended ROAS"],
        ["${:,.0f}", "${:,.0f}", "{:.2f}x"]
    ):
        bars = ax.bar(results_df["Scenario"], results_df[col], color=colors)
        ax.set_title(label, fontweight='bold', fontsize=12)
        ax.tick_params(axis='x', rotation=20)
        ax.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _, col=col: f"${x/1e6:.1f}M" if col != "Overall ROAS" else f"{x:.1f}x")
        )
        for bar, val in zip(bars, results_df[col]):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() * 1.01,
                    fmt.format(val), ha='center', va='bottom', fontsize=9, fontweight='bold')

    plt.suptitle("Budget Scenario Comparison", fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/01_scenario_comparison.png", bbox_inches='tight')
    plt.close()
    print("  ✓ Scenario comparison chart saved")


# ── Plot 2: Diminishing Returns Curves ────────────────────────────────────
def plot_diminishing_returns(channels):
    fig, ax = plt.subplots(figsize=(12, 6))
    spend_range = np.linspace(0, 600_000, 300)
    colors = sns.color_palette("tab10", len(channels))

    for (ch_name, ch_data), color in zip(channels.items(), colors):
        revenues = [channel_revenue(s, ch_data["base_roas"], ch_data["saturation"])
                    for s in spend_range]
        ax.plot(spend_range / 1e3, np.array(revenues) / 1e6,
                label=ch_name, linewidth=2, color=color)
        # Mark current spend
        current_rev = channel_revenue(ch_data["current_spend"],
                                      ch_data["base_roas"], ch_data["saturation"])
        ax.scatter(ch_data["current_spend"] / 1e3, current_rev / 1e6,
                   color=color, s=80, zorder=5)

    ax.set_title("Revenue Response Curves by Channel\n(dots = current spend level)",
                 fontsize=13, fontweight='bold')
    ax.set_xlabel("Spend ($K)")
    ax.set_ylabel("Projected Revenue ($M)")
    ax.legend(loc='upper left', fontsize=9)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/02_diminishing_returns.png")
    plt.close()
    print("  ✓ Diminishing returns curves saved")


# ── Plot 3: Budget Reallocation ────────────────────────────────────────────
def plot_budget_reallocation(scenarios, channels):
    current = pd.Series(scenarios["Current"])
    optimised = pd.Series(scenarios["Optimised (same budget)"])
    delta = optimised - current

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ['#d62728' if v < 0 else '#2ca02c' for v in delta]
    bars = ax.barh(delta.index, delta / 1e3, color=colors)
    ax.axvline(0, color='black', linewidth=1)
    ax.set_title("Recommended Budget Reallocation\n(Optimised vs Current, $K)",
                 fontsize=13, fontweight='bold')
    ax.set_xlabel("Change in Budget ($K)")
    for bar, val in zip(bars, delta / 1e3):
        label = f"+${val:.0f}K" if val >= 0 else f"-${abs(val):.0f}K"
        x_pos = val + 1 if val >= 0 else val - 1
        ax.text(x_pos, bar.get_y() + bar.get_height()/2,
                label, va='center', fontsize=9, fontweight='bold',
                color='#2ca02c' if val >= 0 else '#d62728')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/03_budget_reallocation.png")
    plt.close()
    print("  ✓ Budget reallocation chart saved")


# ── Print Summary ──────────────────────────────────────────────────────────
def print_summary(results_df, scenarios, channels):
    baseline = results_df[results_df["Scenario"] == "Current"]["Total Revenue"].values[0]
    optimised = results_df[results_df["Scenario"] == "Optimised (same budget)"]["Total Revenue"].values[0]
    aggressive = results_df[results_df["Scenario"] == "Aggressive (+30%)"]["Total Revenue"].values[0]
    uplift_optimised = optimised - baseline
    uplift_aggressive = aggressive - baseline

    print("\n" + "="*60)
    print("  BUDGET SCENARIO SUMMARY")
    print("="*60)
    for _, row in results_df.iterrows():
        print(f"  {row['Scenario']:<28} "
              f"Spend: ${row['Total Spend']/1e6:.2f}M  "
              f"Revenue: ${row['Total Revenue']/1e6:.2f}M  "
              f"ROAS: {row['Overall ROAS']:.2f}x")
    print("="*60)
    print("\n  KEY INSIGHTS:")
    print(f"  1. Reoptimising the same budget unlocks ${uplift_optimised/1e3:.0f}K")
    print(f"     in additional revenue with zero incremental spend.")
    print(f"  2. A 30% budget increase generates ${uplift_aggressive/1e6:.2f}M")
    print(f"     incremental revenue — a {uplift_aggressive/(TOTAL_BUDGET*0.3):.1f}x return on new investment.")
    print(f"  3. Google Shopping and Performance Max have the highest")
    print(f"     marginal ROAS and should receive budget first in any")
    print(f"     incremental scenario.")
    print("="*60 + "\n")


# ── Main ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 Running Budget Scenario Model...\n")
    scenarios = build_scenarios(CHANNELS, TOTAL_BUDGET)
    results_df = calculate_scenario_revenue(scenarios, CHANNELS)

    print("Generating charts...")
    plot_scenario_comparison(results_df)
    plot_diminishing_returns(CHANNELS)
    plot_budget_reallocation(scenarios, CHANNELS)
    print_summary(results_df, scenarios, CHANNELS)
    print(f"✅ All outputs saved to /{OUTPUT_DIR}/\n")
