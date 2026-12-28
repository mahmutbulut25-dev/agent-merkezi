#!/usr/bin/env python3
"""AmbalajShop feed varyantlarını Stil Ambalaj ürünleriyle eşleştirir ve adet/ölçü çelişkilerini bulur.
Çıktı: hafiza/urun-muhendisi/eslesme.jsonl + eslesme-ozet.md"""
import json, re, unicodedata, collections
from pathlib import Path
K = Path(__file__).resolve().parents[1]
S = [json.loads(l) for l in open(K / "hafiza/urun-muhendisi/stil/stil-urunler.jsonl")]
F = [json.loads(l) for l in open(K / "rehber/ambalajshop/chatgpt-feed.jsonl")]
def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = s.replace("×", "x")
    return re.sub(r"[^a-z0-9.,x ]+", " ", s)
STOP = set("si cu din de la pentru buc bucati set bax diverse dimensiuni the a in pe".split())
def tok(s): return {t for t in re.findall(r"[a-z]{3,}", norm(s)) if t not in STOP}
def nums(s): return set(re.findall(r"\d+(?:[.,]\d+)?", norm(s).replace(",", ".")))
def adet(s):
    m = re.search(r"(\d+)\s*(?:buc|bucati|foi|role)", norm(s)); return int(m.group(1)) if m else None
codes = {r.get("Cod Produs", "").lower(): r for r in S if r.get("Cod Produs")}
idx = [(r, tok(r["baslik"]), nums(r["baslik"] + " " + r.get("Dimensiune produs", ""))) for r in S]
out = []
for f in F:
    var = f["title"].split(" — ")[-1]; full = f["title"]
    code = f["item_id"].lower().removeprefix("as-")
    rec = {"item_id": f["item_id"], "baslik": full, "url": f["url"]}
    if code in codes:
        s = codes[code]; rec.update(guven="kesin-kod", stil=s["url"], stil_baslik=s["baslik"])
    elif f["item_id"].startswith("asd-"):
        rec.update(guven="stil-disi-tedarikci"); out.append(rec); continue
    else:
        ft, fn = tok(var) | tok(full), nums(var)
        best = None
        for s, st, sn in idx:
            if not st: continue
            j = len(ft & st) / len(ft | st)
            n = len(fn & sn) / max(1, len(fn)) if fn else 0
            sc = 0.6 * j + 0.4 * n
            if not best or sc > best[0]: best = (sc, s)
        sc, s = best
        g = "muhtemel" if sc >= 0.45 else ("zayif" if sc >= 0.3 else "yok")
        rec.update(guven=g, skor=round(sc, 2), stil=s["url"] if g != "yok" else None, stil_baslik=s["baslik"] if g != "yok" else None)
    if rec.get("stil"):
        s = next(x for x in S if x["url"] == rec["stil"])
        rec["stil_kod"] = s.get("Cod Produs"); rec["stil_ambalare"] = s.get("Ambalare"); rec["stil_baxare"] = s.get("Baxare")
        rec["stil_olcu"] = s.get("Dimensiune produs"); rec["stil_malzeme"] = s.get("Material"); rec["stil_renk"] = s.get("Culoare")
        bizim = adet(var) or adet(full)
        sset = adet(s.get("Ambalare", "") or ""); sbax = adet(s.get("Baxare", "") or "")
        if sset and sbax and "set" in (s.get("Baxare") or "").lower(): sbax = sset * sbax   # "20 SET/Bax" → adet
        rec.update(bizim_adet=bizim, stil_set=sset, stil_bax=sbax)
        if bizim and rec["guven"] == "kesin-kod":
            ok = [x for x in (sset, sbax) if x and bizim == x]
            kat = sset and bizim % sset == 0 and bizim > sset
            if ok: rec["adet_durum"] = "ayni"
            elif kat: rec["adet_durum"] = f"tutarli ({bizim // sset} set)"
            elif sbax and not sset and bizim < sbax: rec["adet_durum"] = "bax bolunerek satiliyor"
            elif not (sset or sbax): rec["adet_durum"] = "stil-adet-yazmiyor"
            else: rec["celiski"] = f"adet: bizde {bizim}, Stil set {sset} / bax {sbax} ({s.get('Ambalare') or '-'} · {s.get('Baxare') or '-'})"
    out.append(rec)
with open(K / "hafiza/urun-muhendisi/eslesme.jsonl", "w") as fh:
    for r in out: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
c = collections.Counter(r["guven"] for r in out)
cel = [r for r in out if r.get("celiski")]
with open(K / "hafiza/urun-muhendisi/eslesme-ozet.md", "w") as fh:
    fh.write(f"# Feed ↔ Stil eşleşme özeti\nToplam varyant {len(out)} · " + " · ".join(f"{k} {v}" for k, v in c.most_common()) + "\n\n")
    fh.write(f"## ⚠️ Kesin eşleşmede adet çelişkisi ({len(cel)})\n")
    for r in cel: fh.write(f"- {r['item_id']} · {r['baslik'][:90]} → {r['celiski']} · {r['stil']}\n")
print(c, len(cel))
