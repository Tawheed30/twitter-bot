import requests
import os

api_key = os.getenv("TYPEFULLY_API_KEY")
tweet_text = "Testing Typefully API integration with Claude AI 🤖 #SOC #SecurityOperations"

response = requests.post(
    "https://api.typefully.com/v1/tweets",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    },
    json={
        "text": tweet_text,
        "auto_publish": True
    }
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
