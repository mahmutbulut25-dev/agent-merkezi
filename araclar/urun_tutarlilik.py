#!/usr/bin/env python3
"""Ürün Mühendisi tutarlılık denetimi: (A) bizim başlık ↔ bizim açıklama adet çelişkisi, (B) bizim adet ↔ Stil set,
(C) malzeme çelişkisi (açıklamada 'sticlă' vb. ama Stil/başlık plastik). Çıktı: hafiza/urun-muhendisi/celiskiler.md (+ .json)"""
import json, re, unicodedata
from pathlib import Path
K = Path(__file__).resolve().parents[1]
F = {json.loads(l)["item_id"]: json.loads(l) for l in open(K / "rehber/ambalajshop/chatgpt-feed.jsonl")}
E = {json.loads(l)["item_id"]: json.loads(l) for l in open(K / "hafiza/urun-muhendisi/eslesme.jsonl")}
def n(s): return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
def adetler(s): return [int(x) for x in re.findall(r"(\d+)\s*(?:buc|bucati)\b", n(s))]
bul = {"A": [], "B": [], "C": []}
for iid, f in F.items():
    var = f["title"].split(" — ")[-1]; d = f.get("description", ""); e = E.get(iid, {})
    va = adetler(var); da = adetler(d)
    if va and da and len(set(da)) == 1 and va[-1] not in da and len(set(adetler(" ".join(x["title"] for x in F.values() if x.get("group_id") == f.get("group_id") and f.get("group_id"))))) <= 1:
        bul["A"].append((iid, f["title"], f"başlıkta {va[-1]} buc, açıklamada {da[0]} buc", f["url"]))
    if e.get("guven") == "kesin-kod" and e.get("stil_set") and e.get("bizim_adet"):
        b, s = e["bizim_adet"], e["stil_set"]
        if b != s and b % s != 0 and b != e.get("stil_bax"):
            bul["B"].append((iid, f["title"], f"bizde {b} buc, Stil seti {s} buc ({e.get('stil_ambalare')} · {e.get('stil_baxare')})", e["stil"]))
    mal = n((e.get("stil_malzeme") or "") + " " + (e.get("stil_baslik") or "") + " " + f["title"])
    if re.search(r"\bsticl", n(d)) and re.search(r"\b(pp|ps|pet|plastic|transparent)\b", mal) and not re.search(r"\bsticl", n(f["title"])):
        bul["C"].append((iid, f["title"], "açıklamada 'sticlă' (cam) geçiyor; ürün plastik görünüyor (Stil/başlık)", f["url"]))
ad = {"A": "Bizim sitede başlık ile açıklama farklı adet söylüyor", "B": "Bizim adet Stil set adediyle uyuşmuyor (kat da değil)",
      "C": "Malzeme çelişkisi"}
with open(K / "hafiza/urun-muhendisi/celiskiler.md", "w") as fh:
    fh.write("# Ürün verisi çelişkileri (Ürün Mühendisi, otomatik ilk tarama) — her satır insan kontrolü ister\n"
             "Kaynak: site feed'i (sitedeki metnin aynısı) + Stil Ambalaj ürün sayfaları (patron: 'stil'deki koli/set/adet doğrudur').\n\n")
    for k, v in bul.items():
        fh.write(f"## {k}) {ad[k]} — {len(v)}\n")
        for iid, t, why, u in v: fh.write(f"- {iid} · {t[:110]} → {why} · {u}\n")
        fh.write("\n")
json.dump({k: v for k, v in bul.items()}, open(K / "hafiza/urun-muhendisi/celiskiler.json", "w"), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in bul.items()})
