import streamlit as st
import plotly.express as px
import pandas as pd

from src.utils import load_data


st.set_page_config(page_title="Time Analysis", layout="wide")

@st.cache_data
def load(path=None):
    return load_data(path)

st.title("Time Analysis — Trends & Patterns")

uploaded = st.sidebar.file_uploader("Upload CSV (optional)", type=["csv"]) 
data_path = uploaded if uploaded is not None else "ncr_ride_bookings.csv"
df = load(data_path)

st.markdown("### Daily ride counts & trend")
if "date" in df.columns:
    daily = df.groupby("date").size().reset_index(name="count")
    # Use every 7th point if many
    fig = px.line(daily, x="date", y="count", title="Daily ride counts")
    fig.update_traces(mode="lines+markers")
    st.plotly_chart(fig, use_container_width=True, key="time-daily-line")
    st.markdown("#### Interpretation\nDaily counts show seasonality and peaks. You can filter by status or vehicle type from the CSV for deeper insights.")
else:
    st.warning("No parsed `date` column available in the input data.")

st.markdown("---")

st.markdown("### Hour-of-day distribution (all data)")
if "hour" in df.columns:
    hour_counts = df[~df["hour"].isna()].groupby("hour").size().reset_index(name="count")
    fig2 = px.bar(hour_counts, x="hour", y="count", title="Trips by Hour of Day", labels={"hour":"Hour of day", "count":"Trips"})
    st.plotly_chart(fig2, use_container_width=True, key="time-hour-bar")
    st.markdown("#### What to look for\nPeaks during morning/evening commutes and late evening may require rebalancing drivers or surge pricing.")

    # heatmap day x hour
    if "day_of_week" in df.columns:
        heat = df.dropna(subset=["hour", "day_of_week"]).groupby(["day_of_week", "hour"]).size().reset_index(name="count")
        pivot = heat.pivot(index="day_of_week", columns="hour", values="count").reindex(index=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]).fillna(0)
        fig_heat = px.imshow(pivot, labels=dict(x="Hour", y="Day", color="Trips"), aspect="auto", title="Heatmap: Day of Week vs Hour")
        st.plotly_chart(fig_heat, use_container_width=True, key="time-weekday-hour-heatmap")
        st.markdown("#### Insight\nHeatmap is useful to spot weekday vs weekend differences and identify off-peak windows.")
else:
    st.warning("No parsed `hour` column available — check Date/Time parsing in the CSV.")

# --- Additional charts to reach six per page ---
st.markdown("---")

st.markdown("### Monthly trend & distribution")
if "month" in df.columns:
    monthly = df.dropna(subset=["month"]).groupby("month").size().reset_index(name="count")
    # sort months chronologically if possible
    try:
        monthly["_ts"] = pd.to_datetime(monthly["month"].astype(str) + "-01", errors="coerce")
        monthly = monthly.sort_values("_ts")
    except Exception:
        pass
    fig_month = px.line(monthly, x="month", y="count", title="Monthly ride counts")
    st.plotly_chart(fig_month, use_container_width=True, key="time-month-line")
    st.markdown("#### Note\nMonthly aggregation is useful to spot long-term trends and seasonality.")
else:
    st.info("Monthly data is not available in parsed form.")

st.markdown("---")

st.markdown("### Rides by weekday")
if "day_of_week" in df.columns:
    order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    dow_counts = df[~df["day_of_week"].isna()].groupby("day_of_week").size().reindex(order).reset_index(name="count")
    fig_dow = px.bar(dow_counts, x="day_of_week", y="count", title="Trips by day of week")
    st.plotly_chart(fig_dow, use_container_width=True, key="time-dow-bar")
    st.markdown("#### Why this matters\nWeekday/weekend differences help with driver scheduling and promotions.")
else:
    st.info("No day-of-week column available.")

st.markdown("---")

st.markdown("### Ride distance distribution")
if "Ride Distance" in df.columns:
    rd = df[~df["Ride Distance"].isna()]
    if len(rd) > 0:
        fig_hist = px.histogram(rd, x="Ride Distance", nbins=60, title="Ride Distance distribution")
        st.plotly_chart(fig_hist, use_container_width=True, key="time-distance-hist")
        st.markdown("#### Interpretation\nThis histogram helps identify common trip lengths and outliers (very long or very short trips).")
    else:
        st.info("No valid Ride Distance values to chart.")
else:
    st.info("No `Ride Distance` column available to show distribution.")
