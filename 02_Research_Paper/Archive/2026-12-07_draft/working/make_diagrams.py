"""Draw the research-framework and data-workflow diagrams (Figures 1 and 2) as PNG files in working/figures/."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)
NAVY, INK, FILL, HEAD, MUTED = "#1f3552", "#1a1a1a", "#f4f6f9", "#dfe6ef", "#5b6470"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Book Antiqua", "Palatino Linotype", "DejaVu Serif"]})


def box(ax, x, y, w, h, title, items, num=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.012", lw=1.1, ec=NAVY, fc=FILL))
    hh = 0.085
    ax.add_patch(FancyBboxPatch((x, y + h - hh), w, hh, boxstyle="round,pad=0.008,rounding_size=0.012", lw=1.1, ec=NAVY, fc=HEAD))
    label = f"{num}. {title}" if num else title
    ax.text(x + w / 2, y + h - hh / 2, label, ha="center", va="center", fontsize=8.6, weight="bold", color=NAVY)
    step = (h - hh - 0.03) / max(len(items), 1)
    for i, it in enumerate(items):
        ax.text(x + 0.012, y + h - hh - 0.022 - i * step, "• " + it, ha="left", va="top", fontsize=7.4, color=INK)


def arrow(ax, a, b, rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=11, lw=1.1, color=NAVY, connectionstyle=f"arc3,rad={rad}"))


def framework():
    stages = [("Data Acquisition", "UN Comtrade monthly partner-level imports (primary); NSC Kyrgyz Republic; EIA Brent; BIS exchange rates; IMF consumer prices; GPR indices"),
              ("Processing and Validation", "Cleaning and plausibility checks; unit harmonisation to net tonnes; missing months kept missing; monthly aggregation of partner rows; external validation for Kyrgyzstan"),
              ("Feature Engineering", "Historical (own lags, seasonal values); supplier (HHI, partner shares); economic (Brent, exchange rate, prices); geopolitical and shock; temporal"),
              ("Forecasting Models", "Statistical: naive, seasonal naive, 12-month mean, ETS, SARIMA; gradient boosting: LightGBM local and global; neural: MLP and GRU (global)"),
              ("Rolling-Origin Evaluation", "43 monthly origins, January 2023 to July 2026; horizons of 1, 3 and 6 months and the three-month total; as-of availability by release date; expanding window"),
              ("Performance Evaluation", "MASE; pinball loss, CRPS and interval coverage; PR-AUC and recall at a 10% alert budget; Brier score against the base rate; HHI screening benchmark"),
              ("Hypothesis Testing", "H1 global vs local (Kyrgyzstan); H2 neural vs LightGBM (shock windows); H3 supplier and shock features; H4 forecast screening vs HHI; Holm correction")]
    import textwrap
    n = len(stages)
    fig, ax = plt.subplots(figsize=(6.1, 6.6), dpi=240)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    gap = 0.022; hgt = (1 - gap * (n - 1)) / n
    for i, (title, items) in enumerate(stages):
        y = 1 - (i + 1) * hgt - i * gap
        ax.add_patch(FancyBboxPatch((0.005, y), 0.99, hgt, boxstyle="round,pad=0.004,rounding_size=0.012", lw=1.0, ec=NAVY, fc=FILL))
        ax.add_patch(FancyBboxPatch((0.005, y), 0.30, hgt, boxstyle="round,pad=0.004,rounding_size=0.012", lw=1.0, ec=NAVY, fc=HEAD))
        ax.text(0.155, y + hgt / 2, textwrap.fill(f"{i + 1}. {title}", 18), ha="center", va="center", fontsize=8.6, weight="bold", color=NAVY)
        ax.text(0.32, y + hgt / 2, textwrap.fill(items, 58), ha="left", va="center", fontsize=8.2, color=INK, linespacing=1.3)
        if i < n - 1:
            arrow(ax, (0.155, y - 0.002), (0.155, y - gap + 0.002))
    fig.savefig(OUT / "fig_framework.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def workflow():
    steps = [("UN Comtrade", "Monthly partner-level import records, HS 2710 lines"),
             ("Raw Data", "878 stored responses with a hash manifest"),
             ("Cleaning", "Net weight or kilogram quantities only; density and unit-value checks; duplicates removed"),
             ("Unit Harmonisation", "Net tonnes; litres and values never converted into mass"),
             ("Monthly Aggregation", "Sum of partner rows; absent months stay absent"),
             ("Validation", "Kyrgyz energy balance (annual volumes); NSC import values; mirror and World rows"),
             ("Modelling Dataset", "44 series from 22 economies; 22 evaluation series")]
    import textwrap
    fig, ax = plt.subplots(figsize=(6.6, 3.3), dpi=240)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    w, h, gx = 0.21, 0.40, 0.05
    pos = [(0.005 + i * (w + gx), 0.56) for i in range(4)] + [(0.005 + (3 - i) * (w + gx), 0.04) for i in range(3)]
    for i, ((t, note), (x, y)) in enumerate(zip(steps, pos)):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.005,rounding_size=0.015", lw=1.1, ec=NAVY,
                                    fc=HEAD if i in (0, len(steps) - 1) else FILL))
        ax.text(x + w / 2, y + h - 0.075, t, ha="center", va="center", fontsize=7.8, weight="bold", color=NAVY)
        ax.text(x + w / 2, y + h - 0.15, textwrap.fill(note, 22), ha="center", va="top", fontsize=7.0, color=INK, linespacing=1.25)
    for i in range(len(steps) - 1):
        (x0, y0), (x1, y1) = pos[i], pos[i + 1]
        if y0 == y1 and x1 > x0:
            arrow(ax, (x0 + w + 0.003, y0 + h / 2), (x1 - 0.003, y1 + h / 2))
        elif y0 == y1:
            arrow(ax, (x0 - 0.003, y0 + h / 2), (x1 + w + 0.003, y1 + h / 2))
        else:
            arrow(ax, (x0 + w / 2, y0 - 0.003), (x1 + w / 2, y1 + h + 0.003))
    fig.savefig(OUT / "fig_workflow.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    framework(); workflow(); print("saved", OUT)
