"""Black-and-white versions of the two figures (Inderscience prints in black and white and reduces the lettering). Same data as Revision_2026-12-20.

usage (from this folder): ../../../04_Experiments_and_Data/.venv/Scripts/python make_figures_ijogct.py     -> figures/figure1.{pdf,png}, figures/figure2.{pdf,png}
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "04_Experiments_and_Data"
sys.path.insert(0, str(ROOT))
from Models.metrics import pr_auc  # noqa: E402

T, OUT = ROOT / "Results" / "phase3" / "tables", HERE / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 12, "mathtext.fontset": "stix", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.9, "pdf.fonttype": 42, "hatch.linewidth": 0.8})


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", metadata={"Creator": None, "Producer": None, "CreationDate": None})
    fig.savefig(OUT / f"{name}.png", dpi=600, metadata={"Software": None})
    plt.close(fig)


# Figure 1
monthly = pd.read_parquet(ROOT / "Datasets" / "research" / "petroleum_imports_monthly.parquet")
events = pd.read_csv(ROOT / "config" / "shock_events.csv", parse_dates=["start_date", "end_date"]).set_index("event_id")
X0, X1 = pd.Timestamp("2014-12-01"), pd.Timestamp("2026-11-15")
ROWS = [("Russian gasoline\nexport ban", ["RUS_2023_GASOLINE_BAN", "RUS_2024_GASOLINE_BAN_1", "RUS_2024_GASOLINE_BAN_2", "RUS_2025_GASOLINE_BAN"], dict(color="black")),
        ("Russian diesel\nexport ban", ["RUS_2023_DIESEL_BAN", "RUS_2025_DIESEL_BAN"], dict(facecolor="white", edgecolor="black", hatch="////")),
        ("Kyrgyz supply\nevent", ["KGZ_2017_KAZ_BORDER", "KGZ_2023_QUOTA", "KGZ_2025_SUPPLY_STRESS", "KGZ_2026_SUPPLY_CRISIS"], dict(color="0.55"))]
fig, ax = plt.subplots(3, 1, figsize=(7.2, 6.6), sharex=True, gridspec_kw={"height_ratios": [0.62, 1, 1], "hspace": 0.3})
for i, (name, ids, style) in enumerate(ROWS):
    for e in ids:
        a, b = events.loc[e, "start_date"], events.loc[e, "end_date"]
        b = X1 if pd.isna(b) else min(b, X1)
        ax[0].barh(-i, (b - a).days, left=a, height=0.55, **style)
ax[0].set_yticks([0, -1, -2], [r[0] for r in ROWS], fontsize=11)
ax[0].set_ylim(-2.6, 0.6)
ax[0].spines[["left", "bottom"]].set_visible(False)
ax[0].tick_params(length=0)
ax[0].set_title("(a) Documented events", fontsize=12, loc="left")
for a_, product, title in ((ax[1], "gasoline", "(b) Gasoline (HS 271011/12)"), (ax[2], "middle_incl_blends", "(c) Diesel/fuel oil (HS 271019/20)")):
    s = monthly[(monthly.iso3 == "KGZ") & (monthly.product_group == product)].set_index("month").import_mass_t / 1000
    s = s.reindex(pd.date_range("2015-01-01", "2026-08-01", freq="MS"))
    for m in s.index[s.isna()]:
        a_.axvspan(m - pd.Timedelta(days=15), m + pd.Timedelta(days=15), color="0.82", lw=0)
    a_.plot(s.index, s, color="black", lw=1.3, marker="o", ms=2.2)
    a_.set_ylabel("Imports (kt a month)")
    a_.set_ylim(0, None)
    a_.set_title(title, fontsize=12, loc="left")
ax[2].set_xlim(X0, X1)
fig.align_ylabels(ax[1:])
fig.subplots_adjust(left=0.18, right=0.985, top=0.955, bottom=0.05)
save(fig, "figure1")

# Figure 2
ORDER = ["naive", "snaive", "mean12", "ets", "sarima", "lgbm_local", "lgbm_global", "mlp_global", "gru_global"]
SHORT = ["Naive", "S-naive", "Mean12", "ETS", "SARIMA", "LGBM-L", "LGBM-G", "MLP", "GRU"]
cov = pd.read_csv(T / "coverage_by_horizon.csv")
c3 = cov[cov.task == "m3"].set_index("model").reindex(ORDER)
cases = pd.read_csv(T / "shortfall_cases.csv")
h4 = cases[(cases.model == "lgbm_global") & cases.evaluation.astype(bool) & cases.flag_75.notna()]
y = h4.flag_75.astype(bool).to_numpy()
ap_m, ap_h = pr_auc(y, h4.p_short_75), pr_auc(y, h4.hhi_12m)
if (len(h4), int(y.sum()), round(ap_m, 3), round(ap_h, 3)) != (861, 64, 0.190, 0.065):
    sys.exit("PR-AUC does not reproduce the reported values; figure 2 not redrawn")
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 7.2))
x = np.arange(len(ORDER))
a1.bar(x - 0.2, c3.cover80_raw, 0.38, label="Raw", color="white", edgecolor="black", linewidth=0.9)
a1.bar(x + 0.2, c3.cover80, 0.38, label="Conformal", color="0.45", edgecolor="black", linewidth=0.9)
a1.axhline(0.8, color="black", linestyle="--", linewidth=1.1, label="Nominal 0.80")
a1.set_xticks(x, SHORT, fontsize=11, rotation=30, ha="right", rotation_mode="anchor")
a1.set_ylabel("Coverage of the 80% interval")
a1.set_ylim(0, 1.15)
a1.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
a1.legend(frameon=False, fontsize=11, loc="upper center", ncol=3)
a1.set_title("(a) Interval coverage, $h=3$", fontsize=12, loc="left")
for score, name, kw in [(h4.p_short_75, f"Forecast probability ({ap_m:.3f})", dict(color="black", lw=1.5)), (h4.hhi_12m, f"HHI ({ap_h:.3f})", dict(color="0.5", lw=1.8, linestyle="--"))]:
    p, r, _ = precision_recall_curve(y, score.to_numpy())
    a2.step(r[:-1], p[:-1], where="post", label=name, **kw)
a2.axhline(y.mean(), color="black", linestyle=":", linewidth=1.4, label=f"Base rate ({y.mean():.3f})")
a2.set_xlabel("Recall")
a2.set_ylabel("Precision")
a2.set_xlim(0, 1)
a2.set_ylim(0, 0.45)
a2.legend(frameon=False, fontsize=11, loc="upper right", title="PR-AUC in brackets", title_fontsize=11)
a2.set_title("(b) Import-shortfall signals", fontsize=12, loc="left")
fig.tight_layout(h_pad=1.5)
save(fig, "figure2")
print("figures written")
