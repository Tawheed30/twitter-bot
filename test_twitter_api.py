import requests
import os

bearer_token = os.getenv("X_BEARER_TOKEN")
tweet_text = "Testing direct Twitter API with Claude AI 🤖 Fully automated SOC tweet generation #SecurityOperations"

headers = {
    "Authorization": f"Bearer {bearer_token}",
    "Content-Type": "application/json"
}

response = requests.post(
    "https://api.twitter.com/2/tweets",
    headers=headers,
    json={"text": tweet_text}
)

print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
