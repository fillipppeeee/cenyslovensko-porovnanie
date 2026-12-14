"""Doplní page_data.json o analýzu celého dňa Cien Slovensko po našich 76 podkategóriách."""
import gzip, json, statistics, sys, collections
# použitie: python3 build_full.py <current-day.json.gz> <page_data.json>  (page_data.json sa doplní na mieste)
full = json.load(gzip.open(sys.argv[1], 'rt'))
pd = json.load(open(sys.argv[2]))
VN = {'31321828': 'Tesco', '31347037': 'Billa', '50020188': 'Terno', '35793783': 'Lidl', '36183181': 'Fresh Plus', '35790164': 'Kaufland'}
rows = [p for c in full['cats'].values() for p in c['products']]

# --- 76 podkategórií (qwen_classifier/models.py) ---
S = [
 ('maso', 'Mäso', [('hydina','Hydina'),('bravcove_maso','Bravčové mäso'),('hovadzie_maso','Hovädzie mäso'),('kralicie_maso','Králičie mäso'),('divina','Divina'),('jahnacie_kozlacie_maso','Jahňacie a kozľacie'),('mlete_maso_burgery','Mleté mäso a burgery'),('masove_polotovary','Mäsové polotovary'),('ostatne_maso','Ostatné mäso')]),
 ('masove_vyrobky', 'Mäsové výrobky', [('slaniny','Slaniny'),('parky','Párky'),('klobasy_spekaciky','Klobásy a špekáčiky'),('salamy','Salámy'),('sunky','Šunky'),('udene_maso','Údené mäso'),('zabijackove_speciality','Zabíjačkové špeciality'),('pastety_natierky','Paštéty a nátierky'),('ostatne_masove_vyrobky','Ostatné mäsové výrobky')]),
 ('mliecne_vyrobky', 'Mliečne výrobky', [('mlieko','Mlieko'),('mliecne_napoje','Mliečne nápoje'),('jogurty','Jogurty'),('mliecne_dezerty','Mliečne dezerty'),('syry','Syry'),('tvaroh','Tvaroh'),('smotana','Smotana'),('maslo_tuky','Maslo a tuky'),('rastlinne_alternativy','Rastlinné alternatívy'),('vajcia','Vajcia'),('ostatne_mliecne_vyrobky','Ostatné mliečne')]),
 ('pekaren', 'Pekáreň', [('chlieb','Chlieb'),('slane_pecivo','Slané pečivo'),('sladke_pecivo','Sladké pečivo'),('ostatne_pecivo','Ostatné pečivo')]),
 ('ovocie_zelenina', 'Ovocie a zelenina', [('ovocie','Ovocie'),('zelenina','Zelenina'),('zemiaky','Zemiaky'),('bylinky','Bylinky'),('ostatne_ovocie_zelenina','Ostatné')]),
 ('mrazene', 'Mrazené', [('mrazena_zelenina_ovocie','Mrazená zelenina a ovocie'),('mrazene_hotove_jedla','Mrazené hotové jedlá'),('zmrzlina','Zmrzlina'),('ostatne_mrazene','Ostatné mrazené')]),
 ('napoje', 'Nápoje', [('vody','Vody'),('mineralne_vody','Minerálne vody'),('limonady','Limonády'),('ladove_caje','Ľadové čaje'),('dzusy','Džúsy'),('energeticke_napoje','Energetické nápoje'),('ostatne_napoje','Ostatné nápoje')]),
 ('kava_caj', 'Káva a čaj', [('kava','Káva'),('caj','Čaj'),('ostatne_kava_caj','Ostatné')]),
 ('trvanlive_potraviny', 'Trvanlivé potraviny', [('muka_krupica','Múka a krupica'),('cestoviny','Cestoviny'),('ryza','Ryža'),('strukoviny','Strukoviny'),('cukor_sladidla','Cukor a sladidlá'),('oleje','Oleje'),('octy','Octy'),('cerealie','Cereálie a vločky'),('ostatne_trvanlive','Ostatné trvanlivé')]),
 ('ochucovadla', 'Ochucovadlá', [('korenie','Korenie'),('kecup','Kečup'),('horcica','Horčica'),('dresingy','Dresingy'),('majoneza','Majonéza'),('ostatne_ochucovadla','Ostatné')]),
 ('sladke_natierky', 'Sladké nátierky', [('dzemy','Džemy'),('med','Med'),('orieskove_cokoladove_natierky','Orieškové a čokoládové'),('ostatne_sladke_natierky','Ostatné')]),
 ('sladkosti', 'Sladkosti', [('cokolada','Čokoláda'),('cukriky','Cukríky'),('susienky','Sušienky'),('ostatne_sladkosti','Ostatné')]),
 ('ine', 'Iné', [('ine','Iné')]),
]
assert sum(len(x[2]) for x in S) == 76
# typ Cien Slovensko -> naša podkategória (tak, ako by ho zaradil Qwen)
TMAP = {}
for sub, ts in {
  'chlieb': 'a b', 'slane_pecivo': 'c d', 'mlieko': 't u w v x', 'syry': 'y z aa ab', 'maslo_tuky': 'ac ad', 'vajcia': 'ae af',
  'jogurty': 'bm bn', 'smotana': 'bp bs bq bt', 'bravcove_maso': 'h i j k', 'hovadzie_maso': 'l m n o', 'hydina': 'p q r s',
  'salamy': 'ce cf', 'sunky': 'cg ch ci', 'ovocie': 'ag ah bi bj', 'zemiaky': 'ai', 'zelenina': 'ax ay az ba bb bc bd be bf bg bh',
  'muka_krupica': 'e f g', 'cukor_sladidla': 'aj ak', 'strukoviny': 'al am', 'ryza': 'an', 'cerealie': 'bv bw bx by',
  'cestoviny': 'ao ap ar as au av aq at aw', 'oleje': 'bk bl', 'rastlinne_alternativy': 'bo br bu bz ca cb cc cd'}.items():
    for t in ts.split(): TMAP[t] = sub
assert len(TMAP) == 87, len(TMAP)
# suroviny pre podkategórie, ktoré Ceny Slovensko priamo nemajú
INP = {'mlete_maso_burgery': 'bravcove hovadzie', 'masove_polotovary': 'bravcove kuracie', 'slaniny': 'bravcove', 'parky': 'bravcove hovadzie kuracie',
       'klobasy_spekaciky': 'bravcove hovadzie', 'udene_maso': 'bravcove', 'zabijackove_speciality': 'bravcove', 'pastety_natierky': 'bravcove kuracie',
       'mliecne_napoje': 'mlieko', 'mliecne_dezerty': 'mlieko', 'tvaroh': 'mlieko', 'majoneza': 'olej vajcia', 'dresingy': 'olej vajcia',
       'kecup': 'cukor', 'dzemy': 'cukor', 'orieskove_cokoladove_natierky': 'cukor olej'}
# kategória Košíka zo zoznamu na zber -> podkategória (počet „N produktov“ 14. 12. 2026)
KOS = {'hydina': ('Hydina', 81), 'bravcove_maso': ('Bravčové mäso', 102), 'hovadzie_maso': ('Hovädzie mäso', 110), 'kralicie_maso': ('Králičie mäso', 3),
       'divina': ('Divina', 20), 'jahnacie_kozlacie_maso': ('Jahňacie a kozľacie mäso', 1), 'mlete_maso_burgery': ('Mleté mäso a burgery', 14),
       'masove_polotovary': ('Mäsové polotovary', 1), 'slaniny': ('Slaniny', 30), 'parky': ('Párky', 43), 'klobasy_spekaciky': ('Párky, klobásy, špekáčiky bez Párkov', 51),
       'salamy': ('Salámy', 129), 'sunky': ('Šunky', 109), 'udene_maso': ('Údené šunky a špeciality', 16), 'zabijackove_speciality': ('Zabíjačkové špeciality', 12),
       'pastety_natierky': ('Paštéty a foie gras, Mäsové nátierky', 59), 'mlieko': ('Mlieko a mliečne nápoje', 187), 'mliecne_napoje': ('Mlieko a mliečne nápoje', 0),
       'jogurty': ('Jogurty a mliečne dezerty', 267), 'mliecne_dezerty': ('Jogurty a mliečne dezerty', 0), 'syry': ('Syry', 453), 'tvaroh': ('Tvarohy', 27),
       'smotana': ('Smotany a šľahačky', 80), 'maslo_tuky': ('Maslo', 23), 'rastlinne_alternativy': ('Rastlinné alternatívy', 93), 'majoneza': ('Majonézy', 15),
       'vody': ('Vody', 224), 'mineralne_vody': ('Minerálne', 124), 'limonady': ('Limonády a ľadové čaje', 253), 'ladove_caje': ('Limonády a ľadové čaje', 0),
       'dzusy': ('Džúsy a ovocné nápoje', 208), 'energeticke_napoje': ('Energetické', 73), 'kava': ('Káva', 369), 'caj': ('Čaje', 257),
       'muka_krupica': ('Múky a krupice', 56), 'cestoviny': ('Cestoviny a kuskus', 237), 'cukor_sladidla': ('Cukor a sladidlá', 49), 'oleje': ('Oleje a octy', 128),
       'octy': ('Oleje a octy', 0), 'ryza': ('Ryža', 43), 'strukoviny': ('Strukoviny', 38), 'cerealie': ('Cereálie', 50), 'korenie': ('Korenie a ochucovadlá', 360),
       'kecup': ('Kečupy', 25), 'horcica': ('Horčice', 29), 'dresingy': ('Dresingy', 27), 'dzemy': ('Džemy a marmelády', 56), 'med': ('Medy', 18),
       'orieskove_cokoladove_natierky': ('Sladké nátierky', 32)}

def shelf(x):  # cena, ktorú zákazník dnes zaplatí
    return x['promoPrice'] if x.get('promoPrice') is not None and x['promoPrice'] < x['price'] else x['price']

# --- typy: prepočet z celého dňa ---
by_type = collections.defaultdict(list)
for p in rows: by_type[p['productDetails']['productType']].append(p)
for tid, ps in by_type.items():
    ups = [min(x['unitPrice'] for x in p['prices'] if x.get('unitPrice')) for p in ps if any(x.get('unitPrice') for x in p['prices'])]
    q = statistics.quantiles(ups, n=4) if len(ups) >= 2 else [ups[0]] * 3
    t = pd['types'][tid]
    t.update(n=len(ps), min=round(min(ups), 2), max=round(max(ups), 2), med=round(statistics.median(ups), 2), q1=round(q[0], 2), q3=round(q[2], 2),
             promo=sum(1 for p in ps if any(x.get('promoPrice') is not None and x['promoPrice'] < x['price'] for x in p['prices'])),
             sk=sum(1 for p in ps if 'SVK' in (p['productDetails'].get('countrySpecifications') or {}).get('origin', [])),
             rec=len({x['branchId'].split('_')[-1] for p in ps for x in p['prices']}) and sum(len({x['branchId'].split('_')[-1] for x in p['prices']}) for p in ps),
             sub76=TMAP[tid])
    t.pop('vendors', None)

# --- záznamy obchod × výrobok ---
rec = []  # (key, type, vendor, [shelf per branch], [regular per branch], promo?)
for p in rows:
    g = collections.defaultdict(list)
    for x in p['prices']: g[x['branchId'].split('_')[-1]].append(x)
    for co, xs in g.items():
        rec.append(dict(key=p['productKey'], t=p['productDetails']['productType'], v=VN[co], shelf=[shelf(x) for x in xs],
                        reg=[x['price'] for x in xs], promo=any(x.get('promoPrice') is not None and x['promoPrice'] < x['price'] for x in xs), br=len(xs)))
assert len(rec) == 1740, len(rec)
VORD = ['Kaufland', 'Billa', 'Tesco', 'Fresh Plus', 'Terno', 'Lidl']
branches = collections.Counter()
for p in rows:
    for b in {x['branchId'] for x in p['prices']}: pass
allbr = collections.defaultdict(set)
for p in rows:
    for x in p['prices']: allbr[VN[x['branchId'].split('_')[-1]]].add(x['branchId'])
shops_per = collections.Counter(len({x['branchId'].split('_')[-1] for x in p['prices']}) for p in rows)
vend = []
for v in VORD:
    rs = [r for r in rec if r['v'] == v]
    only = sum(1 for r in rs if shops_per and len({x['branchId'].split('_')[-1] for x in next(p for p in rows if p['productKey'] == r['key'])['prices']}) == 1)
    vend.append(dict(v=v, rec=len(rs), only=only, br=len(allbr[v]), promo=round(sum(r['promo'] for r in rs) / len(rs) * 100),
                     vary=round(sum(1 for r in rs if len(set(r['reg'])) > 1) / len(rs) * 100)))

# --- rovnaký výrobok vo viacerých reťazcoch ---
byk = collections.defaultdict(list)
for r in rec: byk[r['key']].append(r)
multi = {k: rs for k, rs in byk.items() if len(rs) >= 2}
same = {v: dict(n=0, win=0, prem=[]) for v in VORD}
examples = []
for k, rs in multi.items():
    best = min(min(r['shelf']) for r in rs)
    for r in rs:
        m = min(r['shelf']); s = same[r['v']]; s['n'] += 1
        if abs(m - best) < 0.005: s['win'] += 1
        s['prem'].append((m / best - 1) * 100)
    lo, hi = min(min(r['shelf']) for r in rs), max(min(r['shelf']) for r in rs)
    p0 = next(p for p in rows if p['productKey'] == k)
    if TMAP[p0['productDetails']['productType']] in KOS or True:
        examples.append(dict(name=p0['productDetails']['productName'], t=p0['productDetails']['productType'], shops=len(rs), lo=lo, hi=hi,
                             d=round((hi / lo - 1) * 100), by={r['v']: min(r['shelf']) for r in rs}))
same_out = [dict(v=v, n=s['n'], win=s['win'], prem=round(statistics.mean(s['prem']), 1) if s['prem'] else None) for v, s in same.items()]
examples.sort(key=lambda e: (-e['shops'], -e['d']))
gaps = [e['d'] for e in examples]

# --- podkategórie ---
subs = []
for cat, cname, items in S:
    for sid, label in items:
        ts = [t for t, s in TMAP.items() if s == sid]
        ps = [p for t in ts for p in by_type[t]]
        rs = [r for r in rec if r['t'] in ts]
        status = 'cs' if ts else ('input' if sid in INP else ('rest' if sid.startswith('ostatne') or sid == 'ine' else 'none'))
        ups = [min(x['unitPrice'] for x in p['prices'] if x.get('unitPrice')) for p in ps if any(x.get('unitPrice') for x in p['prices'])]
        subs.append(dict(cat=cat, cname=cname, id=sid, label=label, status=status, types=ts, inputs=INP.get(sid, '').split(), kos=KOS.get(sid),
                         n=len(ps), rec=len(rs), vend={v: sum(1 for r in rs if r['v'] == v) for v in VORD},
                         promo=round(sum(r['promo'] for r in rs) / len(rs) * 100) if rs else None,
                         sk=round(sum(1 for p in ps if 'SVK' in (p['productDetails'].get('countrySpecifications') or {}).get('origin', [])) / len(ps) * 100) if ps else None))

pd['full'] = dict(products=len(rows), records=len(rec), branches=sum(len(b) for b in allbr.values()), requests=17,
                  shops_per=sorted(shops_per.items()), vend=vend, same=same_out, multi=len(multi),
                  gap_med=statistics.median(gaps), gap_q3=statistics.quantiles(gaps, n=4)[2], gap20=sum(1 for g in gaps if g >= 20),
                  examples=examples[:8])
pd['subs'] = subs
json.dump(pd, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))

# kontrolný výpis
print('výrobky', len(rows), 'záznamy', len(rec), 'predajne', pd['full']['branches'])
for v in vend: print(v)
for s in same_out: print(s)
print('multi', len(multi), 'gap med', pd['full']['gap_med'], 'q3', pd['full']['gap_q3'], '>=20%', pd['full']['gap20'])
for e in examples[:8]: print(e)
st = collections.Counter(s['status'] for s in subs); print(st)
col = [s for s in subs if s['kos']]
print('Košík podkateg.', len(col), collections.Counter(s['status'] for s in col))
print('CS mimo Košíka', [(s['label'], s['n']) for s in subs if s['status'] == 'cs' and not s['kos']])
for s in subs:
    if s['status'] == 'cs': print(s['label'], s['n'], s['rec'], s['promo'], s['sk'], s['kos'])
