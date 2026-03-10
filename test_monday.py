import requests
import json
import os

API_KEY = "eyJhbGciOiJIUzI1NiJ9.eyJ0aWQiOjYzMTAyNzg0NywiYWFpIjoxMSwidWlkIjoxMDA4MTYyODIsImlhZCI6IjIwMjYtMDMtMTBUMDc6Mjc6MTAuMDAwWiIsInBlciI6Im1lOndyaXRlIiwiYWN0aWQiOjM0MTU0NDE2LCJyZ24iOiJhcHNlMiJ9._-RVwyCNMIaZTnlgCZFb8wHPDZ-ABeSBVxshnAOu3lk"

url = "https://api.monday.com/v2"

query = """
query {
  boards(limit: 10) {
    id
    name
  }
}
"""

headers = {
    "Authorization": API_KEY,
    "API-Version": "2024-01"
}

response = requests.post(url, headers=headers, json={'query': query})
print("Status Code:", response.status_code)
if response.status_code == 200:
    print(json.dumps(response.json(), indent=2))
else:
    print(response.text)
