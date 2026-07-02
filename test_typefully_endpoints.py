import requests
import os

api_key = os.getenv("TYPEFULLY_API_KEY")
tweet = "Testing Typefully integration 🤖 #SOC"

endpoints = [
    "https://api.typefully.com/tweets",
    "https://api.typefully.com/v1/tweets",
    "https://typefully.com/api/tweets",
    "https://api.typefully.com/v1/drafts"
]

headers_options = [
    {"X-API-Key": api_key, "Content-Type": "application/json"},
    {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    {"api_key": api_key, "Content-Type": "application/json"}
]

for ep in endpoints:
    for headers in headers_options:
        try:
            r = requests.post(ep, headers=headers, json={"text": tweet}, timeout=5)
            print(f"✓ {ep} with {list(headers.keys())[0]} → {r.status_code}")
            if r.status_code < 500:
                print(f"  Response: {r.text[:200]}\n")
        except Exception as e:
            print(f"✗ {ep} → {str(e)[:50]}")
