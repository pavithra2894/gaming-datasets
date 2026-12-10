"""Matplotlib visualization generator matching Milestone 2 expected charts (P06-P10)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "gpa_mpl_cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.analysis.analysis import analyze_relationship, get_gaming_rankings
from backend.functions.helper_functions import (
    CHARTS_OUTPUT_DIR,
    CLEANED_DATA_PATH,
    ensure_directory,
    load_dataset,
)

PALETTE = {
    "bg": "#0f172a",
    "panel": "#1e293b",
    "text": "#f8fafc",
    "muted": "#94a3b8",
    "cyan": "#38bdf8",
    "emerald": "#10b981",
    "amber": "#f59e0b",
    "rose": "#f43f5e",
    "violet": "#a855f7",
    "grid": "#334155",
}


def _apply_dark_style(ax: plt.Axes, fig: plt.Figure, title: str, xlabel: str = "", ylabel: str = "") -> None:
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.set_facecolor(PALETTE["panel"])
    ax.set_title(title, color=PALETTE["text"], fontsize=13, fontweight="bold", pad=12)
    if xlabel:
        ax.set_xlabel(xlabel, color=PALETTE["muted"], fontsize=10, labelpad=8)
    if ylabel:
        ax.set_ylabel(ylabel, color=PALETTE["muted"], fontsize=10, labelpad=8)
    ax.tick_params(colors=PALETTE["muted"], labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(PALETTE["grid"])
    ax.grid(color=PALETTE["grid"], linestyle="--", linewidth=0.6, alpha=0.6)


def plot_gaming_vs_sleep(df: pd.DataFrame, output_dir: Path) -> Path:
    """P06: Comparison chart of Daily Gaming Hours vs Sleep Hours across U0001-U0010."""
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=150)
    _apply_dark_style(ax, fig, "P06: Daily Gaming Hours vs Sleep Hours (U0001-U0010)", "User ID", "Hours / Day")

    x = np.arange(len(df))
    width = 0.36
    b1 = ax.bar(x - width / 2, df["Daily_Gaming_Hours"], width, label="Daily Gaming Hours", color=PALETTE["cyan"], zorder=3)
    b2 = ax.bar(x + width / 2, df["Sleep_Hours"], width, label="Sleep Hours", color=PALETTE["emerald"], zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(df["User_ID"])
    ax.set_ylim(0, 9.5)

    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.15, f"{h:.1f}", ha="center", va="bottom", color=PALETTE["text"], fontsize=7.5)

    ax.legend(loc="upper right", facecolor=PALETTE["bg"], edgecolor=PALETTE["grid"], labelcolor=PALETTE["text"], fontsize=8.5)
    fig.tight_layout()
    out_path = output_dir / "gaming_vs_sleep_comparison.png"
    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_gaming_vs_score_scatter(df: pd.DataFrame, output_dir: Path) -> Path:
    """P07: Scatter plot of Daily Gaming Hours vs Academic/Work Score."""
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    _apply_dark_style(ax, fig, "P07: Gaming Hours vs Academic / Work Score (Scatter Plot)", "Daily Gaming Hours", "Academic or Work Score")

    color_map = {"Positive": PALETTE["emerald"], "Neutral": PALETTE["amber"], "Negative": PALETTE["rose"]}
    for impact, group in df.groupby("Performance_Impact"):
        ax.scatter(
            group["Daily_Gaming_Hours"],
            group["Academic_or_Work_Score"],
            s=95,
            color=color_map.get(impact, PALETTE["cyan"]),
            label=impact,
            zorder=4,
            edgecolors=PALETTE["text"],
            linewidths=0.7,
        )

    for _, row in df.iterrows():
        ax.text(row["Daily_Gaming_Hours"] + 0.08, row["Academic_or_Work_Score"] + 0.8, row["User_ID"], color=PALETTE["text"], fontsize=8)

    ax.set_xlim(0.4, 6.2)
    ax.set_ylim(45, 100)
    ax.legend(title="Performance Impact", loc="upper right", facecolor=PALETTE["bg"], edgecolor=PALETTE["grid"], labelcolor=PALETTE["text"], fontsize=8)
    fig.tight_layout()
    out_path = output_dir / "gaming_vs_score_scatter.png"
    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_gaming_vs_productivity(df: pd.DataFrame, output_dir: Path) -> Path:
    """P08: Comparison chart of Daily Gaming Hours vs Productivity Score by Gaming Bracket."""
    rel = pd.DataFrame(analyze_relationship(df)["by_gaming_bracket"])
    fig, ax1 = plt.subplots(figsize=(9, 4.8), dpi=150)
    _apply_dark_style(ax1, fig, "P08: Gaming Bracket vs Average Productivity Score", "Daily Gaming Bracket", "Avg Productivity Level (0-100)")

    x = np.arange(len(rel))
    bars = ax1.bar(x, rel["avg_productivity"], width=0.45, color=PALETTE["violet"], label="Avg Productivity", zorder=3)
    ax1.set_xticks(x)
    ax1.set_xticklabels(rel["Gaming_Bracket"])
    ax1.set_ylim(0, 105)

    for bar in bars:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.1f}", ha="center", va="bottom", color=PALETTE["text"], fontsize=8.5)

    ax2 = ax1.twinx()
    ax2.plot(x, rel["avg_daily_hours"], color=PALETTE["amber"], marker="s", linewidth=2.4, label="Avg Daily Gaming (h)", zorder=4)
    ax2.set_ylabel("Avg Daily Gaming Hours", color=PALETTE["amber"], fontsize=10)
    ax2.set_ylim(0, 6.5)
    ax2.tick_params(colors=PALETTE["amber"], labelsize=9)
    ax2.spines["right"].set_color(PALETTE["amber"])

    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="upper right", facecolor=PALETTE["bg"], edgecolor=PALETTE["grid"], labelcolor=PALETTE["text"], fontsize=8)

    fig.tight_layout()
    out_path = output_dir / "gaming_vs_productivity_comparison.png"
    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_user_gaming_rankings(df: pd.DataFrame, output_dir: Path) -> Path:
    """P09: Horizontal ranking bar chart from most to least daily gaming hours."""
    ranked = pd.DataFrame(get_gaming_rankings(df)).sort_values("Daily_Gaming_Hours", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    _apply_dark_style(ax, fig, "P09: User Ranking by Daily Gaming Hours (U0001-U0010)", "Daily Gaming Hours", "User ID")

    colors = [PALETTE["emerald"] if h <= 2.0 else (PALETTE["amber"] if h <= 3.5 else PALETTE["rose"]) for h in ranked["Daily_Gaming_Hours"]]
    bars = ax.barh(ranked["User_ID"], ranked["Daily_Gaming_Hours"], color=colors, height=0.6, zorder=3)
    ax.set_xlim(0, 6.8)

    for bar, gt in zip(bars, ranked["Game_Type"]):
        w = bar.get_width()
        ax.text(w + 0.1, bar.get_y() + bar.get_height() / 2, f"{w:.1f}h ({gt})", va="center", color=PALETTE["text"], fontsize=8.5)

    fig.tight_layout()
    out_path = output_dir / "user_gaming_rankings.png"
    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_performance_impact_distribution(df: pd.DataFrame, output_dir: Path) -> Path:
    """P10: Category distribution of recorded Performance_Impact labels."""
    imp = pd.DataFrame(analyze_relationship(df)["by_impact"])
    fig, ax = plt.subplots(figsize=(8.8, 4.6), dpi=150)
    _apply_dark_style(ax, fig, "P10: Performance Impact Category Distribution (U0001-U0010)", "Performance Impact", "Number of Users")

    color_map = {"Positive": PALETTE["emerald"], "Neutral": PALETTE["amber"], "Negative": PALETTE["rose"]}
    colors = [color_map.get(c, PALETTE["cyan"]) for c in imp["Performance_Impact"]]
    bars = ax.bar(imp["Performance_Impact"], imp["users"], width=0.48, color=colors, zorder=3)
    ax.set_ylim(0, max(5, imp["users"].max() + 1.5))

    for bar, hrs in zip(bars, imp["avg_daily_gaming"]):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.12, f"{int(h)} users\n(avg {hrs:.2f}h/day)", ha="center", va="bottom", color=PALETTE["text"], fontsize=8.5)

    fig.tight_layout()
    out_path = output_dir / "performance_impact_distribution.png"
    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def create_visualizations(
    csv_path: Path | str = CLEANED_DATA_PATH,
    output_dir: Path | str = CHARTS_OUTPUT_DIR,
) -> dict[str, Path]:
    """Create all Matplotlib charts for P06-P10 and return chart name -> file path."""
    df = load_dataset(csv_path)
    out = ensure_directory(Path(output_dir))
    for old_png in out.glob("*.png"):
        old_png.unlink()
    return {
        "gaming_vs_sleep_comparison": plot_gaming_vs_sleep(df, out),
        "gaming_vs_score_scatter": plot_gaming_vs_score_scatter(df, out),
        "gaming_vs_productivity_comparison": plot_gaming_vs_productivity(df, out),
        "user_gaming_rankings": plot_user_gaming_rankings(df, out),
        "performance_impact_distribution": plot_performance_impact_distribution(df, out),
    }


if __name__ == "__main__":
    charts = create_visualizations()
    for name, path in charts.items():
        print(f"Created chart [{name}]: {path}")
