# Samsung Stock Alert Bot 🤖

## Folder Structure
```
samsung-stock-alert/
├── main.py                 ← Yahi chalana hai: python main.py
├── config/
│   └── settings.py         ← Token, Sheet ID, Users — yahi edit karo
├── bot/
│   ├── commands.py         ← /stock /low /summary etc.
│   └── alerts.py           ← Auto alert logic
├── sheets/
│   └── reader.py           ← Google Sheet se data fetch
└── logs/                   ← Log files
```

## Setup Steps

### Step 1 — Google Sheet Share Karo
1. Apni Google Sheet kholo
2. Share button → "Anyone with the link" → Viewer
3. Sheet URL se ID copy karo:
   `https://docs.google.com/spreadsheets/d/**YAHAN_SE_COPY_KARO**/edit`

### Step 2 — settings.py Update Karo
```python
GOOGLE_SHEET_ID = "paste_karo_yahan"
AUTHORIZED_USERS = [123456789]  # Apna Telegram User ID
```

### Step 3 — Apna Telegram User ID Lo
Telegram me `@userinfobot` ko message karo → ID mil jaayegi

### Step 4 — Bot Chalao
```bash
cd samsung-stock-alert
python main.py
```

## Bot Commands
| Command | Kaam |
|---------|------|
| `/stock Galaxy S24` | Stock check by naam |
| `/stock SAM-M001` | Stock check by ID |
| `/low` | Saare low stock items |
| `/outofstock` | Saare out of stock items |
| `/category Mobile` | Category filter |
| `/summary` | Full dashboard |
| `/top10` | Top 10 highest value |

## Real-Time Alerts
Sheet me koi bhi stock value change karo → 30 seconds me Telegram alert!

## Requirements
- Python 3.8+
- Koi extra install nahi — pure standard library!
