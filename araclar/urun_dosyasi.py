#!/usr/bin/env python3
"""Ürün Mühendisi: verilen ürün sayfaları için kaynaklı ürün dosyası (JSON + okunur MD) üretir.
Kullanım: python3 araclar/urun_dosyasi.py --sira 1-10   (hafiza/talep/populer-ambalajshop.json sırası)"""
import json, re, sys, argparse
from pathlib import Path
K = Path(__file__).resolve().parents[1]
H = K / "hafiza/urun-muhendisi"
F = [json.loads(l) for l in open(K / "rehber/ambalajshop/chatgpt-feed.jsonl")]
E = {json.loads(l)["item_id"]: json.loads(l) for l in open(H / "eslesme.jsonl")}
S = {json.loads(l)["url"]: json.loads(l) for l in open(H / "stil/stil-urunler.jsonl")}
POP = json.load(open(K / "hafiza/talep/populer-ambalajshop.json"))
# aileye göre "müşterinin soracağı ama verisi olmayan" alanlar (soru bankası v1 + AI listesi)
BILINMEYEN = {
 "cutie": ["iç ölçü mü dış ölçü mü", "karton tipi/gramaj", "gıda teması belgesi", "yağ/nem dayanımı", "buzdolabı/dondurucu", "taşıyabileceği ağırlık", "düz (katlı) mı gelir, nasıl kurulur", "hangi altlık/disk sığar"],
 "pahar": ["ağız çapı (mm)", "uyan kapak", "sıcak/soğuk kullanım", "tek/çift cidar", "gıda teması belgesi"],
 "caserol": ["mikrodalga", "sıcaklık aralığı", "dondurucu", "sızdırmazlık", "kapak dahil mi / hangi kapak", "gıda teması belgesi"],
 "pung": ["kâğıt gramajı (g/m²)", "taşıma kapasitesi (kg)", "yağa dayanım", "gıda teması belgesi", "kiloda kaç adet (kg ile satılıyorsa)"],
 "folie": ["kalınlık (mikron)", "rulo uzunluğu", "gıda teması", "sıcaklık sınırı"],
 "aluminiu": ["fırın sıcaklığı", "mikrodalga", "uyan kapak", "gıda teması belgesi"],
 "disc": ["kalınlık (mm) — başlıkta var mı", "taşıyabileceği pasta ağırlığı", "hangi kutuya sığar", "gıda teması"],
 "bete": ["malzeme", "gıda teması", "ambalaj (tek tek mi)"],
}
def aile(t):
    t = t.lower()
    for k in ["pahar", "caserol", "pung", "folie", "aluminiu", "disc", "bete", "bețe"]:
        if k in t: return "bete" if k == "bețe" else k
    return "cutie"
def dosya(url, sira):
    vs = [f for f in F if f["url"].split("?")[0] == url]
    if not vs: return None
    ana = vs[0]["title"].split(" — ")[0]; a = aile(ana)
    var = []
    for f in vs:
        e = E.get(f["item_id"], {}); s = S.get(e.get("stil")) if e.get("stil") else None
        v = {"item_id": f["item_id"], "varyant": f["title"].split(" — ")[-1], "fiyat": f["price"],
             "bizim_aciklama": f["description"][:300], "eslesme": e.get("guven")}
        if s and e.get("guven") in ("kesin-kod", "muhtemel"):
            v["stil"] = {k: s.get(k) for k in ["Cod Produs", "baslik", "Dimensiune produs", "Material", "Culoare", "Ambalare", "Baxare", "Brand"] if s.get(k)}
            v["stil"]["url"] = s["url"]
        if e.get("celiski"): v["celiski"] = e["celiski"]
        if e.get("adet_durum"): v["adet_durum"] = e["adet_durum"]
        var.append(v)
    return {"sira": sira, "url": url, "baslik": ana, "aile": a, "talep_kelimeleri": POP.get("neden", {}).get(url, []),
            "varyantlar": var, "bilinmeyenler": BILINMEYEN[a], "durum": "otomatik-taslak (insan/üretici kontrolü bekliyor)"}
def md(d):
    L = [f"## {d['sira']}. {d['baslik']}", f"{d['url']} · aile: {d['aile']} · aranan: {', '.join(d['talep_kelimeleri'])}", ""]
    for v in d["varyantlar"]:
        s = v.get("stil", {})
        L.append(f"- {v['item_id']} · {v['varyant'][:70]} · {v['fiyat']} · eşleşme: {v['eslesme']}"
                 + (f" · Stil: {s.get('Dimensiune produs','-')} | {s.get('Material','-')} | {s.get('Ambalare','-')} | {s.get('Baxare','-')}" if s else " · Stil verisi YOK")
                 + (f" · ⚠️ {v['celiski']}" if v.get("celiski") else ""))
    L += ["", "Bilinmeyenler (veri yok → SSS'de cevaplanmaz, belge/ölçüm gerekli): " + "; ".join(d["bilinmeyenler"]), ""]
    return "\n".join(L)
ap = argparse.ArgumentParser(); ap.add_argument("--sira", default="1-10"); a = ap.parse_args()
i, j = map(int, a.sira.split("-")); out = []
for n, u in enumerate(POP["urunler"][i-1:j], i):
    d = dosya(u, n)
    if not d: continue
    p = H / "dosyalar" / d["aile"]; p.mkdir(parents=True, exist_ok=True)
    json.dump(d, open(p / (u.rstrip("/").split("/")[-1] + ".json"), "w"), ensure_ascii=False, indent=1)
    out.append(md(d))
(H / f"dosyalar/OZET-{i:03d}-{j:03d}.md").write_text(f"# Ürün dosyaları {i}–{j} (popülerlik sırası: {POP['kaynak']})\n\n" + "\n".join(out))
print("\n".join(out))
