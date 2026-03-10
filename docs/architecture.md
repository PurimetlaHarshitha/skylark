# Architecture Document

## High-Level System Design

The Monday.com BI Agent relies on a modular, decoupled architecture consisting of independent microservice subsystems.

### Logical Components

1. **User Interface (Streamlit app.py)**
   - Responsible strictly for presentation. It manages session state (chat history) and renders markdown/JSON.
   - Makes HTTP POST requests to the FastAPI backend.

2. **API Layer (FastAPI api_server.py)**
   - Responsible for request routing, payload validation (via Pydantic), and orchestration flow.
   - Acts as the central controller: calling the data fetcher, the cleaner, the BI engine, and finally the LLM.

3. **Data Integration (monday_client.py)**
   - Houses the GraphQL queries for Monday.com.
   - Handles pagination logic to traverse all items in a board.
   - Converts raw nested JSON responses into flat Pandas DataFrames.

4. **Data Resilience Layer (data_cleaning.py)**
   - Pure pandas transformation. 
   - Handles deduplication, string standardization, type coercion (strings to floats/dates), and tracking data quality anomalies.

5. **Business Logic (bi_engine.py)**
   - Contains immutable, deterministic mathematical operations.
   - Computes total pipeline, revenue, stage distributions without any LLM halluncination risk.

6. **Natural Language Processor (llm_agent.py)**
   - Handles user intent parsing (figuring out what the user means).
   - Generates the final human-readable prose based on the hard numbers computed by the BI engine.

---

## Data Flow Diagram

```mermaid
graph TD
    User([Founder / User]) -->|Natural Language Query| UI[Streamlit UI]
    UI -->|HTTP POST| API[FastAPI Server]
    
    API -->|1. Fetch Raw Data| MC[Monday Client]
    MC -->|GraphQL Query| Monday[(Monday.com API)]
    Monday -->|Raw JSON| MC
    MC -->|Raw DataFrames| API
    
    API -->|2. Pass Raw DFs| DC[Data Cleaner]
    DC -->|Clean DFs + Warnings| API
    
    API -->|3. Pass Clean DFs| BE[BI Engine]
    BE -->|Computed BI Metrics| API
    
    API -->|4. Pass Query & Metrics| LLM[LLM Agent]
    LLM -->|OpenAI API Request| GPT[(OpenAI GPT-4o)]
    GPT -->|Natural Language Answer| LLM
    LLM -->|Formatted String| API
    
    API -->|5. Return Response| UI
    UI -->|Display Answer| User
```
