import requests
import os

buffer_token = os.getenv("BUFFER_API_TOKEN")  # We need to get this

if not buffer_token:
    print("❌ BUFFER_API_TOKEN not set")
    print("Need to get Buffer API token from https://buffer.com/app/settings/connected-apps")
else:
    tweet = "Testing Buffer API with Claude AI 🤖 Automated SOC tweets #SecurityOperations"
    
    response = requests.post(
        "https://api.bufferapp.com/1/updates/create.json",
        data={
            "access_token": buffer_token,
            "text": tweet,
            "profile_ids": ["YOUR_TWITTER_PROFILE_ID"],
            "now": True
        }
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
