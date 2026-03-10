import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any
import logging

# Configure basic logging for data quality warnings
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class DataCleaner:
    def __init__(self):
        # Known sector mappings for normalization
        self.sector_mappings = {
            "energy": "Energy",
            "tech": "Technology",
            "technology": "Technology",
            "health": "Healthcare",
            "healthcare": "Healthcare",
            "finance": "Finance",
            "retail": "Retail",
            "manufacturing": "Manufacturing",
            "renewables": "Renewables",
            "mining": "Mining",
            "railways": "Railways",
            "powerline": "Powerline",
            "construction": "Construction",
            "dsp": "DSP",
            "tender": "Tender",
            "others": "Others",
            "aviation": "Aviation",
        }

    def clean_deals_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Cleans and normalizes the Deals board data.
        Returns the cleaned DataFrame and a list of warning messages.
        """
        warnings = []
        if df.empty:
            return df, ["Deals dataframe is empty."]

        df_cleaned = df.copy()

        # Deduplicate based on ID
        initial_len = len(df_cleaned)
        df_cleaned = df_cleaned.drop_duplicates(subset=["id"], keep="first")
        if len(df_cleaned) < initial_len:
            warnings.append(f"Removed {initial_len - len(df_cleaned)} duplicate deal records.")

        # 1. Normalize Sector Names
        if "sector" in df_cleaned.columns:
            df_cleaned["sector"] = df_cleaned["sector"].fillna("Unknown").astype(str)
            df_cleaned["sector"] = df_cleaned["sector"].str.strip().str.lower()
            df_cleaned["sector"] = df_cleaned["sector"].replace(self.sector_mappings)
            df_cleaned["sector"] = df_cleaned["sector"].apply(lambda x: x.title() if x not in self.sector_mappings.values() else x)
            
            missing_sectors = (df_cleaned["sector"] == "Unknown").sum()
            if missing_sectors > 0:
                warnings.append(f"{missing_sectors} deals have missing/unknown sectors.")

        # 2. Normalize Currency (Expected Revenue)
        if "expected_revenue" in df_cleaned.columns:
            # Handle string currencies like "$10,000" or empty strings
            df_cleaned["expected_revenue"] = df_cleaned["expected_revenue"].replace(r'[\$,]', '', regex=True)
            df_cleaned["expected_revenue"] = pd.to_numeric(df_cleaned["expected_revenue"], errors='coerce')
            
            missing_rev = df_cleaned["expected_revenue"].isna().sum()
            if missing_rev > 0:
                warnings.append(f"{missing_rev} deals have invalid or missing expected revenue.")
                df_cleaned["expected_revenue"] = df_cleaned["expected_revenue"].fillna(0)

        # 3. Normalize Deal Stage — handle CSV's top-level Deal Status ('Won', 'Dead', 'Open')
        if "deal_status" in df_cleaned.columns:
            df_cleaned["deal_status"] = df_cleaned["deal_status"].fillna("Unknown").astype(str).str.strip()

        if "deal_stage" in df_cleaned.columns:
            df_cleaned["deal_stage"] = df_cleaned["deal_stage"].fillna("Unknown").astype(str).str.strip()
            # If top-level status says Won, override deal_stage to 'Won'
            if "deal_status" in df_cleaned.columns:
                df_cleaned.loc[df_cleaned["deal_status"] == "Won", "deal_stage"] = "Won"
                df_cleaned.loc[df_cleaned["deal_status"] == "Dead", "deal_stage"] = "Lost"

        # 4. Standardize Dates
        if "close_date" in df_cleaned.columns:
            df_cleaned["close_date"] = pd.to_datetime(df_cleaned["close_date"], errors='coerce')
            missing_dates = df_cleaned["close_date"].isna().sum()
            if missing_dates > 0:
                warnings.append(f"{missing_dates} deals have invalid close dates.")

        return df_cleaned, warnings

    def clean_work_orders_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Cleans and normalizes the Work Orders board data.
        Returns the cleaned DataFrame and a list of warning messages.
        """
        warnings = []
        if df.empty:
            return df, ["Work Orders dataframe is empty."]

        df_cleaned = df.copy()

        # Deduplicate based on ID
        initial_len = len(df_cleaned)
        df_cleaned = df_cleaned.drop_duplicates(subset=["id"], keep="first")
        if len(df_cleaned) < initial_len:
            warnings.append(f"Removed {initial_len - len(df_cleaned)} duplicate work order records.")

        # 1. Normalize Status Fields
        if "status" in df_cleaned.columns:
            df_cleaned["status"] = df_cleaned["status"].fillna("Unknown").astype(str).str.title()
            
            # Map common variations to standard states
            status_map = {
                "Done": "Completed", 
                "Finished": "Completed",
                "Wip": "In Progress",
                "Working On It": "In Progress",
                "Stuck": "Blocked"
            }
            df_cleaned["status"] = df_cleaned["status"].replace(status_map)

        # 2. Normalize Current Value / Revenue
        if "actual_revenue" in df_cleaned.columns:
            df_cleaned["actual_revenue"] = df_cleaned["actual_revenue"].replace(r'[\$,]', '', regex=True)
            df_cleaned["actual_revenue"] = pd.to_numeric(df_cleaned["actual_revenue"], errors='coerce')
            
            missing_rev = df_cleaned["actual_revenue"].isna().sum()
            if missing_rev > 0:
                warnings.append(f"{missing_rev} work orders have missing actual revenue. Results may be slightly underestimated.")
                df_cleaned["actual_revenue"] = df_cleaned["actual_revenue"].fillna(0)
                
        # 3. Standardize Dates
        if "completion_date" in df_cleaned.columns:
            df_cleaned["completion_date"] = pd.to_datetime(df_cleaned["completion_date"], errors='coerce')

        return df_cleaned, warnings

    def fetch_and_prepare_all_data(self, monday_client, deals_board_id: str, work_orders_board_id: str) -> Dict[str, Any]:
        """
        Fetches data from Monday.com and applies cleaning.
        Returns a dictionary containing DataFrames and data quality warnings.
        """
        results = {
            "deals": pd.DataFrame(),
            "work_orders": pd.DataFrame(),
            "warnings": []
        }
        
        try:
            # Fetch raw data
            raw_deals = monday_client.get_board_data_as_df(deals_board_id)
            raw_work_orders = monday_client.get_board_data_as_df(work_orders_board_id)
            
            # Clean data
            clean_deals, deals_warnings = self.clean_deals_data(raw_deals)
            clean_wo, wo_warnings = self.clean_work_orders_data(raw_work_orders)
            
            results["deals"] = clean_deals
            results["work_orders"] = clean_wo
            results["warnings"].extend(deals_warnings)
            results["warnings"].extend(wo_warnings)
            
            for warning in results["warnings"]:
                logger.warning(warning)
                
        except Exception as e:
            error_msg = f"Failed to fetch or prepare data: {str(e)}"
            logger.error(error_msg)
            results["warnings"].append(error_msg)
            
        return results

# Quick test structure
if __name__ == "__main__":
    # Provides a basic mocked test to ensure pandas syntax works
    cleaner = DataCleaner()
    
    mock_deals = pd.DataFrame({
        "id": ["1", "2", "2", "3", "4"],
        "name": ["Deal 1", "Deal 2", "Deal 2", "Deal 3", "Deal 4"],
        "sector": [" ENERGY ", "tech", None, "Finance", "UNKNOWN"],
        "expected_revenue": ["$10,000", "5000", None, "invalid", "15000.50"],
        "deal_stage": ["Qualified", "Won", "Won", None, "Lost"],
        "close_date": ["2024-01-15", "03/10/2024", "03/10/2024", "Invalid Date", None]
    })
    
    cleaned_df, warnings = cleaner.clean_deals_data(mock_deals)
    print("Cleaned Deals Data:")
    print(cleaned_df.head())
    print("\nWarnings:")
    for w in warnings:
        print(f"- {w}")
