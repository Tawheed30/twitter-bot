#!/usr/bin/env python3
"""
Twitter Bot v2 - Enhanced with Claude batch refinement + images
Same templates as v1 but with Claude refinement (1 API call per 3 tweets)
Posts more engaging tweets by pre-screening with Claude
"""
from __future__ import annotations

import os
import json
import time
import random
import requests
import anthropic
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List

# ============================================================================
# TWEET TEMPLATES (Proven high-engagement patterns)
# ============================================================================

TWEET_TEMPLATES = {
    "siem_tip": [
        "🔍 SIEM Tuning 101: Focus on signal-to-noise ratio. One well-tuned alert beats 1000 false positives.",
        "Alert fatigue is the enemy. Start with high-confidence detections, then expand. Quality > Quantity.",
        "⚡ Pro tip: Baseline your environment first. Can't detect anomalies if you don't know normal.",
        "SIEM wisdom: False positives are expensive. Every alert your team dismisses is a wasted resource.",
        "Real talk: Most SIEM deployments fail because of poor tuning, not bad tools.",
    ],
    "threat_hunting": [
        "🎯 Threat hunting: Look for the *patterns*, not the obvious IOCs. Attackers are lazy—catch them being lazy.",
        "Best hunting tip: Check for lateral movement. That's where attackers spend most of their time.",
        "Hunting isn't forensics. You're looking for *behaviors*, not artifacts. Think adversary, not analyst.",
        "Most breaches have a 200-day dwell time. Hunt for those patterns before they become incidents.",
    ],
    "security_meme": [
        "When management asks: 'Why do we need more security spending?' Just show them the last breach bill 💀",
        "Attacker: *uses default credentials* You: 'But... the password manager...?' 🤦",
        "Security team: We need zero-trust. Devs: But the VPN is easier... 😅",
        "POV: You're explaining why 'admin/admin' isn't a secure password for the 100th time.",
        "When someone asks: 'Can we just patch on weekends?' *laughs in 3am incident*",
    ],
    "cloud_security": [
        "☁️ Cloud security 101: Misconfigured S3 buckets are still the #1 source of breaches. Audit yours.",
        "IAM is hard but non-negotiable. Principle of least privilege saves lives.",
        "Cloud native means: defense in depth, immutable infrastructure, and automated compliance.",
        "The cloud didn't make security easier. It made it *different*. Plan accordingly.",
    ],
    "career": [
        "💼 Building a career in security? Learn MITRE ATT&CK cold. It's the lingua franca.",
        "SOC analyst path: Master your tools → Understand detections → Level up to threat hunting.",
        "Best security career move: Get hands-on. Labs, CTFs, and building detection rules beat certifications.",
        "You don't need 10 years to start. You need curiosity, labs, and persistence.",
    ]
}

# ============================================================================
# CONFIG
# ============================================================================

def get_config() -> Dict:
    """Get config from env vars"""
    bearer = os.getenv("X_BEARER_TOKEN") or os.getenv("TWITTER_BEARER_TOKEN")
    ifttt_url = os.getenv("IFTTT_WEBHOOK_URL", "")
    ifttt_key = os.getenv("IFTTT_KEY") or (ifttt_url.split("key/")[-1] if "key/" in ifttt_url else "")
    api_key = os.getenv("ANTHROPIC_API_KEY")

    return {
        "bearer_token": bearer,
        "ifttt_key": ifttt_key,
        "api_key": api_key,
        "posts_per_cycle": 3,
        "niche": "cybersecurity",
    }


def validate_config(config: Dict) -> bool:
    """Check if config is valid"""
    required = {
        "bearer_token": "Twitter Bearer Token",
        "ifttt_key": "IFTTT Key",
        "api_key": "Anthropic API Key"
    }

    missing = []
    for key, desc in required.items():
        if not config.get(key):
            missing.append(desc)

    if missing:
        print(f"❌ Missing: {', '.join(missing)}")
        return False

    return True


# ============================================================================
# CONTENT STRATEGY
# ============================================================================

def select_template_tweets(num: int = 3) -> List[str]:
    """Select random high-engagement templates"""
    categories = list(TWEET_TEMPLATES.keys())
    tweets = []

    for _ in range(num):
        category = random.choice(categories)
        tweet = random.choice(TWEET_TEMPLATES[category])
        tweets.append(tweet)

    return tweets


def enhance_with_claude(tweets: List[str], api_key: str) -> List[str]:
    """Batch enhance all tweets in one API call"""
    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""You're refining Twitter posts for a cybersecurity professional. Make them MORE engaging, authentic, and shareable.

Keep each under 280 characters. Preserve the core message but:
- Add personality
- Use strategic emojis
- Make them more conversational
- Increase shareability

Return ONLY the refined tweets (one per line, no numbering or dashes):

{chr(10).join(tweets)}"""

    try:
        response = client.messages.create(
            model="claude-opus-4-8",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}]
        )

        refined = response.content[0].text.strip().split('\n')
        refined = [t.strip() for t in refined if t.strip()][:len(tweets)]

        if len(refined) == len(tweets):
            print(f"✅ Refined {len(tweets)} tweets (1 API call)")
            return refined
        return tweets

    except Exception as e:
        print(f"⚠️  Enhancement failed ({type(e).__name__}), using templates")
        return tweets


# ============================================================================
# IMAGE GENERATION
# ============================================================================

def create_image(title: str) -> Optional[str]:
    """Create simple engaging image"""
    try:
        from PIL import Image, ImageDraw, ImageFont

        width, height = 1200, 630
        bg_color = (20, 30, 50)  # Dark blue
        text_color = (100, 220, 255)  # Bright cyan

        img = Image.new("RGB", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        try:
            font = ImageFont.truetype("/System/Library/Fonts/SF-Pro-Display-Bold.otf", 52)
        except:
            font = ImageFont.load_default()

        # Wrap text
        words = title.split()
        lines = []
        current = []
        for word in words:
            current.append(word)
            if len(" ".join(current)) > 28:
                lines.append(" ".join(current[:-1]))
                current = [word]
        if current:
            lines.append(" ".join(current))

        # Center
        y = height // 2 - (len(lines) * 35)
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            x = (width - (bbox[2] - bbox[0])) // 2
            draw.text((x, y), line, fill=text_color, font=font)
            y += 70

        # Save
        filepath = Path.home() / ".twitter_bot_images" / f"v2_{int(time.time())}.png"
        img.save(filepath)
        return str(filepath)
    except:
        return None


# ============================================================================
# POSTING
# ============================================================================

def post_to_ifttt(text: str, ifttt_key: str, image_path: Optional[str] = None) -> bool:
    """Post via IFTTT"""
    url = f"https://maker.ifttt.com/trigger/post_tweet/with/key/{ifttt_key}"

    payload = {
        "value1": text,
        "value2": image_path or "",
        "value3": datetime.now().isoformat()
    }

    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code in [200, 201]:
            print(f"✓ Posted: {text[:50]}...")
            return True
    except Exception as e:
        print(f"✗ Post failed: {e}")
    return False


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Run bot v2"""
    print("\n🤖 TWITTER BOT v2 - ENHANCED POSTING\n")

    config = get_config()
    if not validate_config(config):
        return

    Path.home().joinpath(".twitter_bot_images").mkdir(exist_ok=True)

    # Step 1: Select templates
    print(f"📋 Selecting {config['posts_per_cycle']} template tweets...")
    templates = select_template_tweets(config['posts_per_cycle'])

    # Step 2: Enhance with Claude (1 API call)
    refined = enhance_with_claude(templates, config["api_key"])

    # Step 3: Post with images
    print(f"\n📤 Posting {len(refined)} tweets...\n")
    for i, tweet in enumerate(refined):
        image_title = " ".join(tweet.split()[:4])
        image_path = create_image(image_title)
        post_to_ifttt(tweet, config["ifttt_key"], image_path)

        if i < len(refined) - 1:
            delay = random.randint(20, 40)
            time.sleep(delay)

    print("\n✨ Done!\n")


if __name__ == "__main__":
    main()
