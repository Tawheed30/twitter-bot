#!/usr/bin/env python3
import os
from dotenv import load_dotenv
import requests

load_dotenv(os.path.expanduser("~/.twitter_bot_env"))
buffer_token = os.getenv("BUFFER_API_TOKEN")

response = requests.get(
    "https://api.bufferapp.com/1/profiles.json",
    params={"access_token": buffer_token}
)

data = response.json()
for profile in data.get("profiles", []):
    if "twitter" in profile.get("service", ""):
        print(f"Profile ID: {profile['id']}")
        print(f"Username: {profile.get('service_username')}")
