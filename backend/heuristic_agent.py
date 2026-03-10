import json
import re
from typing import Dict, Any, List

class HeuristicAgent:
    """
    A rule-based agent that replaces the OpenAI LLM.
    It uses keyword matching to understand user queries and formats determinisitic responses.
    """
    def __init__(self):
        self.configured = True # Always ready

    def is_configured(self) -> bool:
        return self.configured

    def parse_query(self, user_query: str) -> Dict[str, Any]:
        """
        Uses keyword matching to determine the intent instead of an LLM.
        """
        query_lower = user_query.lower()
        
        intent_info = {
            "intent": "Unknown",
            "metrics_needed": [],
            "needs_clarification": False,
            "clarifying_question": ""
        }
        
        if "pipeline" in query_lower:
            intent_info["intent"] = "Fetch Pipeline"
            intent_info["metrics_needed"].append("total_pipeline_value")
            if "sector" in query_lower:
                intent_info["metrics_needed"].append("sector_pipeline")
                
        if "revenue" in query_lower or "deal value" in query_lower or "average" in query_lower:
            intent_info["intent"] = "Fetch Revenue Details"
            if "completed" in query_lower or "work order" in query_lower:
                intent_info["metrics_needed"].append("total_work_orders_revenue")
                intent_info["metrics_needed"].append("work_orders_completed")
            if "sector" in query_lower:
                intent_info["metrics_needed"].append("revenue_by_sector_won")
            if "average" in query_lower:
                intent_info["metrics_needed"].append("average_deal_value")
                
        if "stage" in query_lower or "distribution" in query_lower or "close" in query_lower:
            intent_info["intent"] = "Fetch Deal Flow"
            intent_info["metrics_needed"].append("deal_stage_distribution")
            
        if "growth" in query_lower or "quarter" in query_lower:
            intent_info["intent"] = "Fetch Growth"
            intent_info["metrics_needed"].append("quarterly_growth")
            
        if not intent_info["metrics_needed"]:
            intent_info["needs_clarification"] = True
            intent_info["clarifying_question"] = "I didn't quite catch which metric you need. Could you ask about pipeline, revenue, deal stages, or quarterly growth?"
            
        return intent_info

    def generate_response(self, user_query: str, bi_data: Dict[str, Any], warnings: List[str]) -> str:
        """
        Creates a formatted response string depending on the parsed intent.
        """
        intent_info = self.parse_query(user_query)
        
        if intent_info["needs_clarification"]:
            return intent_info["clarifying_question"]
            
        lines = ["Here are the insights you requested:\n"]
        
        # Format based on what was matched
        needed = intent_info["metrics_needed"]
        
        if "total_pipeline_value" in needed:
            val = bi_data.get('total_pipeline_value', 0)
            lines.append(f"- **Total Pipeline Value**: ${val:,.2f}")
            
        if "sector_pipeline" in needed:
            lines.append("- **Sector Pipeline**: " + ", ".join([f"{k}: ${v:,.2f}" for k, v in bi_data.get('sector_pipeline', {}).items()]))
            
        if "total_work_orders_revenue" in needed:
            val = bi_data.get('total_work_orders_revenue', 0)
            lines.append(f"- **Total Work Orders Revenue**: ${val:,.2f}")
            
        if "work_orders_completed" in needed:
            lines.append(f"- **Work Orders Completed**: {bi_data.get('work_orders_completed', 0)}")
            
        if "average_deal_value" in needed:
            val = bi_data.get('average_deal_value', 0)
            lines.append(f"- **Average Deal Value**: ${val:,.2f}")
            
        if "deal_stage_distribution" in needed:
            lines.append("- **Deal Stage Distribution**: " + ", ".join([f"{k} ({v})" for k, v in bi_data.get('deal_stage_distribution', {}).items()]))
            
        if "quarterly_growth" in needed:
            lines.append(f"- **Quarterly Growth**: {bi_data.get('quarterly_growth', 'N/A')}")
            
        response = "\n".join(lines)
        
        if warnings:
            response += "\n\n**Note on Data Quality:**\n" + "\n".join([f"- {w}" for w in warnings])
            
        return response

    def generate_leadership_report(self, all_bi_data: Dict[str, Any], warnings: List[str]) -> str:
        """
        Generates the standard weekly leadership update template.
        """
        total_pipe = all_bi_data.get('total_pipeline_value', 0)
        avg_deal = all_bi_data.get('average_deal_value', 0)
        wo_rev = all_bi_data.get('total_work_orders_revenue', 0)
        wo_comp = all_bi_data.get('work_orders_completed', 0)
        growth = all_bi_data.get('quarterly_growth', 'N/A')
        
        stages = all_bi_data.get('deal_stage_distribution', {})
        stages_str = ", ".join([f"**{k}**: {v}" for k, v in stages.items()])
        
        sectors_pipe = all_bi_data.get('sector_pipeline', {})
        top_sectors = sorted(sectors_pipe.items(), key=lambda x: x[1], reverse=True)[:3]
        top_sectors_str = "\n".join([f"- **{k}**: ${v:,.2f}" for k, v in top_sectors]) if top_sectors else "No sector data available."
        
        warnings_str = "\n".join([f"- {w}" for w in warnings]) if warnings else "- All core tracking fields look healthy."

        report = f"""# Weekly Leadership Update

## 📊 Pipeline Summary
- Our total active pipeline currently sits at **${total_pipe:,.2f}**.
- The average expected value per deal is **${avg_deal:,.2f}**.
- Breakdown by stage: {stages_str}.

## 💰 Revenue & Performance
- We have completed **{wo_comp}** work orders.
- Total realized revenue from completed work orders is **${wo_rev:,.2f}**.
- Quarter over quarter growth trend: **{growth}**.

## 🏭 Top Sectors (By Pipeline)
{top_sectors_str}

## ⚠️ Data Quality Notes
{warnings_str}
"""
        return report
