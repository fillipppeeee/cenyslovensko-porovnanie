"""Vloží page_data.json do šablóny a zapíše hotovú stránku porovnanie.html."""
import json, sys
tpl, data, out = sys.argv[1:4]
d = json.load(open(data, encoding="utf-8"))
s = open(tpl, encoding="utf-8").read()
open(out, "w", encoding="utf-8").write(s.replace("__DATA__", json.dumps(d, ensure_ascii=False, separators=(",", ":"))))
print("zapísané", out)
