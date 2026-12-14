import json, urllib.request, urllib.parse, statistics, time, collections
A="https://api.cenyslovensko.sk"
V={"31321828":"Tesco","31347037":"Billa","50020188":"Terno","35793783":"Lidl","36183181":"Fresh","35790164":"Kaufland"}
T={"ac":"maslo 80%","u":"mlieko 1,5%","c":"rozok","ae":"vajcia podst.","aj":"cukor kryst.","g":"muka hladka","bk":"slnecnic. olej","r":"kur. prsia","ai":"zemiaky","bj":"banany","a":"chlieb","y":"eidam blok 30%"}
def get(path,**q):
    url=A+path+"?"+urllib.parse.urlencode(q)
    r=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    t=time.time()
    with urllib.request.urlopen(r,timeout=60) as f: b=f.read()
    return json.loads(b), len(b), time.time()-t
tot=0
print(f"{'typ':15}{'prod':>5}{'cien':>7}{'KB':>7}{'s':>5}  min jednotkova cena podla retazca (EUR/jedn.)")
for tid,name in T.items():
    d,n,dt=get("/api/product-prices/current-day",typeId=tid,page=0,size=200)
    c=d["content"]; np=sum(len(p["prices"]) for p in c); tot+=np
    best={}
    for p in c:
        ups=[x["unitPrice"] for x in p["prices"] if x.get("unitPrice")]
        if ups:
            v=V.get(p["companyId"],p["companyId"]); m=min(ups)
            if v not in best or m<best[v][0]: best[v]=(m,p["productDetails"]["productName"].strip()[:28])
    print(f"{name:15}{d['count']:>5}{np:>7}{n/1024:>7.0f}{dt:>5.1f}  "+"  ".join(f"{v}:{b[0]:.2f}" for v,b in sorted(best.items(),key=lambda x:x[1][0])))
    if tid=="ac":
        json.dump(d,open("maslo_full.json","w"),ensure_ascii=False)
        for v,b in sorted(best.items(),key=lambda x:x[1][0]): print("      ",v,b)
    time.sleep(0.5)
print("spolu cenovych zaznamov:",tot)
