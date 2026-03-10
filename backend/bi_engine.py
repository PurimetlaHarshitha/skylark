import pandas as pd
import numpy as np
from typing import Dict, Any

class BIEngine:
    """
    Computes business intelligence metrics from cleaned Monday.com data.
    """
    def __init__(self, deals_df: pd.DataFrame, work_orders_df: pd.DataFrame):
        self.deals = deals_df
        self.work_orders = work_orders_df

    def get_total_pipeline_value(self) -> float:
        """Calculates total expected revenue across all active deals."""
        if self.deals.empty or "expected_revenue" not in self.deals.columns:
            return 0.0
        
        # Consider all deals not marked as 'Lost' as pipeline
        pipeline_deals = self.deals[self.deals["deal_stage"].str.lower() != "lost"]
        return float(pipeline_deals["expected_revenue"].sum())

    def get_sector_pipeline(self) -> Dict[str, float]:
        """Calculates expected revenue aggregated by sector."""
        if self.deals.empty or "expected_revenue" not in self.deals.columns or "sector" not in self.deals.columns:
            return {}
            
        pipeline_deals = self.deals[self.deals["deal_stage"].str.lower() != "lost"]
        # Group by sector and sum revenue
        sector_totals = pipeline_deals.groupby("sector")["expected_revenue"].sum()
        return sector_totals.to_dict()

    def get_revenue_by_sector(self) -> Dict[str, float]:
        """
        Assuming completed deals generate revenue.
        Alternatively, uses work order 'actual_revenue' if sector mapping is possible.
        For simplicity, computing won deals revenue here.
        """
        if self.deals.empty or "expected_revenue" not in self.deals.columns or "sector" not in self.deals.columns:
            return {}
            
        won_deals = self.deals[self.deals["deal_stage"].str.lower() == "won"]
        sector_revenue = won_deals.groupby("sector")["expected_revenue"].sum()
        return sector_revenue.to_dict()

    def get_deal_stage_distribution(self) -> Dict[str, int]:
        """Counts number of deals in each stage."""
        if self.deals.empty or "deal_stage" not in self.deals.columns:
            return {}
            
        return self.deals["deal_stage"].value_counts().to_dict()

    def get_work_orders_completed(self) -> int:
        """Counts total number of completed work orders."""
        if self.work_orders.empty or "status" not in self.work_orders.columns:
            return 0
            
        completed_wo = self.work_orders[self.work_orders["status"].str.lower() == "completed"]
        return len(completed_wo)

    def get_total_work_orders_revenue(self) -> float:
        """Sums actual revenue from completed work orders."""
        if self.work_orders.empty or "actual_revenue" not in self.work_orders.columns or "status" not in self.work_orders.columns:
            return 0.0
            
        completed_wo = self.work_orders[self.work_orders["status"].str.lower() == "completed"]
        return float(completed_wo["actual_revenue"].sum())

    def get_quarterly_growth(self) -> str:
        """
        Stub calculation for quarterly growth based on close dates.
        In a real scenario, this would group deals by quarter and calculate percentage change.
        """
        if self.deals.empty or "close_date" not in self.deals.columns or "expected_revenue" not in self.deals.columns:
            return "Insufficient data to calculate quarterly growth."
            
        won_deals = self.deals[self.deals["deal_stage"].str.lower() == "won"].copy()
        if won_deals.empty:
            return "0% (No won deals)"
            
        # Group by quarter using pandas built-in period conversion
        try:
            won_deals["quarter"] = won_deals["close_date"].dt.to_period("Q")
            quarterly_revenue = won_deals.groupby("quarter")["expected_revenue"].sum().sort_index()
            
            if len(quarterly_revenue) < 2:
                return "Insufficient historical quarters (need at least 2)."
                
            q_prev = quarterly_revenue.iloc[-2]
            q_curr = quarterly_revenue.iloc[-1]
            
            if q_prev == 0:
                growth = 100.0 if q_curr > 0 else 0.0
            else:
                growth = ((q_curr - q_prev) / q_prev) * 100
                
            return f"{growth:.1f}%"
        except Exception:
            return "Error calculating growth from dates."

    def get_average_deal_value(self) -> float:
        """Calculates the average expected revenue per deal."""
        if self.deals.empty or "expected_revenue" not in self.deals.columns:
            return 0.0
            
        # Optional: Exclude lost deals or 0 revenue ones? Including all for simple average
        return float(self.deals["expected_revenue"].mean())

    def generate_all_metrics(self) -> Dict[str, Any]:
        """Generates a complete dictionary of all calculated metrics."""
        return {
            "total_pipeline_value": self.get_total_pipeline_value(),
            "sector_pipeline": self.get_sector_pipeline(),
            "revenue_by_sector_won": self.get_revenue_by_sector(),
            "deal_stage_distribution": self.get_deal_stage_distribution(),
            "work_orders_completed": self.get_work_orders_completed(),
            "total_work_orders_revenue": self.get_total_work_orders_revenue(),
            "average_deal_value": self.get_average_deal_value(),
            "quarterly_growth": self.get_quarterly_growth()
        }

# Quick testing
if __name__ == "__main__":
    deals_data = pd.DataFrame({
        "sector": ["Energy", "Technology", "Finance", "Energy"],
        "expected_revenue": [10000.0, 5000.0, 0.0, 15000.5],
        "deal_stage": ["Qualified", "Won", "Unknown", "Lost"],
        "close_date": pd.to_datetime(["2024-01-15", "2024-04-10", None, None])
    })
    
    wo_data = pd.DataFrame({
        "status": ["Completed", "In Progress", "Completed"],
        "actual_revenue": [5000.0, 2000.0, 3000.0]
    })
    
    engine = BIEngine(deals_data, wo_data)
    print("Metrics Dictionary:")
    import json
    print(json.dumps(engine.generate_all_metrics(), indent=2))
