"""
BotHosting Auto Claimer - Termux
Cài trước:
  pkg install chromium
  pip install -r requirements.txt

Chạy:
  python main.py
"""

import time
from hcaptcha import HCaptcha
import requests

# ── Điền token vào đây ───────────────────────────────────────────
TOKENS = [
    "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6IjEzNTI1MzgxMjE4NjYwNTU3NzEiLCJhdmF0YXIiOm51bGwsInVzZXJuYW1lIjoicXVvY2FuaC43IiwianRpIjoiOGFiMjUzZmYtMjRhOC00MTc5LTg2YzktNWNlYmY1MjY3MTljIiwiaWF0IjoxNzc3MjIwMzMzLCJleHAiOjE3Nzg0MzAzMzN9.WC8lKfU4JubCGn-c98IZgqNWmrYOUINOfi8-OWRtnXk",
    # "TOKEN_2",
]

SITEKEY = "21335a07-5b97-4a79-b1e9-b197dc35017a"
HOST    = "bot-hosting.net"
UA      = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# ── Helpers ───────────────────────────────────────────────────────
def bh_get(path, token):
    return requests.get(
        f"https://bot-hosting.net{path}",
        headers={"authorization": token, "user-agent": UA},
        timeout=10
    ).json()

def bh_post(path, token, body):
    return requests.post(
        f"https://bot-hosting.net{path}",
        json=body,
        headers={"authorization": token, "content-type": "application/json", "user-agent": UA},
        timeout=10
    ).json()

def claim(token, client):
    tag = token[:8] + "..."

    # Kiểm tra cooldown
    st = bh_get("/api/freeCoinsStatus", token)
    if not st.get("claimable"):
        cd = st.get("cooldown") or st.get("timeLeft") or 0
        print(f"[{tag}] ⏳ Cooldown còn {cd}s ({cd//3600}h)")
        return int(cd)

    # Giải captcha
    print(f"[{tag}] 🔄 Đang giải hCaptcha...")
    t0  = time.time()
    cap = client.solve()
    if not cap:
        print(f"[{tag}] ❌ Giải captcha thất bại")
        return None
    print(f"[{tag}] ✅ Solved ({int((time.time()-t0)*1000)}ms): {cap[:28]}...")

    # Claim
    result = bh_post("/api/freeCoins", token, {"hCaptchaResponse": cap})
    if result.get("success"):
        me = bh_get("/api/me", token)
        print(f"[{tag}] 💰 Claimed! Balance: {me.get('coins')}xu")
    else:
        print(f"[{tag}] ❌ Claim fail: {result}")
    return None

# ── Main loop ─────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀 BotHosting Auto Claimer (Termux)")
    print(f"   Tokens: {len(TOKENS)}")

    # 1 Chrome instance dùng chung cho tất cả token
    client = HCaptcha(host=HOST, sitekey=SITEKEY)
    print("✅ Chrome ready\n")

    try:
        while True:
            cooldowns = []
            for token in TOKENS:
                try:
                    cd = claim(token, client)
                    if cd:
                        cooldowns.append(cd)
                except Exception as e:
                    print(f"[ERROR] {e}")
                time.sleep(3)

            # Ngủ đến lần claim gần nhất
            wait = min(cooldowns) if cooldowns else 7 * 24 * 3600
            print(f"\n💤 Ngủ {wait//3600}h {(wait%3600)//60}m...\n")
            time.sleep(wait)
    finally:
        client.close()
