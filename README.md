# Uber NCR Rides — Streamlit Multipage Dashboard

This repository contains a multipage Streamlit dashboard built with Plotly for the `ncr_ride_bookings.csv` dataset.

## Features
- Overview — KPIs, booking status distribution and vehicle type counts
- Time Analysis — daily trends, hour-of-day distribution, weekday/hour heatmap
- Geography — top pickup and drop locations (textual hotspots)
- Booking Value & Ratings — scatter plots (value vs distance), rating distributions, payment method split

Every chart includes a short explanation under it.

## Quick start (Windows, cmd.exe)
1. Create a Python environment (recommended):

```powershell
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```cmd
pip install -r requirements.txt
```

3. Run Streamlit:

```cmd
streamlit run app.py
```

4. The app will open in your browser — if the default `ncr_ride_bookings.csv` is present in the project root it will load automatically. You can also upload a CSV from the sidebar.

## Notes & next steps
- The dataset contains textual locations (Pickup/Drop). If you want a map-based view we can geocode the most frequent locations to coordinates and add a map visualization.
- Performance: the code samples large scatter charts using a 5k sample to keep the UI responsive for big files. We can add filters for live slicing on demand.

- Streamlit note: Chart elements now include explicit unique `key` values to prevent "StreamlitDuplicateElementId" errors when the app renders multiple charts.

If you'd like I can extend this with live filters, geocoding, or additional pages (Cancellations deep-dive, Customer or Driver cohorts). 
