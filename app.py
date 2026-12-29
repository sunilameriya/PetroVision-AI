from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
PRICE_FILE = ROOT / "data" / "processed" / "oil_prices.csv"
FEATURE_FILE = ROOT / "data" / "processed" / "oil_features.csv"
METRICS_FILE = ROOT / "data" / "processed" / "model_metrics.json"

st.set_page_config(page_title="PetroVision AI", layout="wide")
st.title("🛢️ PetroVision AI")
st.caption("Global Oil Market Intelligence & Price Shock Research | EIA-sourced daily spot prices via FRED")

if not PRICE_FILE.exists():
    st.warning("No source data found. Run: python src/download_data.py --start 2010-01-01")
    st.stop()

df = pd.read_csv(PRICE_FILE, parse_dates=["date"]).sort_values("date")
if FEATURE_FILE.exists():
    feat = pd.read_csv(FEATURE_FILE, parse_dates=["date"])
else:
    feat = df.copy()

min_d, max_d = df["date"].min().date(), df["date"].max().date()
date_range = st.sidebar.date_input("Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
if isinstance(date_range, tuple) and len(date_range) == 2:
    view = df[df["date"].between(pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]))]
else:
    view = df.copy()

latest = view.dropna(subset=["brent_usd_per_barrel"]).tail(1)
if latest.empty:
    st.info("No Brent observations in this selected date range.")
    st.stop()

a, b, c, d = st.columns(4)
a.metric("Latest Brent (USD/bbl)", f"${latest.iloc[0]['brent_usd_per_barrel']:.2f}")
wti_latest = view.dropna(subset=["wti_usd_per_barrel"]).tail(1)
b.metric("Latest WTI (USD/bbl)", f"${wti_latest.iloc[0]['wti_usd_per_barrel']:.2f}" if not wti_latest.empty else "N/A")
c.metric("Brent observations", f"{view['brent_usd_per_barrel'].notna().sum():,}")
spread = latest.iloc[0].get("brent_minus_wti_usd")
d.metric("Latest Brent-WTI spread", f"${spread:.2f}" if pd.notna(spread) else "N/A")

st.subheader("Benchmark spot prices")
long = view.melt(id_vars="date", value_vars=["brent_usd_per_barrel", "wti_usd_per_barrel"],
                 var_name="benchmark", value_name="usd_per_barrel").dropna()
st.plotly_chart(px.line(long, x="date", y="usd_per_barrel", color="benchmark",
                        labels={"usd_per_barrel": "USD per barrel", "date": "Date"},
                        title="Daily Brent and WTI spot prices"), use_container_width=True)

st.subheader("Brent–WTI spread")
spread_df = view.dropna(subset=["brent_minus_wti_usd"])
st.plotly_chart(px.line(spread_df, x="date", y="brent_minus_wti_usd",
                        labels={"brent_minus_wti_usd": "USD per barrel"},
                        title="Brent minus WTI"), use_container_width=True)

if "brent_return_1d" in feat.columns:
    fview = feat[feat["date"].between(pd.Timestamp(view["date"].min()), pd.Timestamp(view["date"].max()))]
    st.subheader("Daily Brent returns")
    st.plotly_chart(px.line(fview, x="date", y="brent_return_1d",
                            title="Daily percentage returns (not price changes)"), use_container_width=True)
    if "brent_price_shock" in fview.columns:
        shocks = fview[fview["brent_price_shock"] == 1]
        st.write(f"Statistical shock flags in selected period: **{len(shocks):,}**")
        st.dataframe(shocks[["date", "brent_usd_per_barrel", "brent_return_1d", "brent_shock_threshold"]].tail(20),
                     use_container_width=True)

if METRICS_FILE.exists():
    st.subheader("Machine-learning holdout evaluation")
    metrics = json.loads(METRICS_FILE.read_text())
    st.caption(f"Target: {metrics['target']} | Test period: {metrics['test_start']} to {metrics['test_end']}")
    cols = st.columns(5)
    for col, key in zip(cols, ["accuracy", "precision", "recall", "f1", "roc_auc"]):
        val = metrics.get(key)
        col.metric(key.upper(), f"{val:.3f}" if isinstance(val, (float, int)) else "N/A")
    st.info("These are measured historical holdout metrics, not a guarantee of future forecasting performance.")

st.caption("Source: U.S. Energy Information Administration (EIA), via FRED. Spot prices are not futures prices. "
           "Statistical shocks do not establish geopolitical causation.")
