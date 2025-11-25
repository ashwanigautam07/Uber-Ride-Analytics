import pandas as pd


def load_data(path=None, sample_rows=200000):
    """Load and preprocess the Uber dataset.

    If path is None or a file-like object is provided, pandas will handle it.
    The function parses dates, creates convenience columns and cleans up quoted ids.
    """
    df = pd.read_csv(path, nrows=sample_rows)

    # Clean up IDs (there are extra quotes in the CSV)
    if "Booking ID" in df.columns:
        df["Booking ID"] = df["Booking ID"].astype(str).str.replace('"', '', regex=False)
    if "Customer ID" in df.columns:
        df["Customer ID"] = df["Customer ID"].astype(str).str.replace('"', '', regex=False)

    # Combine Date and Time to a single datetime column if possible
    if "Date" in df.columns and "Time" in df.columns:
        try:
            df["datetime"] = pd.to_datetime(df["Date"].astype(str).str.strip() + " " + df["Time"].astype(str).str.strip(), errors="coerce")
        except Exception:
            df["datetime"] = pd.NaT
    else:
        df["datetime"] = pd.NaT

    # Make some useful derived columns
    if not df["datetime"].isna().all():
        df["date"] = df["datetime"].dt.date
        df["month"] = df["datetime"].dt.to_period("M").astype(str)
        df["hour"] = df["datetime"].dt.hour
        df["day_of_week"] = df["datetime"].dt.day_name()
    else:
        df["date"] = pd.NaT
        df["month"] = pd.NA
        df["hour"] = pd.NA
        df["day_of_week"] = pd.NA

    # Numeric conversions
    for col in ["Booking Value", "Ride Distance", "Avg VTAT", "Avg CTAT"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Normalize textual columns
    if "Booking Status" in df.columns:
        df["Booking Status"] = df["Booking Status"].astype(str).str.strip()
    if "Vehicle Type" in df.columns:
        df["Vehicle Type"] = df["Vehicle Type"].astype(str).str.strip()

    return df
