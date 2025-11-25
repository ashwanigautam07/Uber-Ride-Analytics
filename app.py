import streamlit as st
import plotly.express as px
import pandas as pd

from src.utils import load_data


st.set_page_config(page_title="Uber NCR Rides — Dashboard", layout="wide", initial_sidebar_state="expanded")


@st.cache_data
def load(path):
    return load_data(path)


st.title("Uber NCR Rides — Multipage Dashboard")
st.markdown(
    "A clean, multi-page interactive dashboard built with Streamlit and Plotly. Use the side bar to navigate to other pages."
)

uploaded = st.sidebar.file_uploader("Upload your `ncr_ride_bookings.csv` (optional)", type=["csv"]) 
if uploaded is None:
    data_path = "ncr_ride_bookings.csv"
else:
    data_path = uploaded

df = load(data_path)

# Simple overview KPIs
col1, col2, col3, col4 = st.columns(4)
total_rides = len(df)
completed = df[ df["Booking Status"].str.lower() == "completed" ].shape[0] if "Booking Status" in df.columns else 0
cancelled = df[ df["Booking Status"].str.lower().str.contains("cancelled", na=False) ].shape[0]
incomplete = df[ df["Booking Status"].str.lower().str.contains("incomplete", na=False) ].shape[0]

col1.metric("Total rides (rows)", f"{total_rides:,}")
col2.metric("Completed rides", f"{completed:,}")
col3.metric("Cancelled", f"{cancelled:,}")
col4.metric("Incomplete", f"{incomplete:,}")

st.markdown("---")

# Booking status distribution
if "Booking Status" in df.columns:
    fig_status = px.pie(df, names="Booking Status", title="Booking Status distribution", hole=0.45)
    st.plotly_chart(fig_status, use_container_width=True, key="overview-status-pie")
    st.markdown(
        "#### What this tells us\nThe 'Booking Status' pie shows the split between completed, cancelled, incomplete and 'no driver found' rides. A large cancelled/incomplete share points to user/driver issues that need follow-up."
    )

st.markdown("---")

# Vehicle type distribution
if "Vehicle Type" in df.columns:
    vcounts = df["Vehicle Type"].value_counts().reset_index()
    vcounts.columns = ["Vehicle Type", "count"]
    fig_v = px.bar(vcounts, x="Vehicle Type", y="count", title="Trips by Vehicle Type", text_auto=True)
    fig_v.update_layout(xaxis_title=None, yaxis_title="Count")
    st.plotly_chart(fig_v, use_container_width=True, key="overview-vehicle-bar")
    st.markdown(
        "#### Why it matters\nKnowing vehicle mix helps capacity planning. For example if 'Go Mini' dominates, incentives for other categories might be needed to balance supply."
    )

st.markdown("---")

st.write("Built pages:")
st.write(
    "• Overview (this page) — KPIs, booking status, vehicle distribution\n• Time Analysis — daily & hourly trends (see sidebar)\n• Geography — top pickup and drop locations\n• Value & Ratings — price/distance relationships and ratings by vehicle type"
)

st.sidebar.markdown("---")
st.sidebar.info("This dashboard uses `ncr_ride_bookings.csv` in the workspace by default; you can upload another CSV to preview it instantly.")
