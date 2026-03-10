# Monday.com Executive BI Agent

This project is a complete production-ready prototype of an AI agent that answers founder-level business intelligence queries by reading data directly from Monday.com boards.

## System Architecture

The project consists of a Python FastAPI backend that interfaces with Monday.com and OpenAI, and a Streamlit frontend for the user conversation interface.

- **Backend (`/backend`)**: Handles data fetching, data cleaning (handling nulls, mapping names, deduping), BI metric computations, and LLM intent parsing/formatting.
- **Frontend (`/frontend`)**: A Streamlit chat UI where founders can ask natural language questions.
- **Configuration (`/config`)**: Stores environment variables like API keys.

## Setup Instructions

### Prerequisites
- Python 3.10+
- A Monday.com API Key with read permissions
- An OpenAI API Key

### Local Installation

1. **Clone the repository** (if not already done).
2. **Set up a virtual environment** and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Configure Environment Variables**:
   Open `config/.env` and update your OpenAI API Key and Monday API Key:
   ```env
   MONDAY_API_KEY="your_monday_key"
   OPENAI_API_KEY="your_openai_key"
   ```

### Running the Application

To run the application locally, you need to start both the FastAPI backend and the Streamlit frontend.

**1. Start the Backend API Server:**
In a terminal, run:
```bash
python -m uvicorn backend.api_server:app --reload --port 8000
```

**2. Start the Frontend UI:**
In a separate terminal window, run:
```bash
streamlit run frontend/app.py
```
The Streamlit interface will open in your browser automatically.

## Usage Guide
- **Natural Language Queries**: Ask questions like "What is our total revenue from completed work orders?" or "Compare Deals pipeline with Work Orders revenue."
- **Leadership Report**: Type `"Prepare leadership update"` to generate a structured weekly report summarizing all key metrics and highlighting any data quality warnings.

## Deployment Instructions

### Deploying to Streamlit Cloud (Recommended for Prototype)

1. Push your code to a public or private GitHub repository.
2. Ensure your `requirements.txt` is up-to-date in the root directory.
3. Because Streamlit Cloud expects a single entry point, you have two options:
    - **Option A (Combined deployment)**: Deploy both the API and Streamlit together on a platform like Render or Railway. 
    - **Option B (Streamlit Cloud Workaround)**: To run just on Streamlit Cloud, you would need to merge the API logic directly into `app.py` or run `subprocess.Popen` to start Uvicorn in the background from within Streamlit. Given the architecture constraints of Streamlit Cloud, **Option A using Render** is highly recommended.

### Deploying to Render.com

Render natively supports background web services.
1. Create a new "Web Service" linked to your GitHub repo.
2. Set the Environment to `Python 3`.
3. Build Command: `pip install -r requirements.txt`
4. Start Command for API: `uvicorn backend.api_server:app --host 0.0.0.0 --port $PORT`
5. *Note: Streamlit apps on Render require their own Web Service.* Start command for Streamlit: `streamlit run frontend/app.py --server.port $PORT --server.address 0.0.0.0`
6. Important: Make sure to add `OPENAI_API_KEY` and `MONDAY_API_KEY` in the Render Environment Variables tab. Update `API_URL` in `app.py` to point to your new Render API URL.
