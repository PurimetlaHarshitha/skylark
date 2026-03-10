"""
csv_loader.py
Loads Deal_funnel_Data.csv and Work_Order_Tracker_Data.csv directly into
the standardized column schema expected by data_cleaning.py and bi_engine.py.
Column mapping:
  Deals:
    Deal Name          -> name
    Deal Status        -> deal_status
    Deal Stage         -> deal_stage
    Masked Deal value  -> expected_revenue
    Sector/service     -> sector
    Tentative Close Date -> close_date
    Closure Probability -> deal_probability
  Work Orders:
    Deal name masked   -> name
    Execution Status   -> status
    Amount in Rupees (Excl of GST) (Masked) -> actual_revenue
    Sector             -> sector
    WO Status (billed) -> billing_status
"""
import os
import pandas as pd
from typing import Tuple

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

DEALS_CSV = os.path.join(BASE_DIR, "Deal_funnel_Data.csv")
WO_CSV = os.path.join(BASE_DIR, "Work_Order_Tracker_Data.csv")


def _load_deals() -> pd.DataFrame:
    # Some rows inside the CSV are header repeats – filter them out after loading
    df = pd.read_csv(DEALS_CSV, skip_blank_lines=True)

    # Drop rows where 'Deal Name' cell contains the literal header text (embedded header rows)
    df = df[~df["Deal Name"].isin(["Deal Name", "Nezuko", "Bugs Bunny"])]
    df = df.dropna(how="all")

    # Rename to standardised schema
    df = df.rename(columns={
        "Deal Name": "name",
        "Deal Status": "deal_status",
        "Deal Stage": "deal_stage",
        "Masked Deal value": "expected_revenue",
        "Sector/service": "sector",
        "Tentative Close Date": "close_date",
        "Closure Probability": "deal_probability",
        "Owner code": "owner",
        "Client Code": "client_code",
    })

    # Add synthetic ID so data_cleaning dedup works
    df = df.reset_index(drop=True)
    df.insert(0, "id", df.index.astype(str))

    return df


def _load_work_orders() -> pd.DataFrame:
    # First row is empty, second row is the real header – handled by pandas with header=1
    df = pd.read_csv(WO_CSV, header=1, skip_blank_lines=True)
    df = df.dropna(how="all")

    # Rename to standardised schema
    df = df.rename(columns={
        "Deal name masked": "name",
        "Execution Status": "status",
        "Amount in Rupees (Excl of GST) (Masked)": "actual_revenue",
        "Sector": "sector",
        "WO Status (billed)": "billing_status",
        "BD/KAM Personnel code": "owner",
        "Customer Name Code": "client_code",
        "Nature of Work": "nature_of_work",
        "Date of PO/LOI": "po_date",
    })

    # Add synthetic ID
    df = df.reset_index(drop=True)
    df.insert(0, "id", df.index.astype(str))

    return df


def load_csv_data() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (deals_df, work_orders_df) as raw DataFrames ready for DataCleaner."""
    deals_df = _load_deals()
    wo_df = _load_work_orders()
    return deals_df, wo_df
