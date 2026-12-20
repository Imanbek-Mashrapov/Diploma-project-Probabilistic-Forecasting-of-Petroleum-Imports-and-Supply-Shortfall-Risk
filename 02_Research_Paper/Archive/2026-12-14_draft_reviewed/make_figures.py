"""Draw Fig. 2 of the paper and Supplementary Fig. S3 from the stored v1.1 result tables (no new computation of results).

usage (from 04_Experiments_and_Data): .venv/Scripts/python "../02_Research_Paper/draft 14.12.2026/make_figures.py"
Inputs: Results/phase3/tables/{accuracy,coverage_by_horizon,shortfall_cases}.csv
Outputs: figures/fig7_coverage_pr.png (Fig. 2), figures/fig4_mase.png (Fig. S3) next to this script.
Fig. 2 is drawn only if the recomputed PR-AUC matches the reported 0.190 / 0.065.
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
ROOT = HERE.parents[1] / "04_Experiments_and_Data"
sys.path.insert(0, str(ROOT))
from Models.metrics import pr_auc, recall_at_budget  # noqa: E402

T = ROOT / "Results" / "phase3" / "tables"
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
ORDER = ["naive", "snaive", "mean12", "ets", "sarima", "lgbm_local", "lgbm_global", "mlp_global", "gru_global"]
LABEL = {"naive": "Naive", "snaive": "Seasonal\nnaive", "mean12": "12-month\nmean", "ets": "ETS", "sarima": "SARIMA",
         "lgbm_local": "LightGBM\nlocal", "lgbm_global": "LightGBM\nglobal", "mlp_global": "MLP\nglobal", "gru_global": "GRU\nglobal"}
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10,
                     "mathtext.fontset": "stix",
                     "axes.spines.top": False, "axes.spines.right": False})
GREYS = ["#d0d0d0", "#9a9a9a", "#5f5f5f", "#1f3b5c"]

# Supplementary Fig. S3: MASE by model and task
acc = pd.read_csv(T / "accuracy.csv")
fig, ax = plt.subplots(figsize=(7.2, 3.0))
w = 0.2
x = np.arange(len(ORDER))
for j, (task, name) in enumerate([("m1", "$h=1$"), ("m3", "$h=3$"), ("m6", "$h=6$"), ("sum3", "3-month total")]):
    v = acc[acc.task == task].set_index("model").MASE.reindex(ORDER)
    ax.bar(x + (j - 1.5) * w, v, w, label=name, color=GREYS[j], edgecolor="black", linewidth=0.3)
ax.axhline(1.0, color="black", linestyle="--", linewidth=0.7)
ax.set_xticks(x, [LABEL[m] for m in ORDER], fontsize=8.5)
ax.set_ylabel("MASE (lower is better)")
ax.set_ylim(0, 1.5)
ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.16), fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "fig4_mase.png", dpi=300)
plt.close(fig)

# Coverage data for Fig. 2a
cov = pd.read_csv(T / "coverage_by_horizon.csv")
c3 = cov[cov.task == "m3"].set_index("model").reindex(ORDER)

# PR data for Fig. 2b: H4 cases (Tier 1, three-month total, primary label)
cases = pd.read_csv(T / "shortfall_cases.csv")
h4 = cases[(cases.model == "lgbm_global") & cases.evaluation.astype(bool) & cases.flag_75.notna()]
y = h4.flag_75.astype(bool).to_numpy()
ap_m, ap_h = pr_auc(y, h4.p_short_75), pr_auc(y, h4.hhi_12m)
print(f"cases {len(h4)}, positives {int(y.sum())}, PR-AUC forecast {ap_m:.3f}, HHI {ap_h:.3f}, "
      f"recall@10% {recall_at_budget(y, h4.p_short_75, 0.1):.2f} / {recall_at_budget(y, h4.hhi_12m, 0.1):.2f}")
if (len(h4), int(y.sum()), round(ap_m, 3), round(ap_h, 3)) != (861, 64, 0.190, 0.065):
    sys.exit("PR-AUC does not reproduce the reported values; Fig. 2 not redrawn")

# Fig. 2 of the paper: (a) 80% coverage at h = 3 and (b) precision-recall curves
SHORT = {"naive": "Naive", "snaive": "S-naive", "mean12": "Mean12", "ets": "ETS", "sarima": "SARIMA",
         "lgbm_local": "LGBM-L", "lgbm_global": "LGBM-G", "mlp_global": "MLP", "gru_global": "GRU"}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw={"width_ratios": [1.35, 1]})
a1.bar(x - 0.2, c3.cover80_raw, 0.4, label="Raw", color="#c8c8c8", edgecolor="black", linewidth=0.3)
a1.bar(x + 0.2, c3.cover80, 0.4, label="Conformal", color="#1f3b5c", edgecolor="black", linewidth=0.3)
a1.axhline(0.8, color="black", linestyle="--", linewidth=0.7, label="Nominal 0.80")
a1.set_xticks(x, [SHORT[m] for m in ORDER], fontsize=7.5, rotation=45, ha="right")
a1.set_ylabel("Coverage of the 80% interval", fontsize=8.5)
a1.set_ylim(0, 1.18)
a1.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
a1.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.02))
a1.set_title("(a) Interval coverage, $h=3$", fontsize=9)
for score, name, style in [(h4.p_short_75, f"Forecast probability ({ap_m:.3f})", "-"), (h4.hhi_12m, f"HHI ({ap_h:.3f})", "--")]:
    ok = score.notna().to_numpy()
    p, r, _ = precision_recall_curve(y[ok], score.to_numpy()[ok])
    a2.step(r, p, where="post", linestyle=style, color="black" if style == "-" else "#6f6f6f", linewidth=1.0, label=name)
a2.axhline(y.mean(), color="#9a9a9a", linestyle=":", linewidth=1, label=f"Base rate ({y.mean():.3f})")
a2.set_xlabel("Recall", fontsize=8.5)
a2.set_ylabel("Precision", fontsize=8.5)
a2.set_xlim(0, 1)
a2.set_ylim(0, 1.02)
a2.tick_params(labelsize=8)
a2.legend(frameon=False, fontsize=7.5, loc="upper right", title="PR-AUC in brackets", title_fontsize=7.5)
a2.set_title("(b) Import-shortfall signals, PR curves", fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "fig7_coverage_pr.png", dpi=300)
plt.close(fig)
print("figures written to", OUT)
