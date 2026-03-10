import os
import requests
import pandas as pd
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', '.env'))

MONDAY_API_URL = "https://api.monday.com/v2"
MONDAY_API_KEY = os.getenv("MONDAY_API_KEY")

class MondayClient:
    def __init__(self):
        if not MONDAY_API_KEY:
            raise ValueError("MONDAY_API_KEY is missing. Please check your config/.env file.")
        
        self.headers = {
            "Authorization": MONDAY_API_KEY,
            "API-Version": "2024-01",
            "Content-Type": "application/json"
        }

    def _execute_query(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Executes a GraphQL query against the Monday.com API."""
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
            
        try:
            response = requests.post(MONDAY_API_URL, headers=self.headers, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if "errors" in data:
                print(f"GraphQL Errors: {data['errors']}")
                raise Exception(f"Monday API returned errors: {data['errors'][0]['message']}")
                
            return data["data"]
            
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            raise Exception(f"Failed to connect to Monday API: {str(e)}")

    def fetch_boards(self) -> List[Dict[str, Any]]:
        """Fetches all accessible boards from Monday.com."""
        query = """
        query {
          boards(limit: 50) {
            id
            name
            description
            workspace_id
          }
        }
        """
        data = self._execute_query(query)
        return data.get("boards", [])

    def fetch_items(self, board_id: str) -> List[Dict[str, Any]]:
        """Fetches items for a specific board, handling pagination."""
        query = """
        query ($boardId: [ID!], $cursor: String) {
          boards(ids: $boardId) {
            items_page(limit: 100, cursor: $cursor) {
              cursor
              items {
                id
                name
                column_values {
                  id
                  type
                  value
                  text
                }
              }
            }
          }
        }
        """
        
        all_items = []
        cursor = None
        
        while True:
            variables = {"boardId": [board_id], "cursor": cursor}
            data = self._execute_query(query, variables)
            
            boards = data.get("boards", [])
            if not boards:
                break
                
            items_page = boards[0].get("items_page", {})
            items = items_page.get("items", [])
            all_items.extend(items)
            
            cursor = items_page.get("cursor")
            if not cursor:
                break
                
        return all_items

    def parse_column_values(self, items: List[Dict[str, Any]]) -> pd.DataFrame:
        """Parses the raw Monday.com items into a structured Pandas DataFrame."""
        if not items:
            return pd.DataFrame()
            
        parsed_data = []
        
        for item in items:
            row_data = {
                "id": item["id"],
                "name": item["name"]
            }
            
            for column in item.get("column_values", []):
                # The 'text' field is usually the most human-readable value
                # Using the column ID as the key for now, might need mapping to names later
                row_data[column["id"]] = column.get("text")
                
            parsed_data.append(row_data)
            
        return pd.DataFrame(parsed_data)

    def get_board_data_as_df(self, board_id: str) -> pd.DataFrame:
        """High-level function to fetch a board and return a DataFrame."""
        items = self.fetch_items(board_id)
        return self.parse_column_values(items)

# Quick connection test block
if __name__ == "__main__":
    try:
        client = MondayClient()
        print("Successfully initialized client.")
        boards = client.fetch_boards()
        print(f"Found {len(boards)} boards:")
        for board in boards:
            print(f"- {board['name']} (ID: {board['id']})")
    except Exception as e:
        print(f"Initialization failed: {e}")
