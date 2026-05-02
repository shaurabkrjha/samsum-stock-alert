import urllib.request, urllib.parse, csv, io

def get_sheet_data(sheet_id, sheet_name="Inventory Tracker"):
    encoded = urllib.parse.quote(sheet_name)
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={encoded}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            raw = r.read().decode("utf-8")
        lines = raw.splitlines()
        header_idx = 0
        for i, line in enumerate(lines):
            if "Product ID" in line and "Category" in line:
                header_idx = i
                break
        clean_csv = "\n".join(lines[header_idx:])
        return list(csv.DictReader(io.StringIO(clean_csv)))
    except Exception as e:
        print(f"[Sheet Error] {e}")
        return []

def parse_stock(rows):
    products = []
    for row in rows:
        try:
            pid  = row.get("Product ID", "").strip()
            name = row.get("Product Name", "").strip()
            if not pid or not name:
                continue
            def clean(k):
                return row.get(k, "0").strip().replace(",", "").replace("₹", "") or "0"
            products.append({
                "id":        pid,
                "name":      name,
                "category":  row.get("Category", "").strip(),
                "model":     row.get("Model Number", "").strip(),
                "stock":     int(float(clean("Current Stock"))),
                "threshold": int(float(clean("Min Threshold"))),
                "status":    row.get("Status", "").strip(),
                "price":     int(float(clean("Unit Price (INR)"))),
            })
        except Exception as e:
            print(f"[Parse Error] {e}")
    return products