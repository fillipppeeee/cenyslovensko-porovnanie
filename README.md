# Košík vs. Ceny Slovensko

Porovnanie dvoch zdrojov cien potravín pre tímový projekt AI PARKY:

- **Košík** – jeden e-shop s celým sortimentom, zbierame ho naším scraperom,
- **Ceny Slovensko** – štátny prehľad cien šiestich reťazcov (Tesco, Billa, Lidl, Kaufland, Terno, Fresh Plus), ale len pre 87 základných druhov tovaru.

Stránka ukazuje, ktoré z našich 76 podkategórií sú v oboch zdrojoch, koľko výrobkov Košíka to pokryje, ako sa líšia ceny medzi reťazcami a čo nám to dá pri predikcii cien. Dáta sú zo 14. 12. 2026.

## Ako si to pozrieť

Online: **https://fillipppeeee.github.io/cenyslovensko-porovnanie/**

Alebo stačí otvoriť `porovnanie.html` v prehliadači. Dáta má stránka v sebe, server netreba.

Alebo cez lokálny server (ten podáva aj skúšačku API v `tester.html`):

```bash
python3 server.py
```

Potom otvor http://localhost:8787 (skúšačka API je na http://localhost:8787/tester; online nefunguje, lebo potrebuje tento server).

## Čo je v priečinku

| Súbor | Čo to je |
| --- | --- |
| `porovnanie.html` | Hotová stránka s porovnaním |
| `porovnanie-2026-11-14.html` | Staršia verzia (len mäso a syry) |
| `index.html` | Presmerovanie na porovnanie (úvodná stránka na GitHub Pages) |
| `tester.html`, `server.py` | Skúšačka API Cien Slovensko; server preposiela `/api/*`, lebo API nepovoľuje volania priamo z prehliadača |
| `kosik_test.py`, `maslo_full.json` | Prvý test API a ukážková odpoveď |
| `porovnanie/template.html` | Šablóna stránky (dáta sa vkladajú na miesto `__DATA__`) |
| `porovnanie/scripts/` | Skripty na stiahnutie dát a výpočty |
| `porovnanie/data/` | Stiahnuté dáta a medzivýsledky |

## Ako stránku vygenerovať znova

Zo stiahnutých dát (bez internetu):

```bash
cd porovnanie
python3 scripts/analyze.py data/cs_data.json data/analysis.json
python3 scripts/build_data.py data/cs_data.json data/analysis.json data/page_data.json
python3 scripts/build_full.py data/current-day-2026-12-14.json.gz data/page_data.json
python3 scripts/render.py template.html data/page_data.json ../porovnanie.html
```

S novými dátami treba najprv stiahnuť:

```bash
python3 scripts/cs_collect.py data/cs_data.json
python3 scripts/cs_full.py data/current-day-RRRR-MM-DD.json.gz
```

`cs_collect.py` stiahne dnešné ceny po typoch a históriu pre vzorku do 6 výrobkov na typ (asi 600 volaní). `cs_full.py` stiahne celý dnešný deň po kategóriách (17 volaní). Počty a ceny z Košíka sú zapísané priamo v `build_data.py` a `build_full.py`, prečítali sme ich zo stránok kategórií.

## Dobré vedieť

- Rozhranie `api.cenyslovensko.sk` je verejné, ale nie je oficiálne zdokumentované a môže sa zmeniť.
- 1 377 výrobkov dáva 1 740 záznamov: výrobok, ktorý predávajú tri reťazce, je jeden výrobok, ale tri záznamy.
- Niektoré čísla sú odhady (podiel výrobkov Košíka v typoch Cien Slovensko, priradenie cien Košíka podľa názvu). Na stránke sú vždy označené.
