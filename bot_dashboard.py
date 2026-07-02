#!/usr/bin/env python3
import http.server
import socketserver
import json
import os
from anthropic import Anthropic
import random
from datetime import datetime

PORT = 9999
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
topics = ["Reducing false positives in SIEM alerts", "Baseline tuning in Splunk", "MITRE ATT&CK mapping", "Incident response lessons", "Splunk vs QRadar"]

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            html = open('dashboard.html').read()
            self.wfile.write(html.encode())
        elif self.path == '/api/tweets':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            try:
                with open('tweets.json') as f:
                    tweets = json.load(f)
            except:
                tweets = []
            self.wfile.write(json.dumps({"tweets": tweets}).encode())
        elif self.path == '/api/generate':
            tweets = []
            for i in range(3):
                msg = client.messages.create(model="claude-opus-4-6", max_tokens=100, messages=[{"role": "user", "content": f"SOC tweet about {random.choice(topics)} (280 chars max, hashtags only)"}])
                text = msg.content[0].text.strip()
                tweets.append({"text": text, "time": datetime.now().isoformat()})
            
            try:
                with open('tweets.json') as f:
                    all_tweets = json.load(f)
            except:
                all_tweets = []
            
            all_tweets = tweets + all_tweets
            with open('tweets.json', 'w') as f:
                json.dump(all_tweets[:50], f)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"tweets": tweets}).encode())

with open('dashboard.html', 'w') as f:
    f.write('''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Twitter Bot</title><style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);min-height:100vh;padding:20px}.container{max-width:900px;margin:0 auto}.header{background:white;padding:30px;border-radius:12px;margin-bottom:30px;box-shadow:0 10px 30px rgba(0,0,0,0.2)}.header h1{color:#333;font-size:32px;margin-bottom:10px}.card{background:white;border-radius:12px;padding:30px;margin-bottom:20px;box-shadow:0 10px 30px rgba(0,0,0,0.2)}.card h2{color:#333;margin-bottom:20px}.btn{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);color:white;border:none;padding:15px 40px;border-radius:8px;font-size:16px;font-weight:bold;cursor:pointer;transition:all 0.3s}.btn:hover{transform:translateY(-3px);box-shadow:0 10px 20px rgba(102,126,234,0.3)}.btn:disabled{opacity:0.5}.tweet{background:#f8f9fa;padding:20px;border-left:4px solid #667eea;border-radius:8px;margin-bottom:15px;font-size:15px;color:#333;line-height:1.7}.status{margin-top:20px;padding:15px;border-radius:8px;font-weight:bold}.success{background:#d4edda;color:#155724}.loading{background:#cfe2ff;color:#084298}.footer{text-align:center;color:white;margin-top:30px}</style></head><body><div class="container"><div class="header"><h1>🤖 Twitter Bot</h1><p>Claude AI-Powered SOC Tweet Generator</p></div><div class="card"><h2>Generate Tweets</h2><p style="margin-bottom:20px;color:#666">Click to generate 3 SOC tweets</p><button class="btn" id="btn" onclick="gen()">Generate Now</button><div id="status"></div></div><div class="card"><h2>Recent Tweets</h2><div id="tweets" style="font-size:15px"><p style="color:#999">Loading...</p></div></div><div class="footer"><p>Auto-runs daily at 9:00 AM</p></div></div><script>async function gen(){let b=document.getElementById("btn"),s=document.getElementById("status");b.disabled=true;s.innerHTML='<div class="status loading">⏳ Generating...</div>';try{let r=await fetch("/api/generate"),d=await r.json();s.innerHTML='<div class="status success">✓ Generated 3 tweets!</div>';load()}catch(e){s.innerHTML='<div class="status" style="background:#f8d7da">✗ Error: '+e.message+"</div>"}b.disabled=false}async function load(){try{let r=await fetch("/api/tweets"),d=await r.json();let c=document.getElementById("tweets");if(d.tweets.length===0){c.innerHTML="<p style=color:#999>No tweets</p>";return}c.innerHTML=d.tweets.map(t=>`<div class="tweet">${t.text}<div style="color:#999;font-size:12px;margin-top:10px">${new Date(t.time).toLocaleString()}</div></div>`).join("")}catch(e){console.error(e)}}load();setInterval(load,3000)</script></body></html>''')

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"🚀 Running at http://localhost:9999")
    httpd.serve_forever()
