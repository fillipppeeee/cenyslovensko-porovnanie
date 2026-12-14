import json, time, statistics, urllib.request, sys, os
from collections import defaultdict
OUT = sys.argv[1]
API = "https://api.cenyslovensko.sk"
def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "Mozilla/5.0 (cenyslovensko-api-tester)", "Accept": "application/json"})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except Exception as e:
            print("retry", path, e, file=sys.stderr); time.sleep(2)
    return None
hier = get("/api/product-category/product-menu/hierarchy")
types = {}
for c in hier:
    for s in c["subcategories"] if "subcategories" in c else c.get("children", []):
        for t in s.get("types") or s.get("children") or []:
            types[t["id"]] = dict(name=t["typeName"].strip(), cat=c["categoryName"], sub=s["subcategoryName"])
print(len(types), "types", file=sys.stderr)
VENDORS = {v["companyId"]: v.get("name") or v.get("vendorName") for v in get("/api/vendor")}
def qty(det):
    u, p = (det.get("unit") or "").lower(), det.get("packageSize") or 0
    if not p: return None
    return {"kg": p, "g": p/1000, "l": p, "ml": p/1000}.get(u, p if u in ("ks",) else None)
res = {"date": time.strftime("%Y-%m-%d"), "vendors": VENDORS, "types": {}}
for tid, t in types.items():
    prods, page = [], 0
    while True:
        d = get(f"/api/product-prices/current-day?typeId={tid}&page={page}&size=100")
        if not d: break
        prods += d["content"]
        if len(prods) >= d["count"] or not d["content"]: break
        page += 1
    keys = set(); byv = defaultdict(int); ups = []; promo = 0; sk = 0; rows = 0; units = defaultdict(int)
    plist = []
    for p in prods:
        det = p["productDetails"]; keys.add(p["productKey"]); byv[VENDORS.get(p["companyId"], p["companyId"])] += 1; rows += 1
        u = [x["unitPrice"] for x in p["prices"] if x.get("unitPrice")]
        if u: ups.append(min(u))
        if any(x.get("promoPrice") for x in p["prices"]): promo += 1
        if "SVK" in (det.get("countrySpecifications") or {}).get("origin", []): sk += 1
        units[det.get("unit")] += 1
        plist.append((p["productKey"], p["companyId"], det.get("productName"), qty(det), len(p["prices"])))
    q = statistics.quantiles(ups, n=4) if len(ups) >= 2 else [None]*3
    info = dict(t, rows=rows, products=len(keys), byVendor=dict(byv), promo=promo, sk=sk, units=dict(units),
                min=min(ups) if ups else None, max=max(ups) if ups else None, med=statistics.median(ups) if ups else None, q1=q[0], q3=q[2])
    # history sample: up to 6 products, spread over vendors, most branches first
    plist.sort(key=lambda x: -x[4]); seen = defaultdict(int); sample = []
    for x in plist:
        if x[3] and seen[x[1]] < 2 and len(sample) < 6: sample.append(x); seen[x[1]] += 1
    hist = {}
    for key, comp, name, qt, _ in sample:
        h = get(f"/api/product-prices/price-range-evolution?identifier={key}&companyIds={comp}&months=12") or []
        time.sleep(0.15)
        if h: hist[key] = dict(name=name, vendor=VENDORS.get(comp, comp), qty=qt, first=h[0]["date"], days=len(h),
                               s=[(x["date"], round(x["minPrice"]/qt, 3)) for x in h if x.get("minPrice")])
    info["hist"] = hist
    res["types"][tid] = info
    print(tid, t["name"], len(keys), "prod", info["med"], [v["first"] for v in hist.values()], file=sys.stderr)
    time.sleep(0.2)
json.dump(res, open(OUT, "w"), ensure_ascii=False)
