import urllib.request, urllib.parse, csv, io

SHEET_ID = "1mJbMcSt0iNQbzBg9k_-e1XOraybmwaWZMvnMqd-SSYQ"
SHEET_NAME = "Inventory Tracker"

print("Fetching sheet...")
encoded = urllib.parse.quote(SHEET_NAME)
url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded}"

req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=10) as r:
    raw = r.read().decode("utf-8")

lines = raw.splitlines()

# Sahi header line dhundo
header_idx = 0
for i, line in enumerate(lines):
    if "Product ID" in line and "Category" in line:
        header_idx = i
        print(f"Header found at line {i}: {line[:80]}")
        break

clean_csv = "\n".join(lines[header_idx:])
rows = list(csv.DictReader(io.StringIO(clean_csv)))

print(f"Total rows: {len(rows)}")
print("Columns:", list(rows[0].keys())[:4])
print()
for row in rows[:3]:
    print(row.get("Product ID"), "|", row.get("Current Stock"), "|", row.get("Status"))