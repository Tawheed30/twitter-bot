from flask import Flask, jsonify, render_template_string
from anthropic import Anthropic
import os
import random
from datetime import datetime
import requests

app = Flask(__name__)

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
typefully_key = os.getenv("TYPEFULLY_API_KEY")
TWEETS_FILE = "generated_tweets.txt"

topics = ["Reducing false positives in SIEM alerts", "Baseline tuning in Splunk", "MITRE ATT&CK mapping", "Incident response lessons", "Splunk vs QRadar"]

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Twitter Bot Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; }
        .header { background: white; padding: 30px; border-radius: 12px; margin-bottom: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
        .header h1 { color: #333; font-size: 32px; margin-bottom: 10px; }
        .card { background: white; border-radius: 12px; padding: 30px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
        .card h2 { color: #333; margin-bottom: 20px; font-size: 24px; }
        .btn { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; padding: 12px 30px; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; transition: transform 0.2s; }
        .btn:hover { transform: translateY(-2px); }
        .tweets-list { display: flex; flex-direction: column; gap: 15px; }
        .tweet-item { background: #f8f9fa; padding: 15px; border-left: 4px solid #667eea; border-radius: 8px; font-size: 15px; color: #333; line-height: 1.6; }
        .success { color: #27ae60; }
        .loading { color: #667eea; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Twitter Bot Dashboard</h1>
            <p>Powered by Claude AI + Anthropic</p>
        </div>
        <div class="card">
            <h2>Generate & Post Tweets</h2>
            <button class="btn" onclick="generateTweets()">Generate Tweets Now</button>
            <div id="status" style="margin-top: 15px;"></div>
        </div>
        <div class="card">
            <h2>Recent Tweets</h2>
            <div id="tweets" class="tweets-list"><p class="loading">Loading...</p></div>
        </div>
    </div>
    <script>
        async function generateTweets() {
            document.getElementById('status').innerHTML = '<p class="loading">⏳ Generating...</p>';
            try {
                const response = await fetch('/api/generate', { method: 'POST' });
                const data = await response.json();
                document.getElementById('status').innerHTML = '<p class="success">✓ Generated 3 tweets!</p>';
                loadTweets();
            } catch (e) {
                document.getElementById('status').innerHTML = '<p style="color: red;">✗ Error</p>';
            }
        }
        async function loadTweets() {
            try {
                const response = await fetch('/api/tweets');
                const data = await response.json();
                document.getElementById('tweets').innerHTML = data.tweets.length === 0 ? '<p style="color: #999;">No tweets yet</p>' : data.tweets.map(t => `<div class="tweet-item">${t}</div>`).join('');
            } catch (e) {
                document.getElementById('tweets').innerHTML = '<p style="color: red;">Error loading</p>';
            }
        }
        loadTweets();
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    return render_template_string(HTML)

@app.route('/api/tweets', methods=['GET'])
def get_tweets():
    tweets = []
    try:
        with open(TWEETS_FILE, 'r') as f:
            for line in f.readlines()[-10:]:
                tweets.append(line.strip())
    except:
        pass
    return jsonify({"tweets": tweets})

@app.route('/api/generate', methods=['POST'])
def generate_tweets():
    generated = []
    for i in range(3):
        topic = random.choice(topics)
        msg = client.messages.create(model="claude-opus-4-6", max_tokens=100, messages=[{"role": "user", "content": f"SOC tweet about {topic} (max 280 chars, hashtags, return ONLY tweet)"}])
        tweet = msg.content[0].text.strip()
        generated.append(tweet)
        with open(TWEETS_FILE, "a") as f:
            f.write(f"[{datetime.now()}] {tweet}\n")
    return jsonify({"status": "success", "tweets": generated})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
