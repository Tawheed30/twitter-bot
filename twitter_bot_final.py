#!/usr/bin/env python3
import os
from dotenv import load_dotenv
from anthropic import Anthropic
import random
from datetime import datetime

# Load environment variables
load_dotenv(os.path.expanduser("~/.twitter_bot_env"))

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

topics = [
    "Reducing false positives in SIEM alerts",
    "Baseline tuning best practices in Splunk",
    "MITRE ATT&CK mapping for detection engineering",
    "Incident response lessons learned",
    "Splunk vs QRadar comparison"
]

print("\n🤖 TWITTER BOT - GENERATING TWEETS\n")

for i in range(3):
    topic = random.choice(topics)
    prompt = f"You're a SOC analyst. Write ONE tweet (max 280 chars) about {topic}. Include hashtags. Return ONLY the tweet."
    
    msg = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=100,
        messages=[{"role": "user", "content": prompt}]
    )
    
    tweet = msg.content[0].text.strip()
    print(f"Tweet {i+1}: {tweet}\n")
    
    # Save to file
    with open("generated_tweets.txt", "a") as f:
        f.write(f"[{datetime.now()}] {tweet}\n")

print("✓ All tweets generated and saved to generated_tweets.txt")
