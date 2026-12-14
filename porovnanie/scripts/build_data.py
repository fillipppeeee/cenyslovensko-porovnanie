"""Zostaví dáta pre stránku porovnania (Ceny Slovensko vs. Košík) do jedného JSON."""
import json, statistics, sys, datetime as dt

cs = json.load(open(sys.argv[1]))
an = json.load(open(sys.argv[2]))
T = cs["types"]

# 46 kategórií z config/kosik_categories.json, počty "N produktov" z kosik.sk 14. 12. 2026
# level: direct = rovnaký druh tovaru je v Cenách Slovensko, input = CS má len surovinu, none = nič
# est = [zhody, výrobkov] na prvej stránke kategórie (odhad podielu)
K = [
 # skupina, id, názov, deň, počet, úroveň, typy CS, suroviny CS, odhad
 ("Mäso", "c3174", "Bravčové mäso", "fri", 102, "direct", "h i j k", "", [9, 30]),
 ("Mäso", "c3109", "Hydina", "fri", 81, "direct", "p q r s", "", [12, 29]),
 ("Mäso", "c3137", "Hovädzie mäso", "fri", 110, "direct", "l m n o", "", [6, 30]),
 ("Mäso", "c3276", "Mleté mäso a burgery", "fri", 14, "input", "", "bravcove hovadzie", None),
 ("Mäso", "c3283", "Mäsové polotovary", "fri", 1, "input", "", "bravcove kuracie", None),
 ("Mäso", "c3194", "Divina", "fri", 20, "none", "", "", None),
 ("Mäso", "c3136", "Králičie mäso", "fri", 3, "none", "", "", None),
 ("Mäso", "c3270", "Jahňacie a kozľacie mäso", "fri", 1, "none", "", "", None),
 ("Údeniny a lahôdky", "c3339", "Šunky", "fri", 109, "direct", "ci cg ch", "", [23, 30]),
 ("Údeniny a lahôdky", "c3357", "Salámy", "fri", 129, "direct", "ce cf", "bravcove hovadzie", [5, 30]),
 ("Údeniny a lahôdky", "c3349", "Párky, klobásy, špekáčiky", "fri", 94, "input", "", "bravcove hovadzie kuracie", None),
 ("Údeniny a lahôdky", "c3350", "Párky", "fri", 43, "input", "", "bravcove hovadzie kuracie", None),
 ("Údeniny a lahôdky", "c3365", "Slaniny", "fri", 30, "input", "", "bravcove", None),
 ("Údeniny a lahôdky", "c3342", "Údené šunky a špeciality", "fri", 16, "input", "", "bravcove", None),
 ("Údeniny a lahôdky", "c3477", "Zabíjačkové špeciality", "fri", 12, "input", "", "bravcove", None),
 ("Údeniny a lahôdky", "c3431", "Paštéty a foie gras", "sun", 55, "input", "", "bravcove kuracie", None),
 ("Údeniny a lahôdky", "c3425", "Mäsové nátierky", "fri", 4, "input", "", "bravcove kuracie", None),
 ("Mliečne", "c3590", "Syry", "sat", 453, "direct", "z y ab aa", "mlieko", [4, 30]),
 ("Mliečne", "c3561", "Jogurty a mliečne dezerty", "fri", 267, "direct", "bm bn", "mlieko", [7, 30]),
 ("Mliečne", "c3520", "Mlieko a mliečne nápoje", "fri", 187, "direct", "u w t v x", "", [21, 29]),
 ("Mliečne", "c3671", "Rastlinné alternatívy", "fri", 93, "direct", "bz cd cb ca cc bo br bu", "", [19, 30]),
 ("Mliečne", "c3652", "Smotany a šľahačky", "fri", 80, "direct", "bs bp bq bt", "mlieko", [13, 30]),
 ("Mliečne", "c3584", "Maslo", "fri", 23, "direct", "ac ad", "mlieko", [14, 23]),
 ("Mliečne", "c3636", "Tvarohy", "fri", 27, "input", "", "mlieko", None),
 ("Mliečne", "c3662", "Majonézy", "sun", 15, "input", "", "olej vajcia", None),
 ("Nápoje, káva, čaj", "c4522", "Limonády a ľadové čaje", "sat", 253, "none", "", "", None),
 ("Nápoje, káva, čaj", "c4487", "Vody", "sat", 224, "none", "", "", None),
 ("Nápoje, káva, čaj", "c4504", "Minerálne", "sat", 124, "none", "", "", None),
 ("Nápoje, káva, čaj", "c4546", "Džúsy a ovocné nápoje", "sat", 208, "none", "", "", None),
 ("Nápoje, káva, čaj", "c5018", "Energetické", "sat", 73, "none", "", "", None),
 ("Nápoje, káva, čaj", "c4924", "Káva", "sun", 369, "none", "", "", None),
 ("Nápoje, káva, čaj", "c4962", "Čaje", "sat", 257, "none", "", "", None),
 ("Trvanlivé", "c4000", "Cestoviny a kuskus", "sun", 237, "direct", "av ap ar au ao as aq at aw", "muka vajcia", [8, 30]),
 ("Trvanlivé", "c3968", "Oleje a octy", "fri", 128, "direct", "bk bl", "", [9, 30]),
 ("Trvanlivé", "c3868", "Múky a krupice", "sun", 56, "direct", "g e f", "", [11, 30]),
 ("Trvanlivé", "c4220", "Cereálie", "sun", 50, "direct", "bv bw bx by", "", [0, 30]),
 ("Trvanlivé", "c3883", "Cukor a sladidlá", "sun", 49, "direct", "aj ak", "", [4, 30]),
 ("Trvanlivé", "c3979", "Ryža", "sun", 43, "direct", "an", "", [3, 30]),
 ("Trvanlivé", "c3988", "Strukoviny", "sun", 38, "direct", "al am", "", [9, 30]),
 ("Ochucovadlá a nátierky", "c3911", "Korenie a ochucovadlá", "sun", 360, "none", "", "", None),
 ("Ochucovadlá a nátierky", "c4232", "Džemy a marmelády", "sun", 56, "input", "", "cukor", None),
 ("Ochucovadlá a nátierky", "c4229", "Sladké nátierky", "sun", 32, "input", "", "cukor olej", None),
 ("Ochucovadlá a nátierky", "c4408", "Horčice", "sun", 29, "none", "", "", None),
 ("Ochucovadlá a nátierky", "c4414", "Dresingy", "sun", 27, "input", "", "olej vajcia", None),
 ("Ochucovadlá a nátierky", "c4402", "Kečupy", "sun", 25, "input", "", "cukor", None),
 ("Ochucovadlá a nátierky", "c4246", "Medy", "sun", 18, "none", "", "", None),
]
assert len(K) == 46, len(K)

# Košík: skutočné ceny za kg/l z prvej stránky kategórie 14. 12. 2026, priradené k typu CS podľa názvu
KEX = {
 "ac": [["Aro Maslo 82 %", 6.36], ["Tami Tatranské maslo 82 %", 6.76], ["Babička Maslo 82 %", 9.16], ["Rajo Maslo z lahodnej smotany", 9.96], ["Koliba Tradičné maslo 82 %", 10.36], ["Agrofarma Gazdovské maslo", 13.56], ["Milko Bio maslo", 14.6]],
 "u": [["Aro mlieko UHT 1,5 %", 0.75], ["Tami Tatranské UHT 1,5 %", 1.09], ["Tami čerstvé 1,5 %", 1.09], ["Rajo UHT 1,5 %", 1.35], ["Rajo čerstvé 1,5 %", 1.39]],
 "w": [["Aro mlieko UHT 3,5 %", 0.92], ["Fine Life čerstvé 3,5 %", 1.09], ["Rajo plnotučné UHT 3,5 %", 1.49], ["Tami UHT 3,5 %", 1.49], ["Tami BIO čerstvé 3,6 %", 1.59], ["Agravital A2A2 3,5 %", 2.69]],
 "v": [["Fine Life UHT 1,5 % bezlaktózové", 1.25], ["Rajo Lakto free 1,5 %", 1.95]],
 "ci": [["Aro Dusená šunka štandard", 8.8], ["Fine Life Dusená šunka", 9.2], ["Fine Life Šunka od kosti", 15.9], ["Le & Co Šunka najvyššia akosť", 16.9], ["Fine Life Šunka najvyššej kvality", 17.5], ["Krásno Amálka", 18.5], ["Berto Šunka bravčová tradičná", 21.9], ["Berto Bertík šunka bravčová", 30.9]],
 "cg": [["Fine Life Kuracia prsná šunka", 12.9], ["Le & Co Kuracia šunka pre deti", 23.9]],
 "ch": [["Le & Co Morčacia šunka", 19.45], ["Berto Šunka morčacia tradičná", 19.9], ["Berger Morčacia šunka výberová", 26.9]],
 "ce": [["Aro Nitran saláma", 11.49], ["Baron Nitran saláma", 16.5]],
 "cf": [["Kmotr Malokarpatská saláma", 15.87], ["Baron Malokarpatská saláma", 16.5], ["Fine Life Malokarpatská saláma", 19.87]],
 "h": [["Kukkonia krkovička bez kosti", 6.39], ["Kostelecké krkovička plátky", 7.28], ["Fine Life krkovička plátky", 7.38]],
 "i": [["Kukkonia karé bez kosti", 5.49], ["Fine Life karé plátky", 6.98]],
 "j": [["Kukkonia plece bez kosti", 5.19]],
 "k": [["Kukkonia stehno bez kosti", 5.99], ["Kukkonia stehno horný šál", 6.69]],
 "l": [["Polička plece z býka", 17.49], ["Krava&Company pliecko", 18.99]],
 "m": [["Fine Life Hovädzie predné – krk", 14.49], ["Polička predné – krk", 15.99]],
 "n": [["Maso Klouda zadné bez kosti", 16.99], ["Polička zadné z býka", 18.49]],
 "p": [["Domäsko Gazdovské kurča", 4.09], ["Hsh Kurča kráľovské", 5.49], ["Hyza Zlaté kurča", 5.49], ["Top-Farm Kukuričné kurča", 7.19]],
 "q": [["Hydina Slovensko štvrte", 3.39]],
 "r": [["Metro Chef Kuracie rezne", 7.69], ["Hsh Kuracie rezne", 7.79], ["Gazdovské kuracie rezne", 8.19], ["Fine Life prsné rezne", 8.58], ["Hyza Fit kuracie rezne", 12.3]],
 "s": [["Domäsko stehná bez kosti a kože", 6.99], ["Metro Chef stehná bez kosti", 7.99]],
 "y": [["Fine Life Eidam bloček 30 %", 7.25]],
 "aa": [["Fine Life Eidam 30 % plátky", 9.2], ["Karička Eidam Fit 30 % plátky", 18.9]],
 "bp": [["Fine Life Kyslá smotana 14 %", 3.45], ["Rajo kyslá 14 %, 375 g", 4.13], ["Metro Chef kyslá 16 %", 4.99], ["Rajo kyslá 14 %, 250 g", 5.0]],
 "bs": [["Fine Life na šľahanie 30 %", 5.8], ["Metro Chef na šľahanie 30 %", 5.99], ["Rajo na šľahanie 33 %", 6.61], ["Rajo UHT 30 %", 7.56]],
 "bm": [["Hollandia Gazdovský biely", 1.84], ["Rajo Probia Nature", 3.56], ["Hollandia BIO biely", 3.89], ["Zvolenský smotanový biely", 4.28]],
 "g": [["Aro Múka hladká", 0.53], ["Mlyn Pohronský Ruskov T650", 0.88], ["Babičkina voľba hladká", 0.89]],
 "e": [["Aro Múka polohrubá", 0.53], ["Mlyn Pohronský Ruskov polohrubá", 0.88], ["Babičkina voľba polohrubá", 0.89]],
 "aj": [["Sweet Family Kryštálový cukor", 0.85], ["Aro Cukor kryštálový", 0.89]],
 "ak": [["Sweet Family Cukor práškový", 1.18], ["Aro Práškový cukor", 1.39]],
 "bk": [["Aro Slnečnicový olej", 1.99], ["Heliol 2 l", 2.45], ["Giana Slnečnicový olej", 2.49], ["Palma Raciol", 2.59]],
 "bl": [["Aro Repkový olej", 2.09], ["Raciol Repkový olej", 3.49]],
 "an": [["Aro Ryža guľatozrnná", 1.59], ["Bask Ryža guľatozrnná", 1.79], ["Lagris Ryža guľatozrnná", 2.89]],
 "bz": [["Metro Chef BIO Barista ovsený", 2.29], ["OATLY Barista", 2.89], ["Vilgain BIO ovsený", 2.99], ["Alpro Barista ovsený", 3.39]],
 "cd": [["Alpro Sójový nápoj", 3.09], ["Alpro Sójový s vanilkou", 3.39]],
 "cb": [["Metro Chef BIO Barista mandľový", 2.29], ["Alpro Mandľový nesladený", 3.39]],
 "ap": [["Cessi Kolienka bezvaječné", 2.87]],
 "ar": [["Ideál Niťovky dvojvaječné", 2.97], ["Erce 8-vaječné niťovky", 6.45]],
 "al": [["Aro Šošovica veľkozrnná", 2.18], ["Metro Chef Šošovica", 3.4], ["Fine Life Šošovica slovenská", 4.88], ["Lagris Šošovica", 5.1]],
}

INPUTS = {  # suroviny CS pre kategórie, ktoré CS nesleduje priamo
 "bravcove": ("Bravčové mäso", "h i j k"),
 "hovadzie": ("Hovädzie mäso", "l m n o"),
 "kuracie": ("Kuracie mäso", "p q r s"),
 "mlieko": ("Mlieko", "u w t"),
 "olej": ("Rastlinný olej", "bk bl"),
 "vajcia": ("Vajcia", "ae af"),
 "cukor": ("Cukor", "aj ak"),
 "muka": ("Múka", "g e f"),
}

def unit_of(t):
    u = max(t["units"], key=t["units"].get)
    return {"g": "kg", "kg": "kg", "ml": "l", "l": "l", "ks": "ks"}.get(u, u)

types = {}
for tid, t in T.items():
    firsts = [h["first"] for h in t["hist"].values()]
    long_ = sum(1 for h in t["hist"].values() if h["days"] >= 330)
    types[tid] = dict(
        name=t["name"], sub=t["sub"], cat=t["cat"], n=t["products"], unit=unit_of(t),
        min=round(t["min"], 2) if t["min"] else None, max=round(t["max"], 2) if t["max"] else None,
        med=round(t["med"], 2) if t["med"] else None, q1=round(t["q1"], 2) if t["q1"] else None, q3=round(t["q3"], 2) if t["q3"] else None,
        promo=t["promo"], sk=t["sk"], vendors=t["byVendor"], first=min(firsts) if firsts else None,
        longshare=round(long_ / max(len(t["hist"]), 1), 2), miss=an["miss"][tid],
    )

# trh vs Košík
pos = {"below_q1": 0, "iqr": 0, "above_q3": 0}
for tid, ex in KEX.items():
    t = types[tid]
    for _, v in ex:
        if v < t["q1"]: pos["below_q1"] += 1
        elif v > t["q3"]: pos["above_q3"] += 1
        else: pos["iqr"] += 1
cmp_rows = []
for tid, ex in KEX.items():
    t = types[tid]; vs = [v for _, v in ex]
    cmp_rows.append((tid, t["name"], min(vs), t["min"], t["med"]))

sel = "k r m ci z ac u g".split()
series = {tid: [p for p in an["series"][tid]] for tid in sel}

out = dict(date=cs["date"], vendors=cs["vendors"], kosik=K, kex=KEX, inputs=INPUTS, types=types, series=series)
json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, separators=(",", ":"))

# výpis na kontrolu
tot = sum(k[4] for k in K)
cov = sum(k[4] * k[8][0] / k[8][1] for k in K if k[8])
print("súčet 46 kategórií", tot, "odhad pokrytých", round(cov), "priamo", sum(1 for k in K if k[5] == "direct"), "surovina", sum(1 for k in K if k[5] == "input"), "nič", sum(1 for k in K if k[5] == "none"))
print("produkty v priamych kategóriách", sum(k[4] for k in K if k[5] == "direct"), "v surovinových", sum(k[4] for k in K if k[5] == "input"), "nič", sum(k[4] for k in K if k[5] == "none"))
cst = set(" ".join(k[6] for k in K).split())
print("typov CS v priamych kategóriách", len(cst), "výrobkov CS", sum(types[t]["n"] for t in cst))
print("pozícia Košíka voči trhu", pos)
for r in cmp_rows: print(r)
print("long history types in wl", sorted(t for t in cst if types[t]["longshare"] >= .5))
