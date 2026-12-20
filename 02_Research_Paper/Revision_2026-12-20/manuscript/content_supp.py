"""Supplementary material of the revised paper. Result tables are read from 04_Experiments_and_Data (results.py), not typed.

Same markup as content_main.py, plus [[text|url]] for a hyperlink. Every table has a `key`; NUMBERS maps keys to table numbers in order of appearance.
"""
import pandas as pd

from results import MODELS, P3, PROD, R, ROB, ROOT, SENS, T, bold_min, csv, f2, f3, pct, pval, series_name, sg

TITLE = "Supplementary Material"
SUBTITLE = ("Probabilistic Forecasting of Petroleum Import-Shortfall Signals in Landlocked Economies: "
            "A Panel Benchmark with a Kyrgyzstan Case Study")
ORDER = list(MODELS)
TASKS = {"m1": "h = 1", "m3": "h = 3", "m6": "h = 6", "sum3": "3-month mean"}
TWO = "without AZE gasoline and BOL distillates"
ci = lambda a, b, d=3: f"{sg(a, d)} to {sg(b, d)}"  # noqa: E731
pci = lambda a, b: f"{pct(a)} to {pct(b)}"  # noqa: E731
n0 = lambda v: "–" if pd.isna(v) else f"{v:,.0f}"  # noqa: E731
n1 = lambda v: "–" if pd.isna(v) else f"{v:,.1f}"  # noqa: E731

# ------------------------------------------------------------------ country selection
_cov = csv(ROOT / "Datasets" / "research" / "country_product_coverage.csv")
_cov = _cov[_cov.product_group.isin(PROD)]
_tier = _cov.pivot(index=["country", "iso3"], columns="product_group", values="quality_tier")
_role = {"Tier 1": "Evaluation", "Tier 2": "Training only"}
_used = _tier[(_tier != "Tier 3").any(axis=1)]
ROLE_ROWS = [[c, i, _role.get(r.gasoline, "Not used"), _role.get(r.middle_incl_blends, "Not used")] for (c, i), r in _used.iterrows()]
EXCLUDED_ROWS = []
for (_c, _i), _ in _tier[(_tier == "Tier 3").all(axis=1)].iterrows():
    _g = _cov[_cov.iso3 == _i].set_index("product_group").reason_or_limits
    _a, _b = _g["gasoline"], _g["middle_incl_blends"]
    EXCLUDED_ROWS.append([_c, _i, _a if _a == _b else f"Gasoline: {_a}; diesel/fuel oil: {_b}"])
assert (len(ROLE_ROWS), len(EXCLUDED_ROWS)) == (22, 21)

# ------------------------------------------------------------------ publication lags and the Kyrgyz checks
_m = pd.read_parquet(ROOT / "Datasets" / "research" / "petroleum_imports_monthly.parquet")
_g = _m[_m.product_group.isin(PROD) & (_m.period >= 202101) & _m.publication_lag_days.notna() & _m.iso3.isin(_used.index.get_level_values(1))]
_lag = _g.drop_duplicates(["iso3", "period"]).groupby(["country", "iso3"]).publication_lag_days.describe().sort_values("50%")
LAG_ROWS = [[c, i, n0(r["count"]), n1(r["25%"]), n1(r["50%"]), n1(r["75%"]), n0(r["max"])] for (c, i), r in _lag.iterrows()]
assert round(_lag["50%"].median(), 1) == 85.5 and int((_lag["50%"] >= 200).sum()) == 8

_rec = csv(ROOT / "Results" / "phase2" / "tables" / "kyrgyz_reconciliation.csv").set_index("year")
_k = _m[(_m.iso3 == "KGZ") & _m.product_group.isin(PROD)].assign(year=lambda d: d.period // 100)
_rus = _k.groupby(["year", "product_group"]).russia_share.median().unstack()
BAL_ROWS = []
for _y, _r in _rus.iterrows():
    _own = _k[_k.year == _y].groupby("product_group").import_mass_t.agg(["sum", "count"])
    _q = _rec.loc[_y] if _y in _rec.index else pd.Series({"gas_months_observed": _own.loc["gasoline", "count"], "mid_months_observed": _own.loc["middle_incl_blends", "count"],
                                                         "gas_ct_kt": _own.loc["gasoline", "sum"] / 1000, "mid_ct_kt": _own.loc["middle_incl_blends", "sum"] / 1000})
    _get = lambda c, _q=_q: _q.get(c, float("nan"))  # noqa: E731
    BAL_ROWS.append([str(_y), f"{n0(_get('gas_months_observed'))} / {n0(_get('mid_months_observed'))}", n1(_get("gas_ct_kt")), n1(_get("gas_teb_kt")), f2(_get("gas_mass_ratio")),
                     n1(_get("mid_ct_kt")), n1(_get("diesel_teb_kt") + _get("fuel_oil_teb_kt")), n1(_get("fuel_oil_teb_kt")), f2(_get("mid_to_diesel_plus_fuel_oil")),
                     f2(_r.gasoline), f2(_r.middle_incl_blends)])

# ------------------------------------------------------------------ event calendar
_ev = pd.read_csv(ROOT / "config" / "shock_events.csv", keep_default_na=False).sort_values(["start_date", "event_id"]).reset_index(drop=True)
_txt = lambda s: s.replace("_", " ")  # noqa: E731
EVENT_NO = {e: f"E{i + 1}" for i, e in enumerate(_ev.event_id)}
_scope = {"gasoline": "gasoline", "distillates": "diesel/fuel oil", "all_fuels": "both", "crude": "crude (none)"}
EVENT_ROWS, SOURCE_ROWS = [], []
for _e in _ev.itertuples():
    _no = EVENT_NO[_e.event_id]
    _aff = {"EXPOSED": "Exposed, except " + _e.exempt_iso3.replace(";", ", "), "ALL": "All"}.get(_e.affected_iso3, _e.affected_iso3.replace(";", ", "))
    _end = "open" if _e.end_basis == "open" else f"{_e.end_date} ({_txt(_e.end_basis)})"
    _start = _e.start_date if _e.date_precision == "day" else f"{_e.start_date[:7]} (month)"
    EVENT_ROWS.append([_no, _e.title, _txt(_e.role), _txt(_e.event_type), _aff, _scope[_e.product_scope], _start, _end, _e.announced_date or "not known", _e.confidence])
    for _pub, _url in ((_e.source1_publisher, _e.source1_url), (_e.source2_publisher, _e.source2_url), (_e.source3_publisher, _e.source3_url)):
        if _pub:
            SOURCE_ROWS.append([_no, _pub, f"[[{_url}|{_url}]]"])
assert len(EVENT_ROWS) == 37 and len(SOURCE_ROWS) == 91
_roles = _ev.role.value_counts()
ROLE_DEF = [["Supply shortfall", str(_roles["supply_shortfall"]), "A source describes an interruption or restriction that can lower the quantity reaching the country, whatever demand does",
             "Export ban of a supplier, closed or low river, border checks, exhausted quota, lack of foreign exchange to pay for fuel, price cap that empties filling stations", "Yes"],
            ["Demand shock", str(_roles["demand_shock"]), "Consumption falls for a reason unrelated to supply", "COVID-19 lockdowns, March to June 2020", "Yes, as demand"],
            ["Import surge", str(_roles["import_surge"]), "Domestic refining is lost, so imports should rise", "Refinery accident, sanctions on the only refinery", "No"],
            ["Policy or market context", str(_roles["context"]), "A policy measure or market event whose effect on refined-fuel imports has no clear sign, or which touches crude oil only",
             "Price regulation, a ban on the country's own exports, embargo, war, pipeline contamination", "No"]]

# ------------------------------------------------------------------ forecast tables
_ext, _hor, _rawi = csv(T / "accuracy_extended.csv"), csv(T / "coverage_by_horizon.csv"), csv(T / "accuracy_raw_intervals.csv")


def by_task(t, fmt, tasks=("m1", "m3", "m6", "sum3")):
    t = t.set_index(["model", "task"])
    return [[MODELS[m], *[fmt(t.loc[(m, k)]) for k in tasks]] for m in ORDER]


_shock = csv(T / "accuracy_by_shock_window.csv").set_index(["model", "shock"])
SHOCK_ROWS = []
for _mm in ORDER:
    _n, _y = _shock.loc[(_mm, False)], _shock.loc[(_mm, True)]
    SHOCK_ROWS.append([MODELS[_mm], f3(_n.MASE), f3(_y.MASE), sg(_y.MASE - _n.MASE), f3(_n.pinball), f3(_y.pinball)])

_cs = csv(ROB / "case_sets.csv")
CASE_ROWS = []
for _set, _d in _cs.groupby("case_set", sort=False):
    _w = _d.set_index(["model", "task"])
    _ms = [m for m in ORDER if m in set(_d.model)]
    _c = {k: bold_min([_w.loc[(m, k)].MASE for m in _ms]) for k in TASKS}
    CASE_ROWS.append([f"*{_set[0].upper() + _set[1:]}; cases " + ", ".join(str(int(_w.loc[(_ms[0], k)].n)) for k in TASKS) + "*", "", "", "", ""])
    CASE_ROWS += [[MODELS[m], *[_c[k][i] for k in TASKS]] for i, m in enumerate(_ms)]

_pin = csv(ROB / "pinball_by_level.csv").set_index(["subset", "quantiles", "model"])
PIN_PANELS = []
for _title, _key in (("A. Conformal quantiles, all series (738 cases)", ("all", "conformal")), ("B. Conformal quantiles, without Azerbaijani gasoline and Bolivian diesel/fuel oil (663 cases)", (TWO, "conformal")),
                     ("C. Raw quantiles, all series (738 cases)", ("all", "raw"))):
    _rows = []
    for _mm in ORDER:
        _r = _pin.loc[(*_key, _mm)]
        _rows.append([MODELS[_mm], *[f3(_r[f"loss_q{q}"]) for q in ("025", "100", "500", "900", "975")], f3(_r.pinball_mean), f3(_r.pinball_median), f2(_r.width80_mean), f2(_r.width80_median)])
    PIN_PANELS.append({"title": _title, "widths": [3.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.5, 1.5, 1.6, 1.6], "align": "lccccccccc",
                       "header": ["Model", "q = 0.025", "0.10", "0.50", "0.90", "0.975", "Mean", "Median", "Width 80%, mean", "Width 80%, median"], "rows": _rows})

_cser = csv(ROB / "coverage_by_series.csv").set_index(["series_id", "model"])
COV_ROWS = []
for _sid in sorted({s for s, _ in _cser.index}):
    _a = _cser.loc[(_sid, "lgbm_global")]
    _e = _cser.loc[(_sid, "ets")] if (_sid, "ets") in _cser.index else None
    COV_ROWS.append([series_name(_sid), str(int(_a.cases)), f2(_a.cover80_raw), f2(_a.cover80), f2(_a.cover95), "–" if _e is None else str(int(_e.cases)), "–" if _e is None else f2(_e.cover80)])
_cpr = csv(ROB / "coverage_by_product.csv").set_index(["product_group", "model"])
for _p in PROD:
    _a, _e = _cpr.loc[(_p, "lgbm_global")], _cpr.loc[(_p, "ets")]
    COV_ROWS.append([f"*All {PROD[_p]} series*", str(int(_a.cases)), f2(_a.cover80_raw), f2(_a.cover80), f2(_a.cover95), str(int(_e.cases)), f2(_e.cover80)])

_kg = csv(ROB / "kyrgyz_accuracy.csv").set_index(["product_group", "model", "task"])
KGZ_PANELS = []
for _p, _t in (("gasoline", "A. Gasoline"), ("middle_incl_blends", "B. Diesel/fuel oil")):
    _n = ", ".join(str(int(_kg.loc[(_p, "naive", k)].n)) for k in TASKS)
    _ne = ", ".join(str(int(_kg.loc[(_p, "ets", k)].n)) for k in TASKS)
    _rows = [[MODELS[m] + (" (own cases)" if m == "ets" else ""), *[(lambda r: f"{f3(r.MASE)} / {f3(r.pinball)} / {f2(r.cover80)}")(_kg.loc[(_p, m, k)]) for k in TASKS]]
             for m in [x for x in ORDER if x != "ets"] + ["ets"]]
    KGZ_PANELS.append({"title": f"{_t}: cases {_n}; ETS {_ne}", "widths": [4.0, 3.2, 3.2, 3.2, 3.2], "align": "lcccc", "header": ["Model", *TASKS.values()], "rows": _rows})

# ------------------------------------------------------------------ available cases (C22)
_av = csv(ROB / "available_cases.csv").set_index(["basis", "task", "model"])
AVAIL_PANELS = []
for _k, _name in TASKS.items():
    _rows = []
    for _mm in ORDER:
        _c, _o, _f = (_av.loc[(b, _k, _mm)] for b in ("common", "own", "filled"))
        _rows.append([MODELS[_mm], f"{f3(_c.MASE)} ({int(_c['rank'])})", f"{f3(_o.MASE)} ({int(_o['rank'])})", str(int(_o.cases)), f"{f3(_f.MASE)} ({int(_f['rank'])})"])
    AVAIL_PANELS.append({"title": f"{_name}: {int(_av.loc[('common', _k, 'ets')].cases)} common cases, {int(_av.loc[('filled', _k, 'ets')].cases)} available cases", "widths": [4.0, 3.2, 3.2, 2.2, 3.6], "align": "lcccc",
                         "header": ["Model", "Common cases", "Own cases", "Number of own cases", "All cases, gaps filled"], "rows": _rows})
_dr = csv(ROB / "dropped_cases.csv").set_index(["task", "model"])
DROP_ROWS = [[MODELS[m], *[f"{f3(_dr.loc[(k, m)].MASE_common)} / {f3(_dr.loc[(k, m)].MASE_dropped)}" for k in TASKS]] for m in ORDER if ("m3", m) in _dr.index]
_dn = [int(_dr.loc[(k, "naive")].dropped_cases) for k in TASKS]
_mi = csv(ROB / "missing_by_series.csv")
MISS_ROWS = [[series_name(x.series_id), str(x.cases), str(x.missing_ets), str(x.missing_lgbm_local), str(x.missing_either)] for x in _mi[_mi.missing_either > 0].itertuples()]
MISS_ROWS.append(["*All 22 series*", str(_mi.cases.sum()), str(_mi.missing_ets.sum()), str(_mi.missing_lgbm_local.sum()), str(_mi.missing_either.sum())])

# ------------------------------------------------------------------ Bolivian quantity fields and the corrected runs (C37)
_qf = csv(ROB / "quantity_fields.csv")
FIELD_PANELS = []
for _p in PROD:
    _rows = []
    for x in _qf[_qf.product_group == _p].itertuples():
        _used = {"altQty": x.uv_altqty_as_kg, "grossWgt": x.uv_gross_weight}.get(x.field_used, x.uv_quantity_used_in_v1)
        _rows.append([str(x.year), f"{x.share_value_net_weight_estimated:.0%}", n0(x.uv_quantity_used_in_v1), n0(x.uv_altqty_as_kg), n0(x.uv_gross_weight), n0(x.uv_peers_reported), f2(_used / x.uv_peers_reported),
                      {"altQty": "alternative quantity", "grossWgt": "gross weight", "netWgt": "net weight (unchanged)"}[x.field_used]])
    FIELD_PANELS.append({"title": {"gasoline": "A. Gasoline (HS 271012)", "middle_incl_blends": "B. Diesel/fuel oil (HS 271019)"}[_p], "widths": [1.1, 2.0, 2.2, 2.4, 1.8, 2.0, 1.9, 3.4], "align": "lccccccl",
                         "header": ["Year", "Value with estimated net weight", "Net weight as published", "Alternative quantity read as kg", "Gross weight", "Other importers", "Corrected / other importers", "Field used after correction"], "rows": _rows})
APPROACH = [("v1.1 (primary)", "Primary"), ("problem_drop_eval", "Excluded"), ("uv_symmetric", "Masked"), ("data_corrected", "Corrected")]
_cm0 = csv(ROB / "sensitivity_comparison.csv").set_index("run")
_pm = {k: (csv((ROB if k.startswith("v1") else SENS / k / "robustness") / "pinball_by_level.csv").query("subset == 'all' and quantiles == 'conformal'").set_index("model")) for k, _ in APPROACH}
PINRUN_ROWS = [[MODELS[m], *[f"{f3(_pm[k].loc[m].pinball_mean)} / {f3(_pm[k].loc[m].pinball_median)} / {f3(_pm[k].loc[m].MASE)}" for k, _ in APPROACH]] for m in ORDER]
PINRUN_CASES = ", ".join(f"{n.lower()} {int(_pm[k].cases.iloc[0])}" for k, n in APPROACH)

# ------------------------------------------------------------------ exporter records (C40)
_MIR = P3 / "mirror_kgz"
_ISO = {"RUS": "Russia", "KAZ": "Kazakhstan", "UZB": "Uzbekistan", "BLR": "Belarus", "TKM": "Turkmenistan", "AZE": "Azerbaijan", "CHN": "China", "KGZ": "Kyrgyzstan (importer)"}
_last = csv(_MIR / "last_published_month.csv").set_index("iso3")
_mon = csv(_MIR / "monthly_pairs.csv")
_ks = _mon[(_mon.period >= 202501) & _mon.t_import.notna()].groupby(["exporter", "product"]).t_import.sum().unstack().reindex(columns=["gasoline", "diesel_fuel_oil"]).fillna(0)
_kt = _ks.sum()
LAST_ROWS = []
for _i in ("RUS", "KAZ", "BLR", "UZB", "TKM", "AZE", "CHN", "KGZ"):
    _l = _last.loc[_i]
    _pp = "none" if pd.isna(_l.last_month) else f"{int(_l.last_month) // 100}-{int(_l.last_month) % 100:02d}"
    _c = "–" if pd.isna(_l.published_2026_05_to_09) else ", ".join({"05": "May", "06": "June", "07": "July", "08": "Aug.", "09": "Sept."}[q.strip()[4:]] for q in str(_l.published_2026_05_to_09).split(","))
    LAST_ROWS.append([_ISO[_i], _pp, _c, *(["–", "–"] if _i == "KGZ" else [f"{_ks.loc[_i, c] / _kt[c]:.1%}" if _i in _ks.index else "0.0%" for c in ("gasoline", "diesel_fuel_oil")])])
_an = csv(_MIR / "annual_ratio.csv")
MIRROR_PANELS = []
for _p, _nm in (("gasoline", "A. Gasoline"), ("diesel_fuel_oil", "B. Diesel/fuel oil")):
    _rows = []
    for _y in range(2015, 2027):
        _row = [str(_y)]
        for _i in ("RUS", "KAZ", "UZB"):
            _q = _an[(_an["product"] == _p) & (_an.exporter == _i) & (_an.year == _y)]
            _row.append("–" if _q.empty or _q.export_kt.iloc[0] < 1 else f"{n1(_q.export_kt.iloc[0])} / {n1(_q.import_kt.iloc[0])} ({f2(_q.ratio.iloc[0])})")
        _cv = csv(_MIR / "coverage.csv").set_index(["product", "year"])
        _rows.append([*_row, f"{_cv.loc[(_p, _y)].share:.0%}"])
    MIRROR_PANELS.append({"title": _nm, "widths": [1.2, 4.3, 4.3, 4.0, 3.2], "align": "lcccc", "header": ["Year", "Russia", "Kazakhstan", "Uzbekistan", "Kyrgyz imports with an exporter record"], "rows": _rows})
_cr = csv(_MIR / "crisis_2026.csv")
CRISIS_ROWS = []
for _w in sorted(_cr.window_end.unique()):
    if _w < "2026-01":
        continue
    _row = [_w]
    for _p in ("gasoline", "diesel_fuel_oil"):
        _q = _cr[(_cr.window_end == _w) & (_cr["product"] == _p)].iloc[0]
        _row += [n1(_q.import_kt) + (" (a)" if _q.published_after_snapshot else ""), f2(_q.ratio) + (" **S**" if _q.signal else ""), f2(_q.p_forecast)]
    CRISIS_ROWS.append(_row)

# ------------------------------------------------------------------ H4 tables
LABELS = [("flag_75", "Q/B < 0.75 (main)"), ("flag_70", "Q/B < 0.70"), ("flag_80", "Q/B < 0.80"), ("supply_side", "Supply-side (with unit-value rise)"), ("shock", "Event calendar (not independent)")]
LABEL_ROWS = [[name, f"{h['positives']} / {h['cases']}", f3(h["base_rate"]), f3(h["pr_auc_model"]), f3(h["pr_auc_hhi"]), f"{f2(h['recall_model'])} / {f2(h['recall_hhi'])}",
               ci(*h["diff_ci95"]), pval(h["p_one_sided"])] for k, name in LABELS for h in [R["H4"][k]]]
RECAL_ROWS = []
for _f, _name in LABELS[:3]:
    _r = R["recalibration"][_f]
    for _s, _lab in (("raw", "before"), ("rc", "rolling"), ("fix", "fixed")):
        RECAL_ROWS.append([_name, _lab, f3(_r[f"mean_p_{_s}"]), f3(_r["base_rate"]), f"{_r[f'brier_{_s}']:.4f}", f"{_r['brier_climatology']:.4f}", f3(_r[f"pr_auc_{_s}"]), f2(_r[f"recall_{_s}"])])
CDF = {"linear_normal": "Linear inside, normal tails", "normal_score": "Linear on the normal-score scale, outer slope continued", "pchip_normal": "Monotone cubic inside, normal tails",
       "linear_logistic": "Linear inside, logistic tails", "linear_flat": "Linear inside, no extrapolation"}
PROB_ROWS = [["Conformal" if r.quantiles == "conformal" else "Raw", CDF[r.cdf], f3(r.mean_p), f"{r.brier:.4f}", f3(r.pr_auc), f2(r.recall_at_budget)] for r in csv(ROB / "probability_construction.csv").itertuples()]


def resample_rows(path, run):
    out = []
    for r in csv(path).itertuples():
        name = {"origin": f"Blocks of origins, length {0 if pd.isna(r.block) else int(r.block)}", "series": "Whole series", "both": "Whole series and blocks of 6 origins"}[r.scheme]
        out.append([run, name, sg(r.pr_auc_diff), ci(r.ci95_lo, r.ci95_hi), pval(r.p_one_sided)])
    return out


RES_ROWS = (resample_rows(ROB / "h4_resampling.csv", "Primary") + resample_rows(SENS / "uv_symmetric" / "robustness" / "h4_resampling.csv", "Symmetric rule")
            + resample_rows(SENS / "data_corrected" / "robustness" / "h4_resampling.csv", "Corrected data"))
LOSO_ROWS = [["None" if r.dropped == "none" else series_name(r.dropped), str(r.positives_dropped), str(r.cases), f3(r.base_rate), f3(r.pr_auc_model), f3(r.pr_auc_hhi)]
             for r in csv(ROB / "h4_leave_one_series_out.csv").itertuples()]
POOL_REF = {"lgbm_local": "LightGBM, local", "ets": "ETS", "mean12": "12-month mean", "snaive": "Seasonal naive"}
POOL_ROWS = []
for _run, _path in (("Primary", ROB / "panel_pooling.csv"), ("Symmetric rule", SENS / "uv_symmetric" / "robustness" / "panel_pooling.csv"), ("Corrected data", SENS / "data_corrected" / "robustness" / "panel_pooling.csv")):
    for r in csv(_path).itertuples():
        if r.reference in ("lgbm_local", "ets"):
            POOL_ROWS.append([_run, "All" if r.subset == "all" else "Without two series", POOL_REF[r.reference], "MASE" if r.metric == "MASE" else "Pinball", str(r.cases), f"{f3(r.global_lgbm)} / {f3(r.reference_value)}",
                              pct(r.relative_improvement), pci(r.ci95_lo, r.ci95_hi)])
VAR = {"abl_from_2018": "Training data from 2018 only", "abl_no_external": "No economic and geopolitical features", "abl_no_shock": "No shock features", "abl_no_supplier": "No supplier features",
       "abl_no_uv": "No unit-value feature", "abl_own_history": "Own history only", "abl_strict_importers": "Strict importers only (a)", "abl_train_to_2021": "Training stopped before 2022",
       "abl_without_kgz": "Kyrgyzstan left out of training (b)", "abl_no_conformal": "No conformal step (raw intervals)", "abl_local_training": "Local instead of global training (c)"}
ABL_ROWS = [[VAR[r.variant], "797" if r.variant == "abl_local_training" else str(int(r.cases)), pct(r.mase_change), pct(r.pinball_change), f3(r.cover80)] for r in csv(T / "ablation.csv").itertuples()]

# ------------------------------------------------------------------ data-error runs and seeds
_cmp = csv(ROB / "sensitivity_comparison.csv").set_index("run")
RUN_NAMES = [("v1.1 (primary)", "Primary", None), ("bol_excl_2019_21", "A", "bol_excl_2019_21"), ("bol_drop_eval", "B", "bol_drop_eval"), ("aze_mask", "C", "aze_mask"), ("aze_drop_eval", "D", "aze_drop_eval"),
             ("uv_symmetric", "E", "uv_symmetric"), ("uv_symmetric_tiers", "F", "uv_symmetric_tiers"), ("problem_drop_eval", "G", "problem_drop_eval"), ("bol_corrected", "H", "bol_corrected"),
             ("data_corrected", "I", "data_corrected")]
import json  # noqa: E402

_js = {n: (R if f is None else json.loads((SENS / f / "results.json").read_text(encoding="utf-8"))) for _, n, f in RUN_NAMES}
_h2 = lambda j, w: next(h for h in j["H2"] if h["window"] == w and h["metric"] == "MASE")  # noqa: E731
_low = lambda n: min((c for c in _cmp.columns if c.startswith("mase_") and not pd.isna(_cmp.loc[n, c])), key=lambda c: _cmp.loc[n, c])  # noqa: E731
FULL = [("H1, change (95% interval)", lambda n, j: f"{pct(j['H1']['relative_improvement'])} ({pci(*j['H1']['ci95'])})"),
        ("H2 candidate; overall / shock", lambda n, j: f"{_h2(j, 'all')['neural'].split('_')[0].upper()}; {pct(_h2(j, 'all')['relative_improvement'])} / {pct(_h2(j, 'shock')['relative_improvement'])}"),
        ("H3, change (95% interval)", lambda n, j: f"{pct(j['H3']['relative_improvement'])} ({pci(*j['H3']['ci95'])})"),
        ("H4, positives / cases", lambda n, j: f"{j['H4']['flag_75']['positives']} / {j['H4']['flag_75']['cases']}"),
        ("H4, PR-AUC forecast / HHI", lambda n, j: f"{f3(j['H4']['flag_75']['pr_auc_model'])} / {f3(j['H4']['flag_75']['pr_auc_hhi'])}"),
        ("H4, difference (95% interval)", lambda n, j: ci(*j["H4"]["flag_75"]["diff_ci95"])),
        ("Threshold 0.70, one-sided p", lambda n, j: pval(j["H4"]["flag_70"]["p_one_sided"])),
        ("Threshold 0.80, one-sided p", lambda n, j: pval(j["H4"]["flag_80"]["p_one_sided"])),
        ("Holm p, H1 / H2 / H3 / H4", lambda n, j: " / ".join(pval(j["holm"][k]) for k in ("H1", "H2_shock", "H3", "H4"))),
        ("Brier, model / base rate", lambda n, j: f"{j['recalibration']['flag_75']['brier_raw']:.4f} / {j['recalibration']['flag_75']['brier_climatology']:.4f}"),
        ("Lowest MASE, h = 3", lambda n, j: f"{MODELS[_low(n)[5:]]} {f3(_cmp.loc[n, _low(n)])}"),
        ("Mean pinball, h = 3, global LightGBM / ETS", lambda n, j: f"{f3(_cmp.loc[n, 'pinball_lgbm_global'])} / {f3(_cmp.loc[n, 'pinball_ets'])}")]


def run_panel(title, names):
    use = [r for r in RUN_NAMES if r[1] in names]
    return {"title": title, "widths": [4.2, *[12.8 / len(use)] * len(use)], "align": "l" + "c" * len(use), "header": ["Result", *[r[1] for r in use]],
            "rows": [[lab, *[fn(r[0], _js[r[1]]) for r in use]] for lab, fn in FULL]}


_sd = csv(SENS / "lgbm_seeds" / "seed_variability.csv")
SEED_ROWS = [["Seed " + r.run[5:] + (" (paper)" if r.run == "seed_0" else "") if r.run.startswith("seed") else "Mean of five seeds", pct(r.h1), pct(r.h2_shock), f"{pct(r.h3)} ({pci(r.h3_lo, r.h3_hi)})", f3(r.pr_auc_model), ci(r.h4_lo, r.h4_hi),
              f"{r.brier:.4f}", f3(r.mase_m3_global), f3(r.pinball_m3_global)] for r in _sd.itertuples()]

# ------------------------------------------------------------------ tests, benchmarks, events against labels
_h1, _h3, _h4 = R["H1"], R["H3"], R["H4"]["flag_75"]
_a2, _s2 = _h2(R, "all"), _h2(R, "shock")
TEST_ROWS = [["H1", "Global vs. local LightGBM (best local), Kyrgyz series, MASE", f"{f3(_h1['model'])} vs. {f3(_h1['reference'])}", f"{pct(_h1['relative_improvement'])} ({pci(*_h1['ci95'])})", str(_h1["n"]), sg(_h1["stat"], 2), f3(_h1["p_one_sided"]), f3(R["holm"]["H1"])],
             ["H2 (overall)", "MLP vs. global LightGBM, MASE", f"{f3(_a2['model'])} vs. {f3(_a2['reference'])}", pct(_a2["relative_improvement"]), str(_a2["n"]), sg(_a2["stat"], 2), f3(_a2["p_one_sided"]), "not in Holm set"],
             ["H2 (shock)", f"MLP vs. global LightGBM, MASE, {_s2['cases']} shock-window cases", f"{f3(_s2['model'])} vs. {f3(_s2['reference'])}", pct(_s2["relative_improvement"]), str(_s2["n"]), sg(_s2["stat"], 2), f3(_s2["p_one_sided"]), f3(R["holm"]["H2_shock"])],
             ["H3", "Global vs. own-history LightGBM, nine high-concentration series, pinball", f"{f3(_h3['model'])} vs. {f3(_h3['reference'])}", f"{pct(_h3['relative_improvement'])} ({pci(*_h3['ci95'])})", str(_h3["n"]), sg(_h3["stat"], 2), f3(_h3["p_one_sided"]), f3(R["holm"]["H3"])],
             ["H4", "Forecast probability vs. HHI, PR-AUC (block bootstrap)", f"{f3(_h4['pr_auc_model'])} vs. {f3(_h4['pr_auc_hhi'])}", f"{sg(_h4['pr_auc_model'] - _h4['pr_auc_hhi'])} ({ci(*_h4['diff_ci95'])})", str(_h4["cases"]), "–", pval(_h4["p_one_sided"]), pval(R["holm"]["H4"])]]
BENCH = {"naive": "Naive", "snaive": "Seasonal naive", "mean12": "12-month mean", "sarima": "SARIMA", "ets": "ETS", "persistence": "Persistence (last visible Q/B)", "hhi": "HHI ranking", "hhi_12m": "HHI ranking"}
STRATA = {"all": "All", "import_dominant": "Import-dominant", "other": "Other"}
BENCH_ROWS = [[STRATA[r.stratum], BENCH[r.benchmark], str(r.cases), str(r.positives), f3(r.pr_auc_lgbm), f3(r.pr_auc_benchmark), f"{sg(r.pr_auc_diff)} ({ci(r.diff_ci95_lo, r.diff_ci95_hi)})", pval(r.p_one_sided)]
              for r in csv(T / "h4_exploratory_benchmarks.csv").itertuples()]
_title = _ev.set_index("event_id").title
PAIR_ROWS = [[f"{EVENT_NO[r.event_id]}. {_title[r.event_id]}", f"{r.iso3} {PROD[r.product_group]}", f"{r.window_start} to {r.window_end}", f"{r.flagged_months} / {r.evaluable_months}", "Yes" if r.outcome == "label_fired" else "No", f2(r.chance)]
             for r in csv(ROB / "event_label_check.csv").itertuples()]
assert (len(PAIR_ROWS), sum(r[4] == "Yes" for r in PAIR_ROWS)) == (33, 13)

BLOCKS = [
    ("p", "This document accompanies the main paper. Section, table and equation references without the prefix S point to the main paper. Results come from the primary run of the project pipeline (rules v1.1, Comtrade snapshot of "
          "2 November 2026) and from exploratory runs logged in the decision log on 27 November, 19 December and 20 December 2026; the latter are labelled. “Diesel/fuel oil” is HS 271019 plus 271020. Country codes are ISO 3166 alpha-3.", "noindent"),

    ("h1", "Country and Series Selection", None),
    ("p", "The candidate population is 43 economies: the UN list of landlocked developing countries plus the landlocked states of Europe. A series is one country and one product. "
          "<<roles>> lists the 22 economies used and <<excluded>> the 21 without a usable monthly series."),
    ("table", {"key": "roles", "title": "Modelled Economies and Role of Each Series (22 Economies, 44 Series; 22 Evaluation Series from 13 Economies)",
               "widths": [5.0, 2.0, 4.5, 4.5], "header": ["Economy", "ISO3", "Gasoline", "Diesel/fuel oil"], "rows": ROLE_ROWS}),
    ("table", {"key": "excluded", "title": "Candidate Economies Not Used and the Reason", "widths": [5.0, 1.6, 10.4], "header": ["Economy", "ISO3", "Reason"], "rows": EXCLUDED_ROWS,
               "note": "The window has 140 months (January 2015 to August 2026). A training-only series needs at least 84 observed months, 84 months of supplier data, a median of at least 100 tonnes and no sign of fuel filed under another HS line."}),
    ("table", {
        "key": "counts", "title": "Counts Used in the Research Design",
        "widths": [6.0, 1.8, 9.0], "align": "lrl", "header": ["Quantity", "Value", "Refers to"],
        "rows": [
            ["Candidate economies", "43", "Population screened for data"],
            ["Modelled series (training pool)", "44", "22 economies × two products"],
            ["Evaluation series", "22", "Series from 13 economies meeting the stricter coverage rule"],
            ["Rolling forecast origins", "43", "Monthly, January 2023 to July 2026"],
            ["Evaluation series × origins with a forecast", "940", "22 × 43 = 946 less 6 where too few months were visible"],
            ["Observed forecast cases at h = 3", "867", "Target month observed; used by H2 and the ablations"],
            ["Common cases at h = 3", "738", "Cases that all nine models forecast"],
            ["Shortfall forecast cases", "861", "All three months of the target window observed; used by H4"],
            ["Positive cases (Q/B < 0.75)", "64", "Base rate 0.074; 28 episodes in 12 series"],
            ["Shock-window cases at h = 3", "111 / 104", "111 of the 867 cases of H2; 104 of the 738 common cases"],
        ]}),
    ("table", {"key": "lags", "title": "Publication Lag of Monthly Records since 2021, in Days (Months of 2021 and Later)",
               "widths": [4.6, 1.6, 2.2, 2.2, 2.2, 2.2, 2.0], "align": "llrrrrr", "header": ["Economy", "ISO3", "Months", "Lower quartile", "Median", "Upper quartile", "Maximum"], "rows": LAG_ROWS,
               "note": "Lag = days from the end of the month to its first release on UN Comtrade. Months not yet released at the snapshot are not counted, so lags of slow reporters are understated. Median of the 22 medians: 85.5 days."}),
    ("table", {"key": "kgz_val", "title": "Kyrgyzstan: Comtrade Mass against the National Energy Balance, and Russian Share",
               "widths": [1.0, 1.7, 1.8, 1.6, 1.1, 1.8, 1.8, 1.5, 1.1, 1.8, 1.8], "align": "lcrrcrrrccc", "size": 8,
               "header": ["Year", "Months observed (a)", "Gasoline: Comtrade", "Gasoline: balance", "Ratio", "D/FO: Comtrade", "D/FO: balance", "of which fuel oil", "Ratio", "Russian share, gasoline (b)", "Russian share, D/FO (b)"], "rows": BAL_ROWS,
               "note": "Masses in thousand tonnes a year. D/FO = diesel/fuel oil; its balance is diesel plus fuel oil. (a) Gasoline / D/FO; years with fewer than 12 observed months are not valid comparisons. (b) Median of the monthly shares; 2026 covers January to August without June and July. The balance ends in 2024. "
                       "Mean absolute difference over complete years since 2018: gasoline 3.7%, diesel/fuel oil about 17%."}),

    ("h1", "Event Calendar", None),
    ("p", "*Inclusion.* An event enters the calendar if (1) at least one public source describes it, (2) the source gives its start at least to the month, (3) it happened between January 2015 and November 2026, and (4) it could change the refined-fuel imports "
          "of at least one panel economy, or was reported as a shock to them. Events are never inferred from the import data and never edited to match a signal. Official sources are preferred, then news agencies and trade press, then national press. When sources "
          "disagree, the confidence grade is lowered. An event is split when its terms change materially, as with the Russian gasoline ban that was suspended in May 2024 and reinstated in August. The calendar was compiled by the first author; there was no second coder."),
    ("p", "*Classification.* Each event gets one role, which states the expected effect on recorded imports (<<event_rules>>), and one mechanism. Policy measures are not a role of their own: a measure that restricts supply to the country is a supply shortfall; a measure "
          "with no clear effect on imports is context. Only supply-shortfall and demand-shock events can explain a signal or enter the shock features."),
    ("table", {"key": "event_rules", "title": "Event Roles and Their Definitions", "widths": [2.6, 1.3, 5.2, 5.4, 2.5], "align": "lclll",
               "header": ["Role", "Events", "Definition", "Examples", "Can explain a signal"], "rows": ROLE_DEF}),
    ("p", "*Link to countries.* An event touches (a) the economies named in the source; (b) all panel economies, for global shocks; or (c) every *exposed* economy, for Russian export bans: those whose median Russian share in recorded imports of the product was at least 25% in "
          "the 12 months before the event month. Members of the Eurasian Economic Union that were formally exempt (Armenia, Belarus, Kazakhstan, Kyrgyzstan) are excluded from (c). When deliveries to an exempt country fell all the same, this is coded as a separate event with its own "
          "source, as for Kyrgyzstan in October 2025 and June 2026."),
    ("p", "*Link to products.* Gasoline events touch the gasoline series, diesel events the diesel/fuel oil series, and events on “fuel” both. Events that concern crude oil only touch no series; they are listed for context."),
    ("p", "*Dates.* The start date is the day the event took effect, or the first day of the month if the source gives only the month. The public date is the first day on which a source made the event known. A model may use an event from the end of the month of its public date; if "
          "this date is not known (nine events), the start date is used, which may be too early. Two cases differ: four events were announced in an earlier month than they started, and the three supply shortfalls among them count as recently announced from that month on and as active from their start; one event (the Kyrgyz "
          "shortage of June 2026) became public in the month after its start. The end date is the announced or reported end, the last report found, or an assumption; <<events>> says which. The shock features treat an event as active until this date, "
          "although the end may have become known only later."),
    ("p", "*Check of the signal.* The window of an event runs from its start month to two months after its end month, because a three-month mean still contains the event for two months. Start dates, not public dates, define the window, since the question is whether imports fell during the event."),
    ("table", {"key": "events", "title": "Event Calendar (37 Events)", "widths": [0.9, 3.0, 1.4, 1.7, 2.1, 1.7, 1.7, 1.9, 1.7, 1.8], "size": 7,
               "header": ["No.", "Event", "Role", "Mechanism", "Affected economies", "Products", "Start", "End (basis)", "Public since", "Confidence"], "rows": EVENT_ROWS,
               "note": "Country codes are ISO 3166 alpha-3. High confidence: two independent sources agree on the dates, or a primary official source. Medium: one reputable source, or sources that differ on dates or scope. Low: indirect evidence only. For E"
                       + EVENT_NO["RUS_2024_GASOLINE_BAN_2"][1:] + " the exemption of the Eurasian Economic Union is assumed, not confirmed by the sources."}),
    ("table", {"key": "event_sources", "title": "Sources of the Event Calendar (91 Links)", "widths": [1.0, 3.2, 12.8], "size": 7, "header": ["Event", "Publisher", "Address"], "rows": SOURCE_ROWS,
               "note": "Checked on 20 December 2026. Two pages had moved or disappeared; the table gives the English version of one (Kpler) and the archived copy of the other (NewsDay). Some publishers block automated checks, so their pages were not opened by script."}),

    ("h1", "Feature Dictionary and Model Settings", None),
    ("p", "All features are computed per forecast origin from data visible at that origin. Mass features are log(1 + mass) measured relative to the series level (the mean of log(1 + mass) over the last 12 visible months)."),
    ("table", {
        "key": "features", "title": "Features Used by the Learned Models",
        "widths": [2.6, 5.4, 9.0], "header": ["Group", "Feature", "Definition"],
        "rows": [
            ["Own history", "lag0 … lag17", "Visible log mass in each of the 18 months up to the origin, minus the level; missing if not visible"],
            ["Own history", "last1, last3", "Last visible value and mean of the last three visible values, minus the level"],
            ["Own history", "seas12, seas24", "Value of the target month 12 and 24 months earlier, minus the level"],
            ["Own history", "since_last, n_vis24", "Months since the last visible value; number of visible months in the last 24"],
            ["Own history", "vol12", "Standard deviation of the last 12 visible log values"],
            ["Temporal", "moy_sin, moy_cos", "Month of the target month on the unit circle"],
            ["Task", "h, is_sum3, is_distillate", "Horizon; flag of the three-month task; product flag"],
            ["Supplier", "hhi_12m", "HHI of partner shares over a trailing 12 months (at least 6 observed)"],
            ["Supplier", "largest_supplier_share, russia_share", "Share of the largest partner and of Russia in the same window"],
            ["Unit value", "uv_asof", "Brent-deflated log unit value of the last visible month minus its median over the previous 12 visible months"],
            ["Economic", "brent_log, brent_chg3, brent_chg12", "Log Brent price and its 3- and 12-month changes, lagged one month"],
            ["Economic", "fx_chg12, cpi_chg12", "12-month change of the exchange rate and consumer prices, lagged two months"],
            ["Geopolitical", "gpr_global, gpr_rus", "Global and Russia geopolitical risk indices, lagged one month"],
            ["Shock", "shock_supply_active, shock_supply_recent, shock_demand_active", "Counts of documented supply-shortfall events active at, or announced in the two months before, the origin, and of active demand shocks"],
        ]}),
    ("table", {
        "key": "settings", "title": "Model Specifications and Settings",
        "widths": [4.2, 12.8], "header": ["Model", "Specification"],
        "rows": [
            ["Naive", "Last visible value"],
            ["Seasonal naive", "Value of the same calendar month one year earlier"],
            ["12-month mean", "Mean of the last 12 visible months"],
            ["ETS", "Exponential smoothing, additive seasonality (period 12), no trend; needs an unbroken run of at least 36 visible months"],
            ["SARIMA", "(0,1,1)(0,1,1) with period 12"],
            ["LightGBM (local and global)", "Quantile objective, one model per quantile; 300 trees, learning rate 0.05, 15 leaves, minimum 20 samples per leaf (10 for local models), row and column subsampling 0.8; seed 0; local models need at least 40 training rows"],
            ["MLP (global)", "Standardized features with flags for missing lags, 8-dimensional country embedding; linear input layer to 64 units with ReLU; three residual blocks, each linear(64, 64) – ReLU – dropout 0.1 – linear(64, 64), added to the input and passed through ReLU; linear output "
                             "for five quantiles"],
            ["GRU (global)", "One-layer GRU with 32 units over the 18 lags and their visibility flags, oldest month first; its last state joins the MLP inputs; then as the MLP"],
            ["Training of both networks", "Pinball loss, one model for all horizons; AdamW, learning rate 0.002, weight decay 0.0001, batch size 256, 60 epochs, no early stopping; quantiles averaged over seeds 0–4"],
            ["Common", "Quantiles 0.025, 0.1, 0.5, 0.9, 0.975, sorted to prevent crossing; horizons 1, 3, 6 and the three-month mean; global models refitted every 3 origins on the expanding window; first training origin December 2016"],
            ["Conformal step", "Scores of the 24 previous origins with released outcomes, at least 30 scores, per model and horizon, pooled over series; calibration origins 2021–2022"],
            ["Shortfall label", "Q/B < 0.75 (sensitivity 0.70, 0.80); baseline over the 3 previous years"],
            ["Recalibration (post hoc)", "Platt scaling on released past outcomes; rolling: window of 24 origins and at least 10 events; fixed: one map fitted at the first evaluation origin (January 2023) and kept"],
            ["Alert budget, H3 set", "10% of forecast cases; largest-supplier share of at least 0.70 before 2023"],
        ],
        "note": "Settings are fixed defaults; no model was tuned."}),

    ("h1", "Additional Forecasting Results", None),
    ("table", {"key": "crps", "title": "MASE / Scaled CRPS by Model and Horizon (Common Cases: 778, 738, 678, 732)", "widths": [4.0, 3.2, 3.2, 3.2, 3.4], "align": "lcccc", "header": ["Model", *TASKS.values()],
               "rows": by_task(_ext, lambda r: f"{f3(r.MASE)} / {f3(r.CRPS)}"),
               "note": "CRPS is approximated from the five conformal quantiles and scaled like MASE. It inherits the effect of the two problem series described in Section IV-B and is not read for its level."}),
    ("table", {"key": "cov_hor", "title": "Coverage of 80% / 95% Intervals before and after the Conformal Step (Nominal 0.80 / 0.95)", "widths": [3.4, 2.3, 2.3, 2.3, 2.3, 2.3, 2.3], "align": "lcccccc",
               "header": ["Model", "h = 1, raw", "h = 1, conformal", "h = 3, raw", "h = 3, conformal", "h = 6, raw", "h = 6, conformal"],
               "rows": [[a[0], *[x for k in range(1, 4) for x in (a[k], b[k])]] for a, b in zip(by_task(_hor, lambda r: f"{f3(r.cover80_raw)} / {f3(r.cover95_raw)}", ("m1", "m3", "m6")),
                                                                                                by_task(_hor, lambda r: f"{f3(r.cover80)} / {f3(r.cover95)}", ("m1", "m3", "m6")))]}),
    ("table", {"key": "shock", "title": "Normal and Shock Windows at h = 3 (Common Cases: Normal n = 634, Shock n = 104)", "widths": [4.2, 2.5, 2.5, 2.5, 2.6, 2.6], "align": "lccccc",
               "header": ["Model", "MASE, normal", "MASE, shock", "Change", "Pinball, normal", "Pinball, shock"], "rows": SHOCK_ROWS}),
    ("table", {"key": "case_sets", "title": "MASE on Three Case Sets (Exploratory)", "widths": [6.6, 2.5, 2.5, 2.5, 2.7], "align": "lcccc", "header": ["Model", *TASKS.values()], "rows": CASE_ROWS,
               "note": "Bold: lowest value in the column within the case set. ETS misses cases because it needs 36 months without a gap; local LightGBM because it needs 40 training rows."}),
    ("table", {"key": "avail", "title": "MASE on Common, Own and Completed Case Sets, with Rank in Parentheses (Exploratory)", "size": 8, "panels": AVAIL_PANELS,
               "note": "Common cases: forecast by all nine models. Own cases: every case the model forecast. Gaps filled: where ETS or local LightGBM has no forecast, the forecast of the 12-month mean is used, so that all models are scored on all cases."}),
    ("table", {"key": "dropped", "title": f"MASE on the Common Cases / on the Cases Dropped by the Common-Case Filter (Dropped: {', '.join(map(str, _dn))})", "widths": [4.0, 3.2, 3.2, 3.2, 3.4], "align": "lcccc", "header": ["Model", *TASKS.values()],
               "rows": DROP_ROWS, "note": "Only models that forecast every case. A model whose error is higher on the dropped cases benefits from the filter; SARIMA is the only model that loses by it at every horizon."}),
    ("table", {"key": "missing", "title": "Cases at h = 3 without a Forecast of ETS or Local LightGBM", "widths": [5.0, 2.6, 3.0, 3.4, 3.0], "align": "lcccc", "header": ["Series", "Cases", "No ETS forecast", "No local LightGBM forecast", "Either missing"], "rows": MISS_ROWS,
               "note": "The other 14 series have no missing forecast. ETS fails where a gap breaks the required 36 consecutive months. Local LightGBM fails where fewer than 40 training examples had been released, which concerns only Andorra, a slow reporter."}),
    ("table", {"key": "pin_levels", "title": "Scaled Pinball Loss by Quantile Level at h = 3 (Exploratory)", "panels": PIN_PANELS,
               "note": "Mean and median are over cases, after averaging the five levels. In panel A the upper quantiles of the simple rules dominate; panel B shows that two series cause this."}),
    ("table", {"key": "cov_series", "title": "Coverage by Series at h = 3 (Exploratory; All Cases of Each Model)", "widths": [4.4, 2.0, 2.1, 2.3, 2.3, 1.5, 2.4], "align": "lcccccc",
               "header": ["Series", "Cases, LightGBM", "80%, raw", "80%, conformal", "95%, conformal", "Cases, ETS", "ETS, 80%, conformal"], "rows": COV_ROWS, "note": "LightGBM = global LightGBM. With about 40 cases per series one case is 2.5 percentage points."}),
    ("table", {"key": "kgz_all", "title": "Kyrgyzstan: MASE / Scaled Pinball Loss / 80% Coverage", "panels": KGZ_PANELS, "note": "ETS is scored on its own, smaller set of cases and is not comparable with the other rows."}),

    ("h1", "Signal Ranking and Calibration", None),
    ("table", {"key": "labels", "title": "H4 under Alternative Shortfall Labels (Forecast Probability vs. HHI)", "widths": [4.0, 2.0, 1.4, 1.7, 1.5, 2.0, 2.8, 1.6], "align": "lccccccc",
               "header": ["Label", "Positives / cases", "Base rate", "PR-AUC, forecast", "PR-AUC, HHI", "Recall, forecast / HHI", "Difference, 95% interval", "p (one-sided)"], "rows": LABEL_ROWS,
               "note": "Recall at a 10% alert budget. The event-calendar label marks windows of documented events; counts of the same events are model features, so this row is not independent evidence."}),
    ("table", {"key": "recal", "title": "Shortfall Probabilities before and after Recalibration (Post Hoc; Platt Scaling)", "widths": [3.2, 2.5, 1.7, 1.7, 1.6, 2.4, 1.7, 1.5], "align": "llcccccc",
               "header": ["Label", "Recalibration", "Mean p", "Base rate", "Brier", "Base-rate Brier", "PR-AUC", "Recall"], "rows": RECAL_ROWS,
               "note": "At the 0.80 threshold the Brier gain over the base rate is below 0.001, which is not evidence of skill."}),
    ("table", {"key": "prob_rules", "title": "How the Probability Is Read from Five Quantiles (Exploratory; 861 Cases, Base-Rate Brier 0.0688)", "widths": [2.2, 7.2, 1.7, 1.8, 1.8, 1.8], "align": "llcccc",
               "header": ["Quantiles", "Interpolation and tails", "Mean p", "Brier", "PR-AUC", "Recall"], "rows": PROB_ROWS,
               "note": "The paper uses the first row. The 0.75 threshold lies below the 0.025 quantile in 87 cases (10.1%), between 0.025 and 0.10 in 352, between 0.10 and 0.50 in 387 and above the median in 35."}),
    ("table", {"key": "h4_resample", "title": "H4 under Different Resampling Schemes (Exploratory; 2,000 Resamples)", "widths": [4.0, 5.4, 2.2, 3.6, 1.8], "align": "llccc",
               "header": ["Run", "Resampled unit", "PR-AUC difference", "95% interval", "p (one-sided)"], "rows": RES_ROWS, "note": "The pre-specified test uses blocks of six origins on the primary data."}),
    ("table", {"key": "h4_loso", "title": "H4 Leaving Out One Series at a Time (Exploratory)", "widths": [4.6, 2.6, 2.0, 2.0, 2.8, 2.4], "align": "lccccc",
               "header": ["Series left out", "Positives removed", "Cases", "Base rate", "PR-AUC, forecast", "PR-AUC, HHI"], "rows": LOSO_ROWS}),
    ("table", {"key": "h4_bench", "title": "Forecast Probability of Global LightGBM against Simple Forecasts and Screens (Exploratory)", "widths": [2.5, 2.9, 1.3, 1.6, 1.8, 2.0, 4.0, 1.6], "align": "llcccccc", "size": 8,
               "header": ["Stratum", "Benchmark", "Cases", "Positives", "PR-AUC, LightGBM", "PR-AUC, benchmark", "LightGBM minus benchmark (95% interval)", "p, one-sided"], "rows": BENCH_ROWS,
               "note": "Positive difference = LightGBM ranks better. ETS covers 796 of the 861 cases, so LightGBM is recomputed on the same 796. Import-dominant = net imports of motor gasoline and gas/diesel oil at least 0.90 of supply over 2015–2024 in the UN Energy Statistics "
                       "Database. We call a difference significant only if the 95% interval excludes zero."}),
    ("table", {"key": "event_pairs", "title": "Signals in Windows of Documented Supply Events (Exploratory)", "widths": [6.0, 2.7, 3.6, 1.8, 1.4, 1.5], "align": "lllccc", "size": 8,
               "header": ["Event", "Series", "Window", "Flagged / evaluable months", "Signal", "Chance"], "rows": PAIR_ROWS,
               "note": "Window = event months plus two months, because the signal uses a three-month mean. Chance = share of all windows of the same length in the same series that contain a signal; the sum is 12.5, against 13 observed."}),

    ("h1", "Robustness and Tests", None),
    ("table", {"key": "tests", "title": "Primary Hypothesis Tests (h = 3; n = Origins for H1–H3, Forecast Cases for H4)", "widths": [1.6, 4.8, 2.2, 3.6, 0.9, 1.2, 1.5, 1.6], "align": "llllcccc",
               "header": ["Test", "Comparison", "Values", "Change (95% interval)", "n", "HLN stat.", "p (one-sided)", "p (Holm)"], "rows": TEST_ROWS,
               "note": "HLN = Diebold–Mariano statistic with the Harvey–Leybourne–Newbold correction on per-origin mean losses; a negative value favours the first model. p-values are one-sided in the direction of the hypothesis. Intervals are 95% moving-block bootstrap "
                       "percentile intervals over origins (blocks of six, 2,000 resamples). Supplement to H1: global LightGBM against the seasonal naive on the Kyrgyz series, one-sided p = 0.0039 (not in the Holm set)."}),
    ("table", {"key": "pooling", "title": "Global LightGBM against Local Models on the Panel at h = 3 (Exploratory)", "widths": [2.4, 2.9, 2.5, 1.4, 1.2, 2.3, 1.5, 2.8], "align": "llllcccc", "size": 8,
               "header": ["Run", "Series", "Local model", "Score", "Cases", "Global / local", "Gain", "95% interval"], "rows": POOL_ROWS,
               "note": "Positive gain = global LightGBM better. The two series are Azerbaijani gasoline and Bolivian diesel/fuel oil. Cases are those that both models forecast."}),
    ("table", {"key": "ablations", "title": "Ablations of Global LightGBM at h = 3: Change Relative to the Full Model (Positive = Worse; Single Untested Runs)", "widths": [7.4, 1.8, 2.4, 2.4, 2.4], "align": "lcccc",
               "header": ["Variant", "Cases", "MASE change", "Pinball change", "80% coverage"], "rows": ABL_ROWS,
               "note": "(a) Trained and scored on the 10 import-dominant series. (b) Scored on the Kyrgyz series. (c) On the cases both models forecast."}),
    ("table", {"key": "runs_full", "title": "Primary Analysis and Data-Error Analyses in Full (Exploratory)",
               "size": 8, "panels": [run_panel("Runs A and B: Bolivian diesel/fuel oil, 2019–2021", ("Primary", "A", "B")), run_panel("Runs C to F: Azerbaijani months and the symmetric rule", ("C", "D", "E", "F")),
                                                                                                          run_panel("Runs G to I: exclusion of all problem series and correction", ("G", "H", "I"))],
               "note": "A: Bolivian diesel/fuel oil 2019–2021 masked, models rebuilt. B: the Bolivian series dropped from evaluation. C: 18 Azerbaijani gasoline months (flagged high or below 100 t) masked, rebuilt without the GRU. D: Azerbaijani gasoline dropped from evaluation. "
                       "E: every flagged high unit value treated as missing in all 44 series, rebuilt. F: as E, with Azerbaijani gasoline and Bolivian diesel/fuel oil dropped from evaluation. G: both Bolivian series and Azerbaijani gasoline dropped from evaluation. H: both Bolivian series "
                       "corrected, rebuilt without the GRU. I: as H, with the months of C masked as well, all nine models. Series lists were held fixed. The candidate of H2 is chosen on the 2021–2022 origins of each run."}),
    ("table", {"key": "seeds", "title": "LightGBM Seeds (Exploratory; Global, Local and Own-History Models Refitted)", "widths": [2.1, 1.4, 1.5, 3.7, 1.5, 2.8, 1.3, 1.4, 1.4], "align": "lcccccccc", "size": 8,
               "header": ["Run", "H1", "H2, shock", "H3 (95% interval)", "H4, PR-AUC", "H4 difference, 95% interval", "Brier", "MASE, h = 3", "Pinball, h = 3"], "rows": SEED_ROWS,
               "note": "MASE and pinball loss of global LightGBM on all 867 cases. Holm p-values: H1 and H2 1.000, H3 0.405 to 0.941, H4 below 0.001 for every seed."}),

    ("h1", "Corrected Bolivian Records", None),
    ("p", "*What is wrong.* For 2019–2021 the field “net weight” of the Bolivian records holds cubic metres (HS 271019) or zero (HS 271012), and the field “alternative quantity”, labelled cubic metres, holds kilograms: for rows with 95% of the value of HS 271019 the ratio of the two is a "
          "plausible density, with a median of 842 kg per cubic metre. From January 2022 every net weight of both products is an estimate that UN Comtrade derives from the value at one price per year. Bolivia also reported a gross weight for the same rows. Fuel is shipped in bulk, so "
          "gross and net weight are nearly equal."),
    ("p", "*Correction.* The mass is read from the alternative quantity for 2019–2021 and from the gross weight for January 2022 to August 2026. No number is scaled or estimated by us; monthly totals, unit values and supplier shares are recomputed from the partner rows. <<fields>> shows why we "
          "trust the result: the corrected unit value is 1.2 to 1.5 times the level of other importers, as in 2015–2017 (1.2 to 1.4), while the published net weight implies 1.7 to 2.5 times that level for diesel/fuel oil from 2022 and an absurd value before. For 2018 part of the gasoline weights is estimated and only a "
          "volume is reported next to them, so 2018 is unchanged."),
    ("p", "*What cannot be corrected.* The implausible Azerbaijani gasoline months of 2015–2018 have no second quantity. They can only be masked."),
    ("table", {"key": "fields", "title": "Bolivia: Unit Value Implied by Each Quantity Field (USD per Tonne)", "size": 8, "panels": FIELD_PANELS,
               "note": "Other importers: median of Switzerland, Luxembourg, Moldova, North Macedonia and Paraguay, rows with a reported net weight. Where the published net weight is zero, Comtrade's own estimated quantity is used, as in the primary analysis. 2026: January to August."}),
    ("table", {"key": "pin_runs", "title": "Excluding, Masking and Correcting the Problem Series at h = 3: Mean Pinball Loss / Median Pinball Loss / MASE (Exploratory)", "size": 8, "widths": [3.2, 3.4, 3.4, 3.4, 3.4], "align": "lcccc",
               "header": ["Model", *[n for _, n in APPROACH]], "rows": PINRUN_ROWS,
               "note": f"Primary: data as published. Excluded: primary forecasts, both Bolivian series and Azerbaijani gasoline left out of the evaluation. Masked: every flagged high unit value treated as missing, rebuilt. Corrected: Bolivian mass read from the right field, 18 "
                       f"Azerbaijani months masked, rebuilt. Common cases: {PINRUN_CASES}."}),

    ("h1", "Independent Records for Kyrgyzstan", None),
    ("p", "We downloaded all exports to Kyrgyzstan reported to UN Comtrade for the four HS lines from January 2015 to November 2026 (retrieved on 20 December 2026, after the analysis) and compared them with the Kyrgyz import records. Exports are valued free on board and imports with freight, and shipments cross "
          "the border later than they leave, so ratios near one are expected, not exact agreement. Monthly reports of the Kyrgyz statistical committee give total imports in value, without fuels, and are therefore no check of fuel volumes."),
    ("table", {"key": "mirror_last", "title": "Which Exporters Publish Monthly Data (Status of 20 December 2026)", "widths": [4.2, 2.8, 4.2, 2.8, 3.0], "align": "lcccc",
               "header": ["Reporter", "Last published month", "Published, May–Sept. 2026", "Share in Kyrgyz gasoline imports, 2025–2026", "Share in Kyrgyz diesel/fuel oil imports, 2025–2026"], "rows": LAST_ROWS,
               "note": "Shares in the mass recorded by Kyrgyzstan from January 2025 to August 2026 (without June and July 2026)."}),
    ("table", {"key": "mirror_ratio", "title": "Exports to Kyrgyzstan Reported by the Exporter / Imports Recorded by Kyrgyzstan, kt (Ratio Imports to Exports)", "size": 8, "panels": MIRROR_PANELS,
               "note": "Months reported by both sides only; pairs below 1 kt of exports are omitted. Last column: share of the recorded Kyrgyz imports, by mass, for which the exporter published a record of the same month."}),
    ("table", {"key": "crisis", "title": "Kyrgyzstan in 2026: Recorded Imports (kt), Three-Month Mean over Baseline (Q/B) and Forecast Probability", "widths": [2.4, 2.6, 2.3, 2.5, 2.6, 2.3, 2.5], "align": "lcccccc",
               "header": ["Window ends", "Gasoline, kt", "Gasoline, Q/B", "Gasoline, forecast p", "Diesel/fuel oil, kt", "Diesel/fuel oil, Q/B", "Diesel/fuel oil, forecast p"], "rows": CRISIS_ROWS,
               "note": "Imports refer to the last month of the window. **S** = import-shortfall signal (Q/B < 0.75). Forecast p = probability of global LightGBM before recalibration, issued three months before the end of the window. (a) Published after the analysis snapshot of 2 November 2026; these "
                       "months are described here and were not used in any forecast, label or test."}),

    ("h1", "Literature, Sources and Additional Figures", None),
    ("table", {
        "key": "literature", "title": "Comparison of the Most Relevant Studies",
        "widths": [2.8, 3.6, 3.3, 2.3, 2.2, 2.8],
        "header": ["Study", "Setting and target", "Method", "Probabilistic output", "Release lags", "Relevance"],
        "rows": [
            ["Zhu (2023)", "30 countries, annual oil demand", "Statistical models, SVR", "No", "No", "Pooled, but demand and annual"],
            ["Sharma et al. (2024)", "India, monthly diesel demand", "ARIMA-type, neural networks", "No", "No", "Monthly fuel demand, not imports"],
            ["Sizza et al. (2026)", "Tanzania, petroleum import demand", "Distributed-lag, error-correction", "No", "No", "Import determinants, explanatory"],
            ["Kwon and Jeong (2026)", "Korea, monthly product imports, disruption onset", "Gradient boosting vs. concentration", "Rankings, precision–recall", "Not modelled", "Nearest prior study for H4"],
            ["Intarasat et al. (2026)", "Norway, Thailand, oil exports", "Deep network", "No", "Yes (preprint)", "Release-calendar masking"],
            ["Chinn et al. (2026)", "World trade, monthly", "Machine-learning nowcasting", "No", "Real-time (from abstract)", "Real-time ML for trade"],
            ["Yolusever (2026)", "Cross-country annual panels", "Pooled and shrunk models", "No", "No", "Pooling gain reverses with heterogeneity"],
            ["Khan and Wyrwa (2025)", "Europe, hourly renewable shortfall", "Boosting plus classifier", "Yes (alarm)", "No", "Probabilistic warning template"],
        ],
        "note": "SVR = support vector regression; ML = machine learning. Full details are in the reference list of the main paper, except Khan and Wyrwa (2025): A. Khan and A. Wyrwa, “An early warning system for renewable energy supply shortfalls in Europe using integrated "
                "machine learning and spatiotemporal energy data,” in 2025 14th International Conference on Renewable Energy Research and Applications (ICRERA), 2025, pp. 1344–1350, doi: 10.1109/ICRERA66237.2025.11283745."}),
    ("table", {
        "key": "sources", "title": "Data Sources and Their Role (Full List)",
        "widths": [5.8, 7.4, 3.8], "header": ["Source", "Role in the study", "Coverage"],
        "rows": [
            ["UN Comtrade monthly partner records", "Primary physical import data: targets and supplier shares", "All series, 2015-01 to 2026-08"],
            ["NSC Fuel and Energy Balance", "Annual physical-volume validation", "Kyrgyzstan only, to 2024"],
            ["NSC import tables and monthly express reports", "Import-value validation", "Kyrgyzstan only"],
            ["Mirror statistics (Russian exports to the candidates, 2015–2021); annual World rows", "Record reconciliation", "Candidate economies"],
            ["EIA Brent price, BIS exchange rates, IMF consumer prices, geopolitical risk index", "Explanatory variables, lagged one or two months", "Monthly, to 2026-09"],
            ["World Development Indicators", "Descriptive only", "Annual, to 2025"],
            ["UN Energy Statistics Database", "Importer type for exploratory strata (net import share)", "Annual, 2015–2024"],
            ["Event calendar (37 sourced events)", "Shock features and the check of the signal", "2015–2026"],
        ]}),
    ("fig", "figS_framework.png", 12.5, "Research framework, from data acquisition to hypothesis testing.", "figS1"),
    ("fig", "figS_workflow.png", 14.0, "Data processing and validation workflow, from raw Comtrade responses to the modelling dataset.", "figS2"),
    ("fig", "figS_mase.png", 15.0, "MASE by model and horizon in the evaluation set; the dashed line at 1.0 is the historical seasonal-naive error. The axis starts at 0.85.", "figS3"),
]

# ------------------------------------------------------------------ numbering
NUMBERS = {}
for _b in BLOCKS:
    if _b[0] == "table":
        NUMBERS[_b[1]["key"]] = f"S{len(NUMBERS) + 1}"
        _b[1]["id"] = NUMBERS[_b[1]["key"]]


def _resolve(x):
    import re
    if isinstance(x, str):
        return re.sub(r"<<(\w+)>>", lambda m: f"Table {NUMBERS[m.group(1)]}", x)
    if isinstance(x, (list, tuple)):
        return type(x)(_resolve(v) for v in x)
    if isinstance(x, dict):
        return {k: _resolve(v) for k, v in x.items()}
    return x


BLOCKS = _resolve(BLOCKS)
