# Decision Log

## Key Assumptions
1. **Board Structure**: The prototype assumes specific board structures (i.e. 'expected_revenue', 'sector', 'deal_stage' for Deals; 'status', 'actual_revenue' for Work Orders). While dynamic column discovery could be built, hard-coding the expected BI metric mappings ensures reliable analysis for this assignment.
2. **Environment Variable Security**: Given this is a prototype, API keys are kept in `.env` files. In a true production environment, they should be managed via Secrets Manager or Vault.
3. **Data Completeness**: If core identifiers (like Deal ID) are missing, we consider the row too corrupt to parse and prioritize deduplication.

## Tech Stack Choice
- **Backend (FastAPI)**: Lightweight, extremely fast, auto-generates documentation (Swagger UI), and provides asynchronous endpoint support which is critical when waiting on LLMs.
- **Frontend (Streamlit)**: Rapid prototyping for data tools. It offers native chat components (`st.chat_message`, `st.chat_input`) which drastically reduces development time compared to configuring a React application from scratch for a prototype.
- **Data (Pandas)**: Industry standard for tabular data manipulation. It handles missing values gracefully (`fillna`, `isna`) and allows fast grouped aggregations required for BI metrics.
- **AI (OpenAI GPT-4o)**: Selected for its superior reasoning capabilities. Complex queries referencing cross-board relationships ("Compare Deals to Work Orders") require high contextual understanding. 

## Handling Messy Data (Resilience)
Data quality is paramount in BI. The `DataCleaner` module was explicitly built as an isolation layer between the external Monday.com API and the internal BI computations.
- **Normalization**: Sectors like "tech" and "ENERGY" are standardized mapping dictionaries to unify categories (e.g. all resolve to "Technology" or "Energy").
- **Financial Cleaning**: Currencies are stripped of symbols (`$10,000` -> `10000.0`) and safely coerced to numeric types.
- **Data Quality Warnings**: Instead of silently dropping rows with missing expected revenues, the system replaces them with `0`, logs a warning string, and tracks these warnings to pass them back to the user/LLM. This ensures founders know *when* their metrics might be underrepresented.

## Interpretation of Leadership Updates
The command "Prepare leadership update" was implemented as a direct instruction to the AI Agent. To ensure high quality, a separate system prompt was dedicated specifically to this command. Instead of just answering a question, the LLM acts as a "Chief of Staff," formatting the entire BI metric payload into structured markdown covering: 
- Pipeline Summary
- Revenue & Performance 
- Top Sectors
- Important Data Quality Notes.

## Tradeoffs & Future Improvements
1. **Caching**: Currently, every query fetches fresh data from Monday.com. For a true production app, results should be cached in Redis with a TTL of 5-15 minutes to reduce Monday API limits and improve latency.
2. **LLM Context Window Limits**: If the board contains 10,000 items, passing the raw JSON metrics to the LLM works fine. However, passing granular row-by-row data for dynamic Python execution would overwhelm context windows. We opted to pre-compute core BI metrics in Python (`BIEngine`) and pass the summary variables to the LLM to write the natural language response. This ensures accuracy and speed.
3. **Dynamic Board Discovery**: Modifying the system to use embeddings to dynamically understand column intent (e.g., figuring out that 'Income Expected' means 'expected_revenue') would make the agent much more flexible out-of-the-box.
