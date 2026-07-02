#!/usr/bin/env python3
from http.server import HTTPServer, SimpleHTTPRequestHandler
from anthropic import Anthropic
import os
import random
import json
from datetime import datetime
import threading

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
TWEETS_FILE = "tweets.json"
topics = ["Reducing false positives in SIEM alerts", "Baseline tuning in Splunk", "MITRE ATT&CK mapping", "Incident response lessons", "Splunk vs QRadar"]

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/tweets':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            try:
                with open(TWEETS_FILE) as f:
                    tweets = json.load(f)
            except:
                tweets = []
            self.wfile.write(json.dumps({"tweets": tweets}).encode())
        elif self.path == '/api/generate':
            generated = []
            for i in range(3):
                msg = client.messages.create(model="claude-opus-4-6", max_tokens=100, messages=[{"role": "user", "content": f"SOC tweet: {random.choice(topics)} (max 280 chars, hashtags)"}])
                tweet = msg.content[0].text.strip()
                generated.append({"text": tweet, "time": datetime.now().isoformat()})
            try:
                with open(TWEETS_FILE) as f:
                    tweets = json.load(f)
            except:
                tweets = []
            tweets = generated + tweets
            with open(TWEETS_FILE, 'w') as f:
                json.dump(tweets[:20], f)
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "tweets": generated}).encode())
        else:
            self.path = '/index.html'
            SimpleHTTPRequestHandler.do_GET(self)

if __name__ == '__main__':
    with open('index.html', 'w') as f:
        f.write("""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Twitter Bot</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; }
        .header { background: white; padding: 30px; border-radius: 12px; margin-bottom: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
        .header h1 { color: #333; font-size: 32px; margin-bottom: 10px; }
        .header p { color: #666; }
        .card { background: white; border-radius: 12px; padding: 30px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
        .card h2 { color: #333; margin-bottom: 20px; font-size: 24px; }
        .btn { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; padding: 15px 40px; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; transition: all 0.3s; }
        .btn:hover { transform: translateY(-3px); box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3); }
        .btn:active { transform: translateY(0); }
        .tweets-list { display: flex; flex-direction: column; gap: 15px; max-height: 500px; overflow-y: auto; }
        .tweet { background: #f8f9fa; padding: 20px; border-left: 4px solid #667eea; border-radius: 8px; font-size: 15px; color: #333; line-height: 1.7; }
        .tweet-time { color: #999; font-size: 12px; margin-top: 10px; }
        .status { margin-top: 20px; padding: 15px; border-radius: 8px; font-weight: bold; }
        .success { background: #d4edda; color: #155724; }
        .loading { background: #cfe2ff; color: #084298; }
        .footer { text-align: center; color: white; margin-top: 30px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Twitter Bot Dashboard</h1>
            <p>Claude AI-Powered SOC Tweet Generator</p>
        </div>
        
        <div class="card">
            <h2>Generate & Post Tweets</h2>
            <p style="margin-bottom: 20px; color: #666;">Click to generate 3 SOC tweets instantly</p>
            <button class="btn" onclick="generate()">Generate Tweets Now</button>
            <div id="status"></div>
        </div>
        
        <div class="card">
            <h2>Recent Tweets</h2>
            <div class="tweets-list" id="tweets">
                <p style="color: #999;">Loading tweets...</p>
            </div>
        </div>
        
        <div class="footer">
            <p>Auto-runs daily at 9:00 AM</p>
            <p style="margin-top: 10px; opacity: 0.8;">Made for @_notmohammed_</p>
        </div>
    </div>
    
    <script>
        async function generate() {
            const btn = event.target;
            const status = document.getElementById('status');
            btn.disabled = true;
            status.innerHTML = '<div class="status loading">⏳ Generating 3 tweets...</div>';
            
            try {
                const res = await fetch('/api/generate');
                const data = await res.json();
                status.innerHTML = '<div class="status success">✓ Generated 3 tweets!</div>';
                load();
            } catch (e) {
                status.innerHTML = '<div class="status" style="background: #f8d7da; color: #842029;">✗ Error generating tweets</div>';
            }
            btn.disabled = false;
        }
        
        async function load() {
            try {
                const res = await fetch('/api/tweets');
                const data = await res.json();
                const container = document.getElementById('tweets');
                if (data.tweets.length === 0) {
                    container.innerHTML = '<p style="color: #999;">No tweets yet. Click "Generate Tweets" to start.</p>';
                    return;
                }
                container.innerHTML = data.tweets.map(t => `
                    <div class="tweet">
                        ${t.text}
                        <div class="tweet-time">${new Date(t.time).toLocaleString()}</div>
                    </div>
                `).join('');
            } catch (e) {
                console.error(e);
            }
        }
        
        load();
        setInterval(load, 5000);
    </script>
</body>
</html>""")
    
    server = HTTPServer(('127.0.0.1', 5000), Handler)
    print("🚀 Dashboard running at http://localhost:5000")
    server.serve_forever()
