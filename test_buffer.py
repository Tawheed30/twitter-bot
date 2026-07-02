import requests
import os

# Read directly from file
with open(os.path.expanduser("~/.twitter_bot_env")) as f:
    for line in f:
        if "BUFFER_API_TOKEN" in line:
            token = line.split("=")[1].strip()
            print(f"Token found: {token}")

response = requests.get(
    "https://api.bufferapp.com/1/profiles.json",
    params={"access_token": token}
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
