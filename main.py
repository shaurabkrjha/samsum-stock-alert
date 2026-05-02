"""
Samsung Stock Alert Bot
Run karo: python main.py
Pure Python — koi install nahi chahiye!
"""
import sys, os, time, json, threading
import urllib.request, urllib.parse

sys.path.insert(0, os.path.dirname(__file__))

from config.settings import TELEGRAM_BOT_TOKEN, CHECK_INTERVAL_SECONDS, AUTHORIZED_USERS
from bot.commands import cmd_stock, cmd_low, cmd_outofstock, cmd_category, cmd_summary, cmd_top10
from bot.alerts import check_alerts, format_alert

BASE = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

# ─── Telegram Helpers ────────────────────────────────────────────────

def tg_get(method, params=None):
    url = f"{BASE}/{method}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.loads(r.read())
    except Exception as e:
        print(f"[GET Error] {method}: {e}")
        return {}

def tg_send(chat_id, text):
    data = json.dumps({
        "chat_id":    chat_id,
        "text":       text,
        "parse_mode": "Markdown"
    }).encode()
    req = urllib.request.Request(
        f"{BASE}/sendMessage", data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())
    except Exception as e:
        print(f"[Send Error] {e}")

def broadcast(text):
    """Saare authorized users ko message bhejo"""
    for uid in AUTHORIZED_USERS:
        tg_send(uid, text)

# ─── Message Handler ─────────────────────────────────────────────────

def handle(msg):
    chat_id = msg["chat"]["id"]
    user_id = msg["from"]["id"]
    text    = msg.get("text", "").strip()

    # Auth check
    if AUTHORIZED_USERS and user_id not in AUTHORIZED_USERS:
        tg_send(chat_id,
            f"❌ *Access Denied*\n\n"
            f"Apna User ID: `{user_id}`\n"
            f"Ise `config/settings.py` me `AUTHORIZED_USERS` me add karo."
        )
        return

    print(f"[MSG] User {user_id}: {text}")

    if text in ("/start", "/help"):
        tg_send(chat_id,
            "🤖 *Samsung Stock Alert Bot*\n\n"
            "*Commands:*\n"
            "🔍 `/stock Galaxy S24` — Stock check\n"
            "⚠️ `/low` — Low stock list\n"
            "❌ `/outofstock` — Out of stock items\n"
            "📂 `/category Mobile` — Category filter\n"
            "📊 `/summary` — Full dashboard\n"
            "💎 `/top10` — Highest value items\n\n"
            "💡 _Bina command ke naam type karo — search hoga!_\n"
            "🔔 _Sheet update hote hi auto-alert aayega!_"
        )
    elif text.startswith("/stock "):
        tg_send(chat_id, cmd_stock(text[7:]))
    elif text == "/stock":
        tg_send(chat_id, "❓ Usage: `/stock Galaxy S24` ya `/stock SAM-M001`")
    elif text == "/low":
        tg_send(chat_id, cmd_low())
    elif text == "/outofstock":
        tg_send(chat_id, cmd_outofstock())
    elif text.startswith("/category "):
        tg_send(chat_id, cmd_category(text[10:]))
    elif text == "/category":
        tg_send(chat_id, "❓ Usage: `/category Mobile`")
    elif text == "/summary":
        tg_send(chat_id, cmd_summary())
    elif text == "/top10":
        tg_send(chat_id, cmd_top10())
    elif text and not text.startswith("/"):
        # Free text = stock search
        tg_send(chat_id, cmd_stock(text))
    else:
        tg_send(chat_id, "❓ Command samajh nahi aaya. `/help` type karo.")

# ─── Polling Loop ────────────────────────────────────────────────────

def poll():
    offset = None
    print("[BOT] Telegram polling started...")
    while True:
        try:
            params = {"timeout": 20, "allowed_updates": ["message"]}
            if offset:
                params["offset"] = offset
            updates = tg_get("getUpdates", params).get("result", [])
            for upd in updates:
                offset = upd["update_id"] + 1
                if "message" in upd:
                    handle(upd["message"])
        except Exception as e:
            print(f"[Poll Error] {e}")
            time.sleep(5)

# ─── Alert Monitor Loop ──────────────────────────────────────────────

def monitor():
    print(f"[ALERT] Monitoring started — checking every {CHECK_INTERVAL_SECONDS}s")
    while True:
        try:
            alerts = check_alerts()
            for alert in alerts:
                print(f"[ALERT] {alert['type']} — {alert['product']['name']}")
                broadcast(format_alert(alert))
        except Exception as e:
            print(f"[Monitor Error] {e}")
        time.sleep(CHECK_INTERVAL_SECONDS)

# ─── Entry Point ─────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("  Samsung Stock Alert Bot — Starting...")
    print("=" * 50)

    me = tg_get("getMe")
    if not me.get("ok"):
        print("[ERROR] Bot token invalid hai! Check settings.py")
        sys.exit(1)

    bot_info = me["result"]
    print(f"[BOT] Connected: @{bot_info['username']} ✅")
    print(f"[CONFIG] Check interval: {CHECK_INTERVAL_SECONDS}s")
    print(f"[CONFIG] Authorized users: {AUTHORIZED_USERS or 'OPEN (sabko allow)'}")
    print()

    # Alert monitoring — alag thread me
    threading.Thread(target=monitor, daemon=True).start()

    # Message polling — main thread
    poll()
