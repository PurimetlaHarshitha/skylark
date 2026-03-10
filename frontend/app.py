import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', '.env'))

# --- Configuration ---
API_URL = "http://localhost:8000/api/query"

st.set_page_config(
    page_title="Monday.com BI Executive Agent",
    page_icon="🤖",
    layout="wide"
)

# --- UI Styling ---
st.markdown("""
<style>
    .reportview-container {
        background: #f0f2f6; # Sleek modern gray
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .chat-message.user {
        background-color: #2b313e;
        color: white;
        border-left: 5px solid #007bff;
    }
    .chat-message.bot {
        background-color: white;
        border: 1px solid #d1d5db;
        border-left: 5px solid #28a745;
    }
    .metrics-header {
        font-weight: bold;
        color: #333;
        margin-top: 10px;
        margin-bottom: 5px;
    }
</style>
""", unsafe_allow_html=True)

# --- App Header ---
st.title("🤖 Monday.com Executive BI Agent")
st.markdown("Ask me questions about your *Deals* and *Work Orders* boards.")
st.markdown("**Example questions:**")
st.markdown("""
- *What's our total revenue from completed work orders?*
- *How is our pipeline in the energy sector?*
- *Prepare leadership update*
""")

# --- State Management ---
if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "Hello! I am ready to answer your questions about Monday.com metrics."}]

# --- Chat Display ---
for msg in st.session_state.messages:
    role = msg["role"]
    content = msg["content"]
    insights = msg.get("insights", {})
    warnings = msg.get("warnings", [])
    
    css_class = "user" if role == "user" else "bot"
    with st.container():
        st.markdown(f'<div class="chat-message {css_class}">', unsafe_allow_html=True)
        if role == "assistant":
            st.markdown(f"**Agent:** \n\n{content}")
            
            # Display any data quality warnings
            if warnings:
                with st.expander("⚠️ Data Quality Warnings"):
                    for w in warnings:
                        st.warning(w)
            
            # Display raw metrics if available
            if insights and st.checkbox("Show Raw JSON Data", key=f"show_json_{hash(content)}"):
                st.json(insights)
        else:
            st.markdown(f"**You:** {content}")
        st.markdown('</div>', unsafe_allow_html=True)

# --- Input Handling ---
prompt = st.chat_input("Ask a question about your business data...")

if prompt:
    # 1. Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Render user message exactly like the loop does so it appears immediately
    with st.container():
        st.markdown(f'<div class="chat-message user"><b>You:</b> {prompt}</div>', unsafe_allow_html=True)

    # 2. Add loading spinner and query API
    with st.spinner("Analyzing Monday.com Data..."):
        try:
            response = requests.post(API_URL, json={"query": prompt}, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                agent_msg = data.get("response", "No response generated.")
                insights = data.get("insights", {})
                warnings = data.get("warnings", [])
                
                # Update session state with the result
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": agent_msg,
                    "insights": insights,
                    "warnings": warnings
                })
                
                # Rerun to cleanly re-draw all messages using the new state
                st.rerun()
            else:
                st.error(f"API Error {response.status_code}: {response.text}")
                
        except requests.exceptions.ConnectionError:
            st.error("Error: Could not connect to API server. Make sure `backend.api_server:app` is running on port 8000.")
        except Exception as e:
            st.error(f"An unexpected error occurred: {str(e)}")
