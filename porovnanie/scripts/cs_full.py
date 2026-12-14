"""Celý dnešný deň z Cien Slovensko po kategóriách (pravidlá z docs/cenyslovensko-api.md)."""
import gzip, json, sys, time, urllib.request
OUT = sys.argv[1]
API = "https://api.cenyslovensko.sk/api"
def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "Mozilla/5.0 (student project)", "Accept": "application/json"})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            print("retry", path, e, file=sys.stderr); time.sleep(3)
    raise SystemExit("failed " + path)
hier = get("/product-category/product-menu/hierarchy"); time.sleep(1)
vendors = get("/vendor"); time.sleep(1)
data = {"hier": hier, "vendors": vendors, "cats": {}}
for c in hier:
    cid = c["id"]; prods = {}; rows = []; page = 0; count = None
    while True:
        d = get(f"/product-prices/current-day?categoryId={cid}&page={page}&size=150&orderBy=name&sortOrder=asc")
        count = d["count"]
        for p in d["content"]: prods[p["productKey"]] = p; rows.append(p)
        print(c["categoryName"], page, len(prods), "/", count, file=sys.stderr)
        page += 1
        if len(rows) >= count or page * 150 >= count + 150: break
        time.sleep(1)
    data["cats"][str(cid)] = {"count": count, "products": rows, "unique": len(prods)}
    time.sleep(1)
with gzip.open(OUT, "wt", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False)
print("total", sum(len(v["products"]) for v in data["cats"].values()), file=sys.stderr)
