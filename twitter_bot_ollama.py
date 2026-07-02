#!/usr/bin/env python3
import requests
import random
from datetime import datetime

topics = ["Reducing false positives in SIEM alerts", "Baseline tuning in Splunk", "MITRE ATT&CK mapping", "Incident response lessons", "Splunk vs QRadar"]

print("\n🤖 TWITTER BOT - GENERATING TWEETS (Ollama)\n")

for i in range(3):
    topic = random.choice(topics)
    prompt = f"Write ONE Twitter post (max 280 chars) from a SOC analyst about: {topic}. Include hashtags. Return ONLY the tweet."
    
    try:
        print(f"Sending to Ollama...")
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "mistral", "prompt": prompt, "stream": False},
            timeout=60
        )
        
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {data}")
        
        tweet = data.get("response", "").strip()[:280]
        
        if tweet:
            print(f"Tweet {i+1}: {tweet}\n")
            
            with open("generated_tweets.txt", "a") as f:
                f.write(f"[{datetime.now()}] {tweet}\n")
        else:
            print(f"No tweet generated, got: {data}\n")
    except Exception as e:
        print(f"Error: {e}\n")

print("✓ Done")
