"""Draw the figures of the revised paper from stored data and the v1.1 result tables (no new computation of results).

usage (from 04_Experiments_and_Data): .venv/Scripts/python "../02_Research_Paper/Revision_2026-12-20/manuscript/make_figures.py"
Inputs: Datasets/research/petroleum_imports_monthly.parquet, config/shock_events.csv, Results/phase3/tables/{accuracy,coverage_by_horizon,shortfall_cases}.csv
Outputs in figures/: fig1_kyrgyz_imports, fig2_coverage_pr, figS_mase, figS_framework, figS_workflow; each as vector PDF and as PNG (600 dpi, for Word).
Fig. 2 is drawn only if the recomputed PR-AUC matches the reported 0.190 / 0.065.
"""
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from sklearn.metrics import precision_recall_curve

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "04_Experiments_and_Data"
sys.path.insert(0, str(ROOT))
from Models.metrics import pr_auc, recall_at_budget  # noqa: E402

T, OUT = ROOT / "Results" / "phase3" / "tables", HERE / "figures"
OUT.mkdir(exist_ok=True)
BLUE, ORANGE, GREY, LIGHT = "#2a5d9c", "#c8601a", "#6f6f6f", "#d9d9d9"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9, "mathtext.fontset": "stix",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "pdf.fonttype": 42})


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=600)
    plt.close(fig)


# ---------------------------------------------------------------- Fig. 1: Kyrgyz imports with the documented events of the calendar
monthly = pd.read_parquet(ROOT / "Datasets" / "research" / "petroleum_imports_monthly.parquet")
events = pd.read_csv(ROOT / "config" / "shock_events.csv", parse_dates=["start_date", "end_date"]).set_index("event_id")
X0, X1 = pd.Timestamp("2014-12-01"), pd.Timestamp("2026-11-15")
ROWS = [("Russian gasoline export ban", ["RUS_2023_GASOLINE_BAN", "RUS_2024_GASOLINE_BAN_1", "RUS_2024_GASOLINE_BAN_2", "RUS_2025_GASOLINE_BAN"], ORANGE),
        ("Russian diesel export ban", ["RUS_2023_DIESEL_BAN", "RUS_2025_DIESEL_BAN"], ORANGE),
        ("Kyrgyz supply event", ["KGZ_2017_KAZ_BORDER", "KGZ_2023_QUOTA", "KGZ_2025_SUPPLY_STRESS", "KGZ_2026_SUPPLY_CRISIS"], GREY)]
fig, ax = plt.subplots(3, 1, figsize=(6.9, 4.7), sharex=True, gridspec_kw={"height_ratios": [0.42, 1, 1], "hspace": 0.22})
for i, (name, ids, color) in enumerate(ROWS):
    for e in ids:
        a, b = events.loc[e, "start_date"], events.loc[e, "end_date"]
        b = X1 if pd.isna(b) else min(b, X1)
        ax[0].barh(-i, (b - a).days, left=a, height=0.55, color=color, linewidth=0)
ax[0].set_yticks([0, -1, -2], [r[0] for r in ROWS], fontsize=8)
ax[0].set_ylim(-2.6, 0.6)
ax[0].spines[["left", "bottom"]].set_visible(False)
ax[0].tick_params(length=0)
ax[0].set_title("(a) Documented events (event calendar)", fontsize=9, loc="left")
for a_, product, title in ((ax[1], "gasoline", "(b) Gasoline (HS 271011/12)"), (ax[2], "middle_incl_blends", "(c) Other oils including diesel and fuel oil (HS 271019/20)")):
    s = monthly[(monthly.iso3 == "KGZ") & (monthly.product_group == product)].set_index("month").import_mass_t / 1000
    s = s.reindex(pd.date_range("2015-01-01", "2026-08-01", freq="MS"))
    for m in s.index[s.isna()]:
        a_.axvspan(m - pd.Timedelta(days=15), m + pd.Timedelta(days=15), color=LIGHT, lw=0)
    a_.plot(s.index, s, color=BLUE, lw=1.1, marker="o", ms=1.6)
    a_.set_ylabel("Imports (kt a month)")
    a_.set_ylim(0, None)
    a_.set_title(title, fontsize=9, loc="left")
    a_.grid(axis="y", color="#ececec", lw=0.5)
    a_.set_axisbelow(True)
    print(product, "missing months:", [f"{m:%Y-%m}" for m in s.index[s.isna()]])
ax[2].set_xlim(X0, X1)
fig.align_ylabels(ax[1:])
fig.subplots_adjust(left=0.2, right=0.985, top=0.95, bottom=0.06)
save(fig, "fig1_kyrgyz_imports")

# ---------------------------------------------------------------- Fig. 2: coverage and precision-recall curves
ORDER = ["naive", "snaive", "mean12", "ets", "sarima", "lgbm_local", "lgbm_global", "mlp_global", "gru_global"]
SHORT = ["Naive", "S-naive", "Mean12", "ETS", "SARIMA", "LGBM-L", "LGBM-G", "MLP", "GRU"]
cov = pd.read_csv(T / "coverage_by_horizon.csv")
c3 = cov[cov.task == "m3"].set_index("model").reindex(ORDER)
cases = pd.read_csv(T / "shortfall_cases.csv")
h4 = cases[(cases.model == "lgbm_global") & cases.evaluation.astype(bool) & cases.flag_75.notna()]
y = h4.flag_75.astype(bool).to_numpy()
ap_m, ap_h = pr_auc(y, h4.p_short_75), pr_auc(y, h4.hhi_12m)
print(f"cases {len(h4)}, positives {int(y.sum())}, PR-AUC forecast {ap_m:.3f}, HHI {ap_h:.3f}, "
      f"recall@10% {recall_at_budget(y, h4.p_short_75, 0.1):.2f} / {recall_at_budget(y, h4.hhi_12m, 0.1):.2f}, distinct HHI values {h4.hhi_12m.nunique()}")
if (len(h4), int(y.sum()), round(ap_m, 3), round(ap_h, 3)) != (861, 64, 0.190, 0.065):
    sys.exit("PR-AUC does not reproduce the reported values; Fig. 2 not redrawn")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.75), gridspec_kw={"width_ratios": [1.3, 1]})
x = np.arange(len(ORDER))
a1.bar(x - 0.2, c3.cover80_raw, 0.36, label="Raw", color="#b9c4d2")
a1.bar(x + 0.2, c3.cover80, 0.36, label="Conformal", color=BLUE)
a1.axhline(0.8, color="black", linestyle="--", linewidth=0.7, label="Nominal 0.80")
a1.set_xticks(x, SHORT, fontsize=8, rotation=45, ha="right")
a1.set_ylabel("Coverage of the 80% interval")
a1.set_ylim(0, 1.15)
a1.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
a1.legend(frameon=False, fontsize=8, loc="upper center", ncol=3, columnspacing=1.2, handlelength=1.6)
a1.set_title("(a) Interval coverage, $h=3$", fontsize=9, loc="left")
for score, name, style, color in [(h4.p_short_75, f"Forecast probability ({ap_m:.3f})", "-", BLUE), (h4.hhi_12m, f"HHI ({ap_h:.3f})", "-", ORANGE)]:
    p, r, _ = precision_recall_curve(y, score.to_numpy())
    a2.step(r[:-1], p[:-1], where="post", linestyle=style, color=color, linewidth=1.1, label=name)
a2.axhline(y.mean(), color="black", linestyle=":", linewidth=0.9, label=f"Base rate ({y.mean():.3f})")
a2.set_xlabel("Recall")
a2.set_ylabel("Precision")
a2.set_xlim(0, 1)
a2.set_ylim(0, 0.45)
a2.legend(frameon=False, fontsize=8, loc="upper right", title="PR-AUC in brackets", title_fontsize=8)
a2.set_title("(b) Import-shortfall signals", fontsize=9, loc="left")
fig.tight_layout()
save(fig, "fig2_coverage_pr")

# ---------------------------------------------------------------- Supplementary figure: MASE by model and task
acc = pd.read_csv(T / "accuracy.csv")
fig, ax = plt.subplots(figsize=(6.9, 2.9))
for j, (task, name, color, mk) in enumerate([("m1", "$h=1$", "#9fb3cc", "o"), ("m3", "$h=3$", BLUE, "s"), ("m6", "$h=6$", "#16324f", "^"), ("sum3", "3-month mean", ORANGE, "D")]):
    v = acc[acc.task == task].set_index("model").MASE.reindex(ORDER)
    ax.plot(x + (j - 1.5) * 0.14, v, mk, color=color, ms=5, label=name)
ax.axhline(1.0, color="black", linestyle="--", linewidth=0.7)
ax.set_xticks(x, ["Naive", "Seasonal\nnaive", "12-month\nmean", "ETS", "SARIMA", "LightGBM\nlocal", "LightGBM\nglobal", "MLP\nglobal", "GRU\nglobal"], fontsize=8)
ax.set_ylabel("MASE (lower is better)")
ax.set_ylim(0.85, 1.5)
ax.grid(axis="y", color="#ececec", lw=0.5)
ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.15), fontsize=8)
fig.tight_layout()
save(fig, "figS_mase")
# ---------------------------------------------------------------- Supplementary diagrams: research framework and data workflow
NAVY, FILL, HEAD = "#1f3552", "#f4f6f9", "#dfe6ef"


def box(ax, x, y, w, h, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.012", lw=0.9, ec=NAVY, fc=fc))


def arrow(ax, a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, lw=0.9, color=NAVY, shrinkA=0, shrinkB=0))


STAGES = [("Data acquisition", "UN Comtrade monthly partner-level imports (primary); Kyrgyz energy balance; Brent; exchange rates; consumer prices; geopolitical risk; event calendar"),
          ("Processing and validation", "Plausibility checks; net tonnes only; absent months stay absent; totals as sums of partner rows; external validation for Kyrgyzstan"),
          ("Feature engineering", "Own lags and seasonal values; supplier shares and HHI; economic and geopolitical indicators; documented shocks; calendar terms"),
          ("Forecasting models", "Naive, seasonal naive, 12-month mean, ETS, SARIMA; LightGBM, local and global; MLP and GRU, global"),
          ("Rolling-origin evaluation", "43 monthly origins, January 2023 to July 2026; horizons of 1, 3 and 6 months and the three-month mean; records visible by release date"),
          ("Scores", "MASE; pinball loss and interval coverage; PR-AUC and recall at a 10% alert budget; Brier score against the base rate"),
          ("Tests and checks", "H1 pooling, H2 neural models, H3 information, H4 screening against the HHI (Holm correction); check of the signal against documented supply events; data-error and seed analyses")]
fig, ax = plt.subplots(figsize=(6.3, 4.6))
ax.set_xlim(0, 1), ax.set_ylim(0, 1), ax.axis("off")
gap, n = 0.028, len(STAGES)
hgt = (0.98 - gap * (n - 1)) / n
for i, (title, note) in enumerate(STAGES):
    y0 = 0.99 - (i + 1) * hgt - i * gap
    box(ax, 0.01, y0, 0.98, hgt, FILL)
    box(ax, 0.01, y0, 0.26, hgt, HEAD)
    ax.text(0.14, y0 + hgt / 2, textwrap.fill(f"{i + 1}. {title}", 20), ha="center", va="center", fontsize=9, weight="bold", color=NAVY)
    ax.text(0.285, y0 + hgt / 2, textwrap.fill(note, 78), ha="left", va="center", fontsize=8.5)
    if i < n - 1:
        arrow(ax, (0.14, y0), (0.14, y0 - gap))
fig.subplots_adjust(0, 0, 1, 1)
save(fig, "figS_framework")

STEPS = [("UN Comtrade", "Monthly partner-level import records, HS 2710 lines"), ("Raw data", "878 stored responses with a hash manifest"),
         ("Cleaning", "Net weight or kilogram quantities only; density and unit-value checks; duplicates removed"), ("Unit harmonisation", "Net tonnes; litres and values never converted into mass"),
         ("Monthly aggregation", "Sum of partner rows; absent months stay absent"), ("Validation", "Kyrgyz energy balance (annual mass); NSC import values; mirror and World rows"),
         ("Modelling dataset", "44 series from 22 economies; 22 evaluation series")]
fig, ax = plt.subplots(figsize=(6.6, 2.9))
ax.set_xlim(0, 1), ax.set_ylim(0, 1), ax.axis("off")
w, h, gx = 0.215, 0.42, 0.04
pos = [(0.01 + i * (w + gx), 0.56) for i in range(4)] + [(0.01 + (3 - i) * (w + gx), 0.02) for i in range(3)]
for i, ((title, note), (x0, y0)) in enumerate(zip(STEPS, pos)):
    box(ax, x0, y0, w, h, HEAD if i in (0, len(STEPS) - 1) else FILL)
    ax.text(x0 + w / 2, y0 + h - 0.07, title, ha="center", va="center", fontsize=9, weight="bold", color=NAVY)
    ax.text(x0 + w / 2, y0 + h - 0.14, textwrap.fill(note, 24), ha="center", va="top", fontsize=8.5)
for (x0, y0), (x1, y1) in zip(pos, pos[1:]):
    if y0 != y1:
        arrow(ax, (x0 + w / 2, y0), (x1 + w / 2, y1 + h))
    elif x1 > x0:
        arrow(ax, (x0 + w, y0 + h / 2), (x1, y1 + h / 2))
    else:
        arrow(ax, (x0, y0 + h / 2), (x1 + w, y1 + h / 2))
fig.subplots_adjust(0, 0, 1, 1)
save(fig, "figS_workflow")
print("figures written to", OUT)
