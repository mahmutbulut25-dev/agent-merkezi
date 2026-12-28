#!/usr/bin/env python3
"""Stil Ambalaj ham sayfa metinlerini (stil-ham.jsonl) yapılandırılmış ürün kayıtlarına çevirir → stil-urunler.jsonl"""
import json, re, sys
from pathlib import Path
src = Path(sys.argv[1]); dst = Path(sys.argv[2])
ALAN = ["Cod Produs", "Baxare", "Ambalare", "Brand", "Dimensiune produs", "Culoare", "Material", "Capacitate", "Volum",
        "Greutate", "Diametru", "Lungime", "Latime", "Lățime", "Inaltime", "Înălțime", "Straturi", "Tip", "Compatibil"]
out = {}
for line in src.open():
    r = json.loads(line); core = r.get("core", "")
    core = re.sub(r"(Bax|Set|KG\.?/Bax)(Ambalare:)", r"\1 \2", core)
    rec = {"url": r["u"], "baslik": (r.get("title") or "").split(" - ")[0].split(" – ")[0].strip()}
    bc = r.get("bc", "")
    m = re.search(r"Acasă Produse (.+)$", bc)
    if m:
        kp = m.group(1).strip(); t = rec["baslik"].upper()
        i = kp.upper().find(t) if t else -1
        rec["kategori_yolu"] = (kp[:i] if i > 0 else kp).strip()
    # alanlar: "Etiket: değer" ya da "Etiket değer" (Info produs bölümü)
    keys = "|".join(re.escape(k) for k in ALAN)
    for m in re.finditer(rf"({keys}):?\s+(.+?)(?=\s(?:{keys}|Marimi ale produsului|Info produs|Descriere)\b|$)", core):
        k, v = m.group(1), m.group(2).strip(" :")
        rec.setdefault(k, v)
    d = re.search(r"Descriere\s+(.+)$", core)
    if d:
        rec["descriere"] = d.group(1).strip()[:2000]
    rec["ham"] = core[:1500]
    rec["gorseller"] = r.get("imgs", [])
    out[rec["url"]] = rec
with dst.open("w") as f:
    for rec in out.values():
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
print(len(out), "ürün →", dst)
