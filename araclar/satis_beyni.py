#!/usr/bin/env python3
"""Satış Beyni, 2. adım: ÖĞREN ve SEÇ. Hiçbir şey yayınlamaz.

1) Talep: Romanya'da gerçekten aranan kelimeler (Semrush dosyaları, depoda) → bizde karşılığı olan ürünler.
2) Sonuç: gerçekten izlenen paylaşımlar (sosyal_olcum.py). Bir gönderi en az ESIK izlenme almadıysa sonucu ŞANSTIR
   ve seçimi ETKİLEMEZ (0 ile 3 izlenme arasındaki farktan ders çıkarılmaz).
Çıktı: hafiza/talep/populer-ambalajshop.json (Shorts ve günlük görsel buradan ürün seçer),
       hafiza/sosyal-medya/olcum/OZET.md (agent'lar okur). Pazartesi: patrona kısa Telegram karnesi.
"""
from __future__ import annotations

import csv
import json
import math
import re
import statistics
import sys
import unicodedata
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

ESIK = 100  # bu izlenmenin altındaki gönderiden sonuç çıkarılmaz
SEMRUSH = o.HAFIZA / "seo-analist" / "semrush"
OLCUM = o.HAFIZA / "sosyal-medya" / "olcum"
DOLGU = {"de", "din", "cu", "si", "pentru", "la", "in", "pe", "pt", "ptr", "unica", "folosinta", "ieftine", "ieftin", "pret"}


def govdeler(t: str) -> set[str]:
    """Aksansız, tekil/çoğul farkını büyük ölçüde silen kelime gövdeleri: cutii/cutie → cut, pungi/punga → pung."""
    t = "".join(c for c in unicodedata.normalize("NFKD", t.lower()) if not unicodedata.combining(c))
    out = set()
    for w in re.findall(r"[a-z]+|\d+", t):
        if w in DOLGU:
            continue
        g = re.sub(r"(iile|ile|ele|iei|ie|ii|le|ei|a|e|i|u)$", "", w)
        out.add(g if len(g) >= 3 else w)
    return out


def kelimeler() -> list[tuple[str, int]]:
    k: dict[str, int] = {}
    for ad in ("bosluk-kelimeler.csv", "bizim-kelimeler.csv"):
        yol = SEMRUSH / ad
        if not yol.exists():
            continue
        with yol.open(encoding="utf-8") as f:
            for s in csv.DictReader(f):
                if s.get("kume") in ("curatenie", "diger"):
                    continue
                try:
                    k[s["kelime"]] = max(k.get(s["kelime"], 0), int(float(s["hacim"])))
                except (ValueError, KeyError):
                    continue
    return [(w, h) for w, h in k.items() if h >= 50 and len(govdeler(w)) >= 2]  # tek kelime çok geneldir


def sirala(urunler: dict[str, str], kel: list[tuple[str, int]], haric: list[str], sonuc: dict[str, float]) -> list[dict]:
    """urunler: link → başlık + açıklama. Puan = eşleşen en güçlü aramaların log hacmi + (varsa) gerçek izlenme başarısı."""
    h = [set(govdeler(x)) for x in haric]
    kg = [(w, v, govdeler(w)) for w, v in kel]
    out = []
    for link, metin in urunler.items():
        g = govdeler(metin)
        if any(x and x <= g for x in h):
            continue
        # Aranan şey ürünün KENDİSİ olmalı: başlığın ilk iki kelimesinden biri aramada geçmeli ("Manșon pentru pahar" ≠ pahar).
        bas = set().union(*(govdeler(w) for w in re.findall(r"[^\W\d_]+", metin)[:2]), set())
        es = sorted(((v, w) for w, v, a in kg if a <= g and a & bas), reverse=True)[:3]
        puan = sum(math.log10(v) / (i + 1) for i, (v, _) in enumerate(es)) + 2 * sonuc.get(link, 0)
        if puan:
            out.append({"link": link, "puan": round(puan, 3), "aranan": [w for _, w in es]})
    return sorted(out, key=lambda x: (-x["puan"], x["link"]))


def karistir(liste: list[dict]) -> list[dict]:
    """Aynı aramaya ait benzer ürünler art arda gelmesin: her aramanın en iyisi, sonra ikincisi..."""
    sira: dict[str, int] = defaultdict(int)
    for x in liste:
        a = x["aranan"][0] if x["aranan"] else x["link"]
        x["_tur"] = sira[a]
        sira[a] += 1
    out = sorted(liste, key=lambda x: (x["_tur"], -x["puan"]))
    for x in out:
        x.pop("_tur")
    return out


def ozet(gonderiler: list[dict], simdi: datetime) -> tuple[str, dict]:
    b = ["# Paylaşımların gerçek sonucu (otomatik, her gece; araclar/satis_beyni.py)",
         f"Güncelleme: {simdi.astimezone(o.TZ):%Y-%m-%d %H:%M}. {ESIK} izlenmenin altındaki gönderiden ders ÇIKARILMAZ.", "",
         "| marka | platform | tür | gönderi | toplam izlenme | ortanca | en çok | beğeni | yorum |", "|---|---|---|---|---|---|---|---|---|"]
    gr = defaultdict(list)
    for k in gonderiler:
        gr[k["marka"], k["platform"], k["tur"]].append(k)
    say = {}
    for (m, p, t), g in sorted(gr.items()):
        v = [k["izlenme"] for k in g if k.get("izlenme") is not None]
        iz = (sum(v), round(statistics.median(v)), max(v)) if v else ("ölçülemiyor",) * 3
        b.append(f"| {m} | {p} | {t} | {len(g)} | {iz[0]} | {iz[1]} | {iz[2]} | {sum(k['begeni'] for k in g)} | {sum(k['yorum'] for k in g)} |")
        say[m, p, t] = (len(g), iz)
    iyi = sorted((k for k in gonderiler if (k.get("izlenme") or 0) >= ESIK), key=lambda k: -k["izlenme"])[:15]
    b += ["", f"## Gerçekten izlenenler ({ESIK}+)"]
    b += [f"- {k['marka']} {k['platform']} {k['izlenme']}: {k['kanca']} {k['adres']}" for k in iyi] or ["- henüz yok"]
    return "\n".join(b) + "\n", say


def main() -> int:
    simdi = datetime.now(timezone.utc)
    g = o.json_oku(OLCUM / "gonderiler.json", {}).get("gonderiler", [])
    OLCUM.mkdir(parents=True, exist_ok=True)
    (OLCUM / "OZET.md").write_text(ozet(g, simdi)[0], encoding="utf-8")
    ayar = o.markalar_yukle()["ambalajshop"]
    urunler: dict[str, str] = {}
    markali: set[str] = set()
    feed = o.KOK / "rehber" / "ambalajshop" / "chatgpt-feed.jsonl"
    for s in feed.read_text(encoding="utf-8").splitlines():
        d = json.loads(s)
        if d.get("availability") == "in_stock":
            b = d["url"].split("?")[0]
            urunler.setdefault(b, d["title"].split(" — ")[0])
            if "lavazza" in d["title"].lower():  # başka firmanın markası basılı ürün görselde kullanılmaz
                markali.add(b)
    for b in markali:
        urunler.pop(b, None)
    sonuc: dict[str, float] = {}
    for k in g:
        if k["marka"] == "ambalajshop" and k.get("urun") and (k.get("izlenme") or 0) >= ESIK and k.get("puan") is not None:
            sonuc[k["urun"]] = max(sonuc.get(k["urun"], 0), k["puan"])
    haric = list(ayar.get("haric_kelimeler") or []) + ["hartie igienica", "dispenser", "prosop", "saci menajeri", "masina", "halloween", "craciun", "folie paletizat"]
    liste = karistir(sirala(urunler, kelimeler(), haric, sonuc))
    if len(liste) >= 20 and not ayar.get("merchant_id"):  # Merchant bağlanırsa gerçek tıklama verisi (talep.py) geçerli olur
        o.json_yaz(o.HAFIZA / "talep" / "populer-ambalajshop.json", {
            "kaynak": "Satış Beyni: Romanya arama hacmi (Semrush) + gerçekten izlenen paylaşımlar", "tarih": simdi.date().isoformat(),
            "urunler": [x["link"] for x in liste[:200]], "neden": {x["link"]: x["aranan"] for x in liste[:200]}})
    print(f"{len(liste)} ürün sıralandı; izlenme eşiğini geçen ürün: {len(sonuc)}")
    yerel = simdi.astimezone(o.TZ)
    if yerel.weekday() == 0 and yerel.hour < 12:
        hafta = [k for k in g if datetime.fromisoformat(k["zaman"].replace("+0000", "+00:00").replace("Z", "+00:00")) >= simdi - timedelta(days=7)]
        sat = ["📊 Haftalık sosyal medya karnesi (son 7 gün)"]
        for m in o.markalar_yukle():
            h = [k for k in hafta if k["marka"] == m]
            v = [k["izlenme"] for k in h if k.get("izlenme") is not None]
            sat.append(f"• {m}: {len(h)} paylaşım, ölçülebilen {len(v)} videoda toplam {sum(v)} izlenme, "
                       f"{sum(k['begeni'] for k in h)} beğeni, {sum(k['yorum'] for k in h)} yorum")
        iyi = max(hafta, key=lambda k: k.get("izlenme") or 0, default=None)
        if iyi and iyi.get("izlenme"):
            sat.append(f"🏆 En çok izlenen ({iyi['izlenme']}): {iyi['adres']}")
        o.telegram_gonder("\n".join(sat))
    return 0


if __name__ == "__main__":
    sys.exit(main())
