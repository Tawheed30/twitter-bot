#!/usr/bin/env python3
import os
from dotenv import load_dotenv
import random
from datetime import datetime
import requests

load_dotenv(os.path.expanduser("~/.twitter_bot_env"))

topics = ["Reducing false positives in SIEM alerts", "Baseline tuning in Splunk", "MITRE ATT&CK mapping", "Incident response lessons", "Splunk vs QRadar"]

print("\n🤖 TWITTER BOT - GENERATING & AUTO-POSTING\n")

tweets = []
for i in range(3):
    topic = random.choice(topics)
    prompt = f"Write ONE Twitter post (max 280 chars) from a SOC analyst about: {topic}. Include hashtags. Return ONLY the tweet."
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "mistral", "prompt": prompt, "stream": False},
            timeout=60
        )
        data = response.json()
        tweet = data.get("response", "").strip()[:280]
        
        if tweet:
            tweets.append(tweet)
            with open("generated_tweets.txt", "a") as f:
                f.write(f"[{datetime.now()}] {tweet}\n")
    except Exception as e:
        print(f"Generation error: {e}")

# Post to Twitter via IFTTT webhook
webhook_key = "cVmLxBmncZmdb8aarfpPfR"

try:
    for tweet in tweets:
        # Correct IFTTT format
        url = f"https://maker.ifttt.com/trigger/post_tweet/with/key/{webhook_key}"
        payload = {"value1": tweet}
        
        resp = requests.post(url, json=payload)
        
        if resp.status_code in [200, 201]:
            print(f"✓ Posted: {tweet[:60]}...\n")
        else:
            print(f"✗ Error {resp.status_code}: {resp.text}\n")
except Exception as e:
    print(f"✗ Error: {e}\n")

print("✓ Done!")
