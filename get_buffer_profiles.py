import requests
import os
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/.twitter_bot_env"))
buffer_token = os.getenv("BUFFER_API_TOKEN")

response = requests.get(
    "https://api.bufferapp.com/1/profiles.json",
    params={"access_token": buffer_token}
)

print(f"Status: {response.status_code}")
data = response.json()
print(f"Response: {data}")

# Find Twitter profile
if 'profiles' in data:
    for profile in data['profiles']:
        if 'twitter' in profile.get('service', ''):
            print(f"\n✓ Twitter Profile ID: {profile['id']}")
            print(f"  Username: {profile.get('service_username')}")
