import streamlit as st
import plotly.express as px
import pandas as pd

from src.utils import load_data

st.set_page_config(page_title="Geography", layout="wide")

@st.cache_data
def load(path=None):
    return load_data(path)

st.title("Geography — Pickup & Drop Location Analysis")

uploaded = st.sidebar.file_uploader("Upload CSV (optional)", type=["csv"]) 
data_path = uploaded if uploaded is not None else "ncr_ride_bookings.csv"
df = load(data_path)

st.markdown("This dataset contains textual location names (pickup & drop). Coordinates are not included, so we show counts and ranks for hotspots instead of a map.")

if "Pickup Location" in df.columns:
    st.subheader("Top pickup locations")
    try:
        # Use a stable, explicit path to build the counts table
        top_pick = (
            df["Pickup Location"].value_counts().nlargest(15)
            .rename_axis("Pickup Location")
            .reset_index(name="count")
        )

        fig_pick = px.bar(top_pick, x="count", y="Pickup Location", orientation="h", title="Top 15 Pickup Locations", text_auto=True)
        st.plotly_chart(fig_pick, use_container_width=True, key="geo-top-pickups")
        st.markdown("#### Observations\nHigh concentration at a small number of pickup locations indicates hubs. Consider driver allocation strategies for these hotspots.")
    except Exception as e:
        # Catch and show the error (friendly), and include some debugging hints
        st.error(f"Could not render Top pickup locations chart: {e}")
        st.debug = True
        try:
            st.write("`df['Pickup Location'].head()` =>", df["Pickup Location"].head().tolist())
            st.write("`df['Pickup Location'].dtype` =>", df["Pickup Location"].dtype)
        except Exception:
            pass
    # (handled above)

st.markdown("---")

if "Drop Location" in df.columns:
    st.subheader("Top drop locations")
    try:
        top_drop = (
            df["Drop Location"].value_counts().nlargest(15)
            .rename_axis("Drop Location")
            .reset_index(name="count")
        )

        fig_drop = px.bar(top_drop, x="count", y="Drop Location", orientation="h", title="Top 15 Drop Locations", text_auto=True)
        st.plotly_chart(fig_drop, use_container_width=True, key="geo-top-drops")
        st.markdown("#### Observations\nCompare pickup and drop hotspots to understand directional flows and potential bottlenecks during peak times.")
    except Exception as e:
        st.error(f"Could not render Top drop locations chart: {e}")
        try:
            st.write("`df['Drop Location'].head()` =>", df["Drop Location"].head().tolist())
            st.write("`df['Drop Location'].dtype` =>", df["Drop Location"].dtype)
        except Exception:
            pass
    # (handled above)

# Additional charts to reach 6 charts on the geography page
st.markdown("---")

# 3) Top pickup->drop flows (frequent origin-destination pairs)
if "Pickup Location" in df.columns and "Drop Location" in df.columns:
    flows = (
        df.dropna(subset=["Pickup Location", "Drop Location"]).groupby(["Pickup Location", "Drop Location"]).size().reset_index(name="count")
    )
    if len(flows) > 0:
        top_flows = flows.sort_values("count", ascending=False).head(15)
        top_flows["flow"] = top_flows["Pickup Location"] + " → " + top_flows["Drop Location"]
        fig_flows = px.bar(top_flows, x="count", y="flow", orientation="h", title="Top 15 Pickup → Drop flows", text_auto=True)
        st.plotly_chart(fig_flows, use_container_width=True, key="geo-top-flows")
        st.markdown("#### Actionable insight\nThese top O-D flows help identify fixed corridors and potential transfer or pooling opportunities.")
    else:
        st.info("No origin-destination flows available to show.")
else:
    st.info("Cannot compute flows: missing Pickup Location or Drop Location columns.")

st.markdown("---")

# 4) Sunburst: top pickup locations by vehicle type
if "Pickup Location" in df.columns and "Vehicle Type" in df.columns:
    top_pick_names = df["Pickup Location"].value_counts().head(10).index.tolist()
    subset = df[df["Pickup Location"].isin(top_pick_names) & df["Vehicle Type"].notna()]
    if len(subset) > 0:
        sun = subset.groupby(["Pickup Location", "Vehicle Type"]).size().reset_index(name="count")
        fig_sun = px.sunburst(sun, path=["Pickup Location", "Vehicle Type"], values="count", title="Top 10 Pickups — vehicle mix")
        st.plotly_chart(fig_sun, use_container_width=True, key="geo-sunburst-pickup-vehicle")
        st.markdown("#### Interpretation\nShows vehicle mix across top pickup hotspots so you can see which services dominate at each location.")
    else:
        st.info("Not enough data for pickup→vehicle sunburst.")
else:
    st.info("Cannot build pickup→vehicle chart (missing columns).")

st.markdown("---")

# 5) Pickup vs Drop counts scatter (per location)
if "Pickup Location" in df.columns or "Drop Location" in df.columns:
    pcounts = df["Pickup Location"].value_counts().rename_axis("location").reset_index(name="pickups") if "Pickup Location" in df.columns else pd.DataFrame()
    dcounts = df["Drop Location"].value_counts().rename_axis("location").reset_index(name="drops") if "Drop Location" in df.columns else pd.DataFrame()
    counts = pd.merge(pcounts, dcounts, how="outer", on="location").fillna(0)
    if len(counts) > 0:
        # focus on top 30 locations by total activity
        counts["total"] = counts["pickups"] + counts["drops"]
        top_counts = counts.sort_values("total", ascending=False).head(30)
        fig_sc = px.scatter(top_counts, x="pickups", y="drops", text="location", size="total", title="Pickup vs Drop counts (top locations)")
        st.plotly_chart(fig_sc, use_container_width=True, key="geo-pickup-vs-drop-scatter")
        st.markdown("#### Compare pickups vs drops\nPoints farther from the diagonal highlight locations that are primarily origins or primarily destinations.")
    else:
        st.info("Not enough pickup/drop counts to show a scatter.")

st.markdown("---")

# 6) Booking status distribution among top pickup locations (stacked)
if "Booking Status" in df.columns and "Pickup Location" in df.columns:
    top_pick_names2 = df["Pickup Location"].value_counts().head(10).index.tolist()
    status_counts = df[df["Pickup Location"].isin(top_pick_names2)].groupby(["Pickup Location", "Booking Status"]).size().reset_index(name="count")
    if len(status_counts) > 0:
        fig_status_loc = px.bar(status_counts, x="Pickup Location", y="count", color="Booking Status", title="Booking Status by top Pickup Location", barmode="stack")
        st.plotly_chart(fig_status_loc, use_container_width=True, key="geo-status-by-pickup")
        st.markdown("#### Why this helps\nSpot which pickup hubs have higher cancellation/incompletion rates and prioritize interventions.")
    else:
        st.info("No booking status data available by pickup location.")
else:
    st.info("Cannot show booking status by pickup location (missing columns).")

st.markdown("---")

st.info("If you want a map view in a future iteration, we can geocode the top N locations to coordinates and show a Plotly scatter_mapbox map — this requires external geocoding or a column with lat/long.")
