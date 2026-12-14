import json, statistics, datetime as dt, sys
from collections import defaultdict
d = json.load(open(sys.argv[1]))
T = d['types']
D = lambda s: dt.date.fromisoformat(s)
# --- weekly-sampling miss analysis per type
def spells(series):
    # series: list of (date, value) sorted, daily; returns list of (start,end,value) runs
    out=[]; prev=None
    for day,v in series:
        v=round(v,2)
        if prev and v==prev[2] and (D(day)-D(prev[1])).days<=2:
            prev[1]=day
        else:
            if prev: out.append(prev)
            prev=[day,day,v]
    if prev: out.append(prev)
    return out
res={}
for tid,t in T.items():
    ch=0; avgm=0; prodn=0; nochange=0; missed=0; spl=0; short=0; days=0
    for key,h in t['hist'].items():
        s=sorted(h['s'])
        if len(s)<60: continue
        prodn+=1; days+=len(s)
        sp=spells(s)
        changes=len(sp)-1; ch+=changes
        if changes==0: nochange+=1
        # interior spells (not first/last) – can they be missed by weekly sampling?
        best=None; tot_m=0
        for off in range(7):
            m=0
            for a,b,v in sp[1:-1]:
                da,db=D(a),D(b)
                # sampled days: day0+off+7k
                d0=D(s[0][0])
                seen=any(((da+dt.timedelta(i))-d0).days%7==off for i in range((db-da).days+1))
                if not seen: m+=1
            best=m if best is None else min(best,m)  # best weekday
            tot_m+=m
        inter=len(sp)-2 if len(sp)>2 else 0
        spl+=inter; missed+=best; avgm+=tot_m/7
        short+=sum(1 for a,b,v in sp[1:-1] if (D(b)-D(a)).days+1<7)
    res[tid]=dict(avgmissed=round(avgm,2), prod=prodn, changes=ch, nochange=nochange, spells=spl, missed=missed, short=short, days=days)
# --- weekly series (median of product unit prices per ISO week)
def weekly(t):
    wk=defaultdict(list)
    for h in t['hist'].values():
        per=defaultdict(list)
        for day,v in h['s']:
            y,w,_=D(day).isocalendar(); per[(y,w)].append(v)
        for k,vs in per.items(): wk[k].append(statistics.mean(vs))
    out=[]
    for (y,w),vs in sorted(wk.items()):
        monday=dt.date.fromisocalendar(y,w,1).isoformat()
        out.append([monday, round(statistics.median(vs),3), len(vs)])
    return out
series={tid:weekly(t) for tid,t in T.items()}
json.dump(dict(miss=res, series=series), open(sys.argv[2],'w'), ensure_ascii=False)
tot=defaultdict(int)
for tid,r in res.items():
    for k,v in r.items(): tot[k]+=v
    print(tid, T[tid]['name'][:30], r)
print(dict(tot))
