import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

from backend.csv_loader import load_csv_data
from backend.data_cleaning import DataCleaner
from backend.bi_engine import BIEngine
from backend.heuristic_agent import HeuristicAgent

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', '.env'))

app = FastAPI(
    title="Skylark Drones BI Agent API",
    description="API answering founder-level queries against Deals and Work Orders CSVs."
)

heuristic_agent = HeuristicAgent()
data_cleaner = DataCleaner()

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    response: str
    insights: dict
    warnings: list

@app.post("/api/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    try:
        # 1. Load & clean data from CSVs
        raw_deals, raw_wo = load_csv_data()
        clean_deals, deals_warnings = data_cleaner.clean_deals_data(raw_deals)
        clean_wo, wo_warnings = data_cleaner.clean_work_orders_data(raw_wo)
        all_warnings = deals_warnings + wo_warnings

        # 2. Compute all BI metrics
        bi_engine = BIEngine(clean_deals, clean_wo)
        all_metrics = bi_engine.generate_all_metrics()

        # 3. Leadership update shortcut
        if request.query.lower().strip() in ["prepare leadership update", "leadership update"]:
            report = heuristic_agent.generate_leadership_report(all_metrics, all_warnings)
            return QueryResponse(response=report, insights=all_metrics, warnings=all_warnings)

        # 4. Parse intent
        intent_info = heuristic_agent.parse_query(request.query)

        if intent_info.get("needs_clarification"):
            clarification = intent_info.get("clarifying_question",
                "Could you clarify what you're looking for? e.g. pipeline by sector, revenue, deal stages, etc.")
            return QueryResponse(response=clarification, insights={}, warnings=all_warnings)

        # 5. Generate response
        final_answer = heuristic_agent.generate_response(request.query, all_metrics, all_warnings)
        return QueryResponse(response=final_answer, insights=all_metrics, warnings=all_warnings)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "data_source": "CSV files", "agent": "HeuristicAgent"}
