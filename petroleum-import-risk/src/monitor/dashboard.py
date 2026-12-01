"""Streamlit client for the Fuel Import Risk Monitor. Talks to the API only.

Run: streamlit run src/monitor/dashboard.py   (API address from MONITOR_API_URL, default http://localhost:8000)
"""
import os

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

API = os.getenv("MONITOR_API_URL", "http://localhost:8000")
COLORS = {"green": "#2e7d32", "amber": "#ef8f00", "red": "#c62828", "unknown": "#757575"}
PRODUCT_LABEL = {"gasoline": "gasoline (HS 271011+271012)", "distillates": "distillates incl. blends (HS 271019+271020)"}

st.set_page_config(page_title="Fuel Import Risk Monitor", layout="wide")


class ApiUnavailable(Exception):
    pass


@st.cache_data(ttl=300)
def get(path, **params):
    r = requests.get(f"{API}{path}", params=params, timeout=30)
    if r.status_code == 404:
        return None
    if r.status_code == 503:
        raise ApiUnavailable(r.json())
    r.raise_for_status()
    return r.json()


try:
    health = get("/health")
except ApiUnavailable as e:
    body = e.args[0]
    st.error("The monitor API is running but required data or model artifacts are missing.")
    st.dataframe(pd.DataFrame(body.get("missing", [])), hide_index=True, use_container_width=True)
    st.caption(body.get("hint", ""))
    st.stop()
except requests.RequestException as e:
    st.error(f"The monitor API at {API} is not reachable: {e}")
    st.stop()

st.title("Fuel Import Risk Monitor")
if health.get("synthetic"):
    st.warning("SYNTHETIC TEST DATA: this instance serves the test fixture, not research results.")
st.caption(f"Forecast origin {health['latest_origin']} · model {health['model']} · dataset {health.get('dataset_version')} "
           f"(snapshot {health.get('snapshot_id')}) · rules v{health.get('rules_version')} · research prototype. Customs data are "
           "published with a lag of 2-4 months, so this is an early warning based on the latest released data, not a live feed.")

with st.expander("How to read this monitor (limitations)", expanded=False):
    st.markdown(
        "- **Import-shortfall signal** - the model's probability that recorded imports over the next three months fall below "
        "75% of the seasonal baseline (same calendar months of the previous three years), recalibrated on past outcomes. "
        "In backtests it ranked shortfalls better than supplier concentration but was **not** significantly better than simple "
        "forecasts, and it has no Brier skill over the base rate.\n"
        "- **Not a physical fuel shortage** - domestic production, stocks, smuggling, prices and FX are not observed. A low-import "
        "month can be met from stocks; a shortage can happen with normal imports.\n"
        "- **Supplier concentration (HHI, largest supplier share)** - a backward-looking description of the supplier mix over "
        "the last 12 months. It is context, not a forecast.\n"
        "- **Forecast uncertainty** - the shaded bands are the 80% and 95% forecast intervals for monthly import mass (tonnes). "
        "Wide bands mean the model is unsure; they are not a risk score.\n"
        "- Data: UN Comtrade first-release records (for Kyrgyzstan, later national figures run about 9% higher than recent first releases). Absent months stay "
        "absent: nothing is interpolated or set to zero.")

risk = get("/risk")
table = pd.DataFrame(risk["rows"])
series = pd.DataFrame(get("/series"))
table = table.merge(series[["iso3", "product", "country", "tier"]], on=["iso3", "product"], how="left")

left, right = st.columns([2, 3])
with left:
    st.subheader("Import-shortfall signal, next three months (watch-list)")
    st.caption("Probability that imports fall below 75% of the seasonal baseline over the next three months. "
               "Amber ≥ 20%, red ≥ 40%. Not a probability of physical shortage.")
    show = table[["country", "product", "tier", "p_shortfall", "status", "hhi_12m", "months_since_data"]].copy()
    show["p_shortfall"] = (show.p_shortfall * 100).round(0)
    st.dataframe(show.rename(columns={"p_shortfall": "signal %", "hhi_12m": "HHI (12m)", "months_since_data": "data age (months)"}),
                 hide_index=True, use_container_width=True)

with right:
    countries = table[["iso3", "country"]].drop_duplicates().sort_values("country")
    names = countries.country.tolist()
    country = st.selectbox("Country", names, index=next((i for i, c in enumerate(countries.iso3) if c == "KGZ"), 0))
    iso3 = countries.iloc[names.index(country)].iso3
    products = sorted(table[table.iso3 == iso3]["product"].unique())
    product = st.selectbox("Product", products, index=products.index("gasoline") if "gasoline" in products else 0,
                           format_func=lambda p: PRODUCT_LABEL.get(p, p))
    pick = table[(table.iso3 == iso3) & (table["product"] == product)].iloc[0]
    fc = get(f"/forecast/{iso3}/{product}")
    hist = pd.DataFrame(fc["history"])
    f = pd.DataFrame([x for x in fc["forecasts"] if x["task"] != "sum3"])
    status = pick.status
    if pd.notna(pick.p_shortfall):
        st.markdown(f"**Import-shortfall signal:** <span style='color:{COLORS[status]};font-weight:600'>{status.upper()}</span> · "
                    f"{pick.p_shortfall:.0%}{' (recalibrated)' if pick.recalibrated else ' (raw, no recalibration yet)'}",
                    unsafe_allow_html=True)
    else:
        st.markdown("**Import-shortfall signal:** unknown (no probability for this series at this origin)")
    age = pick.get("months_since_data")
    st.markdown("**Data age:** " + (f"{int(age)} months since the last released data" if pd.notna(age) else "unknown")
                + " (customs data are released with a lag; the signal reflects data up to that month).")
    fig = go.Figure()
    if not hist.empty:
        seen = hist[hist.public_at_origin]
        later = hist[~hist.public_at_origin & hist.mass_t.notna()]
        fig.add_trace(go.Scatter(x=seen.month, y=seen.mass_t / 1000, mode="lines+markers", name="released by origin",
                                 line=dict(color="black"), connectgaps=False))
        if not later.empty:
            fig.add_trace(go.Scatter(x=later.month, y=later.mass_t / 1000, mode="markers", name="released after origin",
                                     marker=dict(color="grey", symbol="circle-open")))
    if not f.empty:
        fig.add_trace(go.Scatter(x=list(f.target_month) + list(f.target_month[::-1]), y=list(f.q975_t / 1000) + list(f.q025_t[::-1] / 1000),
                                 fill="toself", mode="lines", fillcolor="rgba(30,100,200,0.12)", line=dict(width=0), name="95% interval"))
        fig.add_trace(go.Scatter(x=list(f.target_month) + list(f.target_month[::-1]), y=list(f.q900_t / 1000) + list(f.q100_t[::-1] / 1000),
                                 fill="toself", mode="lines", fillcolor="rgba(30,100,200,0.25)", line=dict(width=0), name="80% interval"))
        fig.add_trace(go.Scatter(x=f.target_month, y=f.q500_t / 1000, mode="lines+markers", name="median forecast", line=dict(color="#1e64c8")))
    fig.update_layout(title=f"{country} · {product} · origin {fc['origin']}",
                      yaxis_title="thousand tonnes", height=400, margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation="h"))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Gaps in the black line are months with no usable record; they are not zero imports.")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Supplier mix, last 12 months")
        sup = get(f"/suppliers/{iso3}/{product}")
        if sup and sup["suppliers"]:
            s = pd.DataFrame(sup["suppliers"]).head(6)
            st.caption(f"{sup['window']} · share of import mass · HHI (12m) "
                       + (f"{pick.hhi_12m:.2f}" if pd.notna(pick.hhi_12m) else "n/a") + " · backward-looking context, not a forecast")
            st.bar_chart(s.set_index("name").share)
        else:
            st.info("No partner-level data for this series.")
    with c2:
        st.subheader("Documented events")
        evs = pd.DataFrame(get(f"/events/{iso3}"))
        if evs.empty:
            st.info("No events in the calendar for this country.")
        else:
            st.dataframe(evs[["start", "end", "title", "role"]].sort_values("start", ascending=False), hide_index=True, use_container_width=True)
            st.caption("Sourced shock calendar (config/shock_events.csv). An event enters the model's information set only from its announcement date.")

with st.expander("Backtest performance (origins 2023 onward)"):
    perf = pd.DataFrame(get("/performance") or [])
    if not perf.empty:
        st.dataframe(perf.pivot(index="model", columns="task", values="MASE").round(3), use_container_width=True)
        st.caption("MASE below 1 beats the historical seasonal-naive error. Full results: reports/phase3/results.md.")
