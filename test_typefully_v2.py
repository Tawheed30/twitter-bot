import requests
import os

api_key = os.getenv("TYPEFULLY_API_KEY")
tweet = "Testing Typefully API v2 with Claude AI 🤖 #SOC #SecurityOperations"

# Try v2 endpoint
response = requests.post(
    "https://api.typefully.com/v2/tweets",
    headers={
        "X-API-Key": api_key,
        "Content-Type": "application/json"
    },
    json={
        "text": tweet,
        "auto_publish": True
    }
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
