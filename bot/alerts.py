import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sheets.reader import get_sheet_data, parse_stock
from config.settings import GOOGLE_SHEET_ID, SHEET_NAME

_prev_state = {}  # {product_id: stock} — pichli state yaad rakhta hai

def check_alerts():
    """
    Sheet check karo aur jo bhi stock change hua ho — alert return karo.
    Returns: list of alert dicts
    """
    rows     = get_sheet_data(GOOGLE_SHEET_ID, SHEET_NAME)
    products = parse_stock(rows)
    alerts   = []

    for p in products:
        pid   = p["id"]
        stock = p["stock"]
        prev  = _prev_state.get(pid)

        if prev is None:
            # Pehli baar check — sirf already critical items alert karo
            _prev_state[pid] = stock
            if stock == 0:
                alerts.append({"type": "OUT_OF_STOCK", "product": p})
            elif stock <= p["threshold"]:
                alerts.append({"type": "LOW_STOCK", "product": p})
            continue

        if stock != prev:
            if stock == 0:
                alerts.append({"type": "OUT_OF_STOCK", "product": p})
            elif stock <= p["threshold"] and prev > p["threshold"]:
                # Abhi LOW hua
                alerts.append({"type": "LOW_STOCK", "product": p})
            elif stock > p["threshold"] and prev <= p["threshold"]:
                # Restock ho gaya
                alerts.append({"type": "RESTOCKED", "product": p})

        _prev_state[pid] = stock

    return alerts

def format_alert(alert):
    """Alert ko Telegram message me convert karo"""
    p    = alert["product"]
    kind = alert["type"]

    if kind == "OUT_OF_STOCK":
        return (
            f"🚨 *OUT OF STOCK ALERT*\n\n"
            f"📦 *{p['name']}*\n"
            f"🆔 `{p['id']}` | 📂 {p['category']}\n"
            f"❌ *0 units remaining*\n\n"
            f"⚡ _Immediate reorder required!_"
        )
    elif kind == "LOW_STOCK":
        return (
            f"⚠️ *LOW STOCK ALERT*\n\n"
            f"📦 *{p['name']}*\n"
            f"🆔 `{p['id']}` | 📂 {p['category']}\n"
            f"📉 *{p['stock']} units* remaining (min: {p['threshold']})\n\n"
            f"⚡ _Please reorder soon!_"
        )
    elif kind == "RESTOCKED":
        return (
            f"✅ *RESTOCK UPDATE*\n\n"
            f"📦 *{p['name']}*\n"
            f"🆔 `{p['id']}` | 📂 {p['category']}\n"
            f"📈 *{p['stock']} units* now available\n\n"
            f"👍 _Stock level restored!_"
        )
