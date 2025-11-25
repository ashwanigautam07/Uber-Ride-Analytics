import streamlit as st
import plotly.express as px

from src.utils import load_data

st.set_page_config(page_title="Value & Ratings", layout="wide")

@st.cache_data
def load(path=None):
    return load_data(path)

st.title("Booking Value, Distance & Ratings")

uploaded = st.sidebar.file_uploader("Upload CSV (optional)", type=["csv"]) 
data_path = uploaded if uploaded is not None else "ncr_ride_bookings.csv"
df = load(data_path)

if "Booking Value" in df.columns and "Ride Distance" in df.columns:
    st.subheader("Price vs Distance")
    sub = df.dropna(subset=["Booking Value", "Ride Distance"]).query("`Booking Value`>0 and `Ride Distance`>=0")
    # Show only a sample when the dataset is large
    sample = sub.sample(min(5000, len(sub)), random_state=42) if len(sub) > 5000 else sub
    fig = px.scatter(sample, x="Ride Distance", y="Booking Value", color="Vehicle Type" if "Vehicle Type" in df.columns else None, title="Booking Value vs Ride Distance (sample)", trendline='ols', opacity=0.7)
    st.plotly_chart(fig, use_container_width=True, key="value-distance-scatter")
    st.markdown("#### Explanation\nScatter shows how price grows (or not) with distance. Outliers might be long out-of-zone trips or special services (Premier / XL).")
else:
    st.warning("`Booking Value` and/or `Ride Distance` columns are missing or not numeric.")

st.markdown("---")

if "Customer Rating" in df.columns:
    st.subheader("Ratings by Vehicle Type")
    box_data = df.dropna(subset=["Customer Rating"]) if "Vehicle Type" in df.columns else df[~df["Customer Rating"].isna()].assign(**{"Vehicle Type":"All"})
    fig2 = px.box(box_data, x="Vehicle Type", y="Customer Rating", points="outliers", title="Customer Ratings by Vehicle Type")
    st.plotly_chart(fig2, use_container_width=True, key="ratings-by-vehicle")
    st.markdown("#### Why it helps\nBoxplots show median and dispersion of ratings per vehicle class — useful for quality monitoring by category.")
else:
    st.info("Customer Rating column not found — can't show rating distributions.")

st.markdown("---")

if "Payment Method" in df.columns:
    st.subheader("Payment Methods")
    pm = df["Payment Method"].value_counts().reset_index()
    pm.columns = ["Payment Method", "count"]
    fig3 = px.pie(pm, names="Payment Method", values="count", title="Payment Method Distribution")
    st.plotly_chart(fig3, use_container_width=True, key="payment-method-pie")
    st.markdown("#### Takeaway\nUnderstanding payment method preferences guides promotions and reduction of friction in checkout.")

st.markdown("---")

# Additional charts to reach six charts on page
st.markdown("### Booking value distribution")
if "Booking Value" in df.columns:
    bv = df[~df["Booking Value"].isna()]
    if len(bv) > 0:
        fig_val_hist = px.histogram(bv, x="Booking Value", nbins=60, title="Booking Value distribution (sample) ")
        st.plotly_chart(fig_val_hist, use_container_width=True, key="value-histogram")
        st.markdown("#### Interpretation\nDetect common pricing bands and expensive outliers which may represent premium services or billing issues.")
    else:
        st.info("No booking value data to show.")
else:
    st.info("No `Booking Value` column available.")

st.markdown("---")

st.markdown("### Numeric correlations")
num_cols = [c for c in ["Booking Value", "Ride Distance", "Avg VTAT", "Avg CTAT", "Driver Ratings", "Customer Rating"] if c in df.columns]
if len(num_cols) >= 2:
    corr = df[num_cols].dropna().corr()
    if corr.size:
        fig_corr = px.imshow(corr, text_auto=True, title="Correlation matrix (numeric columns)")
        st.plotly_chart(fig_corr, use_container_width=True, key="value-corr-heatmap")
        st.markdown("#### Usage\nLook for strong positive/negative relationships — e.g., duration/distance vs price or ratings correlations.")
    else:
        st.info("Not enough numeric data to compute correlations.")
else:
    st.info("Not enough numeric columns present to compute correlation matrix.")

st.markdown("---")

st.markdown("### Avg Booking Value by Vehicle Type")
if "Vehicle Type" in df.columns and "Booking Value" in df.columns:
    avg_val = df.dropna(subset=["Vehicle Type", "Booking Value"]).groupby("Vehicle Type")["Booking Value"].mean().reset_index()
    if len(avg_val) > 0:
        avg_val = avg_val.sort_values("Booking Value", ascending=False)
        fig_avg = px.bar(avg_val, x="Vehicle Type", y="Booking Value", title="Average Booking Value by Vehicle Type", text_auto=".2f")
        st.plotly_chart(fig_avg, use_container_width=True, key="value-avg-by-vehicle")
        st.markdown("#### Insight\nShows how average price differs by vehicle class — useful for targeting pricing strategies.")
    else:
        st.info("No booking value data grouped by vehicle type available.")
else:
    st.info("Vehicle Type or Booking Value missing — can't compute averages by vehicle type.")
