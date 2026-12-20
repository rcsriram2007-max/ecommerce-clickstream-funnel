import duckdb
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy.stats import norm

st.set_page_config(
    page_title="E-Commerce Clickstream & Funnel Tracker",
    page_icon="📊",
    layout="wide",
)

st.title("📊 E-Commerce Clickstream Analytics & Funnel Tracker")
st.caption("Powered by DuckDB • SQL Funnel Analytics • Statistical A/B Testing")

@st.cache_data
def load_data():
    con = duckdb.connect("data/clickstream.db", read_only=True)
    df = con.execute("SELECT * FROM events").df()
    con.close()
    df["event_time"] = pd.to_datetime(df["event_time"])
    return df

df = load_data()

# Sidebar Filters
st.sidebar.header("Filters")
min_date = df["event_time"].dt.date.min()
max_date = df["event_time"].dt.date.max()
date_range = st.sidebar.date_input("Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)

devices = st.sidebar.multiselect("Device", options=sorted(df["device"].unique()), default=sorted(df["device"].unique()))
sources = st.sidebar.multiselect("Traffic Source", options=sorted(df["traffic_source"].unique()), default=sorted(df["traffic_source"].unique()))
ab_groups = st.sidebar.multiselect("A/B Group", options=sorted(df["ab_group"].unique()), default=sorted(df["ab_group"].unique()))

if len(date_range) == 2:
    start_d, end_d = date_range
else:
    start_d = end_d = date_range[0]

filtered = df[
    (df["event_time"].dt.date >= start_d)
    & (df["event_time"].dt.date <= end_d)
    & (df["device"].isin(devices))
    & (df["traffic_source"].isin(sources))
    & (df["ab_group"].isin(ab_groups))
]

if filtered.empty:
    st.warning("No data matches the selected filters. Adjust your sidebar selections.")
    st.stop()

# KPI Row
sessions = filtered["session_id"].nunique()
carts = filtered.loc[filtered["event_type"] == "add_to_cart", "session_id"].nunique()
purchases = filtered.loc[filtered["event_type"] == "purchase", "session_id"].nunique()
revenue = filtered.loc[filtered["event_type"] == "purchase", "price"].sum()

conv_rate = (purchases / sessions * 100) if sessions else 0
abandon_rate = ((carts - purchases) / carts * 100) if carts else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sessions", f"{sessions:,}")
k2.metric("Overall Conversion Rate", f"{conv_rate:.2f}%")
k3.metric("Cart Abandonment Rate", f"{abandon_rate:.2f}%")
k4.metric("Total Revenue", f"${revenue:,.2f}")

st.divider()

# Funnel Chart & Device Breakdown
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Conversion Funnel")
    stages = ["page_view", "product_view", "add_to_cart", "begin_checkout", "purchase"]
    stage_labels = ["Page View", "Product View", "Add to Cart", "Begin Checkout", "Purchase"]
    counts = [filtered.loc[filtered["event_type"] == s, "session_id"].nunique() for s in stages]

    fig_funnel = go.Figure(
        go.Funnel(
            y=stage_labels,
            x=counts,
            textinfo="value+percent initial+percent previous",
            marker=dict(color=["#1f77b4", "#2c8fc9", "#3ca7de", "#52bfe8", "#2ca02c"]),
        )
    )
    fig_funnel.update_layout(margin=dict(l=20, r=20, t=20, b=20), height=380)
    st.plotly_chart(fig_funnel, use_container_width=True)

with col_right:
    st.subheader("Conversion Rate by Device & Traffic Source")
    seg = (
        filtered.groupby(["traffic_source", "device"])
        .agg(
            sessions=("session_id", lambda x: x[filtered.loc[x.index, "event_type"] == "page_view"].nunique()),
            purchases=("session_id", lambda x: x[filtered.loc[x.index, "event_type"] == "purchase"].nunique()),
        )
        .reset_index()
    )
    seg["conversion_rate_pct"] = np.where(seg["sessions"] > 0, seg["purchases"] / seg["sessions"] * 100, 0)

    fig_bar = px.bar(
        seg,
        x="traffic_source",
        y="conversion_rate_pct",
        color="device",
        barmode="group",
        labels={"traffic_source": "Traffic Source", "conversion_rate_pct": "Conversion Rate (%)", "device": "Device"},
        height=380,
    )
    fig_bar.update_layout(margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# A/B Test Panel
st.subheader("A/B Test: Checkout Conversion (Control vs. Variant)")
if set(["control", "variant"]).issubset(set(ab_groups)):
    c_df = filtered[filtered["ab_group"] == "control"]
    v_df = filtered[filtered["ab_group"] == "variant"]

    n_c = c_df.loc[c_df["event_type"] == "begin_checkout", "session_id"].nunique()
    x_c = c_df.loc[c_df["event_type"] == "purchase", "session_id"].nunique()
    n_v = v_df.loc[v_df["event_type"] == "begin_checkout", "session_id"].nunique()
    x_v = v_df.loc[v_df["event_type"] == "purchase", "session_id"].nunique()

    if n_c > 0 and n_v > 0:
        p_c, p_v = x_c / n_c, x_v / n_v
        diff = p_v - p_c
        rel_lift = (diff / p_c) * 100 if p_c > 0 else 0
        p_pool = (x_c + x_v) / (n_c + n_v)
        se = np.sqrt(p_pool * (1 - p_pool) * (1 / n_c + 1 / n_v))
        z_stat = diff / se if se > 0 else 0
        p_val = 2 * (1 - norm.cdf(abs(z_stat)))

        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Control Conversion", f"{p_c * 100:.2f}%", f"{x_c:,} / {n_c:,}")
        a2.metric("Variant Conversion", f"{p_v * 100:.2f}%", f"{x_v:,} / {n_v:,}")
        a3.metric("Relative Lift", f"{rel_lift:+.2f}%", f"{diff * 100:+.2f} pp")
        a4.metric("P-value", f"{p_val:.5f}", "Significant (p < 0.05)" if p_val < 0.05 else "Not Significant")
    else:
        st.info("Not enough checkout sessions in the filtered range to compute the A/B test.")
else:
    st.info("Select both **control** and **variant** in the sidebar to view the A/B test comparison.")