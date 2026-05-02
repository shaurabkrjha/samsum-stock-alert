import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sheets.reader import get_sheet_data, parse_stock
from config.settings import GOOGLE_SHEET_ID, SHEET_NAME

def _get():
    return parse_stock(get_sheet_data(GOOGLE_SHEET_ID, SHEET_NAME))

STATUS_EMOJI = {"OK": "✅", "LOW STOCK": "⚠️", "OUT OF STOCK": "❌"}

def cmd_stock(query):
    """/stock Galaxy S24  ya  /stock SAM-M001"""
    q = query.strip().lower()
    found = [
        p for p in _get()
        if q in p["name"].lower() or q in p["id"].lower() or q in p["model"].lower()
    ]
    if not found:
        return f"❌ *'{query}'* ka koi product nahi mila.\n_Try: /stock Galaxy S24_"

    lines = []
    for p in found[:5]:
        e = STATUS_EMOJI.get(p["status"], "❓")
        lines.append(
            f"{e} *{p['name']}*\n"
            f"   🆔 `{p['id']}` | Stock: *{p['stock']}* | Min: {p['threshold']}\n"
            f"   💰 ₹{p['price']:,}"
        )
    return "🔍 *Stock Result*\n\n" + "\n\n".join(lines)

def cmd_low():
    """Saare low stock items"""
    low = [p for p in _get() if 0 < p["stock"] <= p["threshold"]]
    if not low:
        return "✅ *Koi bhi product low stock me nahi hai!*"
    lines = [f"⚠️ *Low Stock — {len(low)} items*\n"]
    for p in low:
        lines.append(f"• *{p['name']}* — {p['stock']} units (min: {p['threshold']})\n  `{p['id']}`")
    return "\n".join(lines)

def cmd_outofstock():
    """Saare out of stock items"""
    out = [p for p in _get() if p["stock"] == 0]
    if not out:
        return "✅ *Koi bhi product out of stock nahi hai!*"
    lines = [f"🚨 *Out of Stock — {len(out)} items*\n"]
    for p in out:
        lines.append(f"• *{p['name']}*\n  `{p['id']}` | {p['category']}")
    return "\n".join(lines)

def cmd_category(cat_query):
    """Category ke saare products"""
    q = cat_query.strip().lower()
    found = [p for p in _get() if q in p["category"].lower()]
    if not found:
        return (
            f"❌ *'{cat_query}'* category nahi mili.\n\n"
            f"Available: Mobile, Tablet, Laptop, Audio, Wearable, "
            f"TV & Display, Home Appliance, Air Conditioner, Monitor, Accessories"
        )
    lines = [f"📂 *{cat_query.title()} — {len(found)} products*\n"]
    for p in found:
        e = STATUS_EMOJI.get(p["status"], "❓")
        lines.append(f"{e} {p['name']} — *{p['stock']}* units | `{p['id']}`")
    return "\n".join(lines)

def cmd_summary():
    """Full dashboard summary"""
    products = _get()
    ok  = sum(1 for p in products if p["status"] == "OK")
    low = sum(1 for p in products if p["status"] == "LOW STOCK")
    out = sum(1 for p in products if p["status"] == "OUT OF STOCK")
    val = sum(p["stock"] * p["price"] for p in products)

    cats = {}
    for p in products:
        cats.setdefault(p["category"], {"n": 0, "s": 0})
        cats[p["category"]]["n"] += 1
        cats[p["category"]]["s"] += p["stock"]

    cat_txt = "\n".join(
        f"  • {c}: {v['n']} products, {v['s']} units"
        for c, v in sorted(cats.items())
    )
    return (
        f"📊 *STOCK SUMMARY*\n\n"
        f"📦 Total: *{len(products)}* | ✅ OK: *{ok}* | ⚠️ Low: *{low}* | ❌ Out: *{out}*\n"
        f"💰 Total Value: *₹{val:,}*\n\n"
        f"📂 *By Category:*\n{cat_txt}"
    )

def cmd_top10():
    """Top 10 highest value items"""
    ranked = sorted(_get(), key=lambda p: p["stock"] * p["price"], reverse=True)[:10]
    lines  = ["💎 *Top 10 — Highest Stock Value*\n"]
    for i, p in enumerate(ranked, 1):
        val = p["stock"] * p["price"]
        lines.append(
            f"{i}. *{p['name']}*\n"
            f"   {p['stock']} × ₹{p['price']:,} = *₹{val:,}*"
        )
    return "\n".join(lines)
