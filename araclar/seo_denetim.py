#!/usr/bin/env python3
"""Hazırlık: Ürün SEO denetimi + (haftada bir) Google PageSpeed / Lighthouse ölçümü.

1) Ürün sayfası kalitesi — katalog (feed) verisinden, SİTEYE İSTEK ATMADAN:
   başlık uzunluğu, büyük harfle yazılmış başlık, açıklama yok/kısa, marka yok, GTIN yok, ek fotoğraf yok,
   aynı başlıklı ürünler, Romence harfsiz (ş/ţ/ă yerine s/t/a) başlıklar.
2) PageSpeed Insights (Google'ın ücretsiz aracı; ölçümü Google'ın sunucuları yapar, sitemizi Google tarar):
   sadece pazartesileri veya --psi ile; marka başına ana sayfa + 1 ürün sayfası, mobil.
   Performans, SEO, erişilebilirlik puanları ve Core Web Vitals (LCP, CLS, TBT) + SEO denetiminde kalanlar.

Çıktı: calisma/veri/seo-denetim-<marka>.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

PSI = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def urun_denetimi(katalog: dict) -> dict:
    sorunlar: dict[str, list[str]] = {k: [] for k in [
        "baslik_kisa", "baslik_uzun", "baslik_buyuk_harf", "aciklama_yok_veya_kisa", "marka_yok", "gtin_yok",
        "ek_foto_yok", "romence_harf_eksik"]}
    basliklar: dict[str, list[str]] = {}
    for link, u in katalog.items():
        b = (u.get("baslik") or "").split(" — ")[0].strip()
        basliklar.setdefault(b.lower(), []).append(link)
        if len(b) < 25:
            sorunlar["baslik_kisa"].append(link)
        if len(b) > 150:
            sorunlar["baslik_uzun"].append(link)
        harfler = [c for c in b if c.isalpha()]
        if harfler and sum(c.isupper() for c in harfler) / len(harfler) > 0.8:
            sorunlar["baslik_buyuk_harf"].append(link)
        if len(u.get("aciklama") or "") < 150:
            sorunlar["aciklama_yok_veya_kisa"].append(link)
        if not (u.get("marka_adi") or "").strip():
            sorunlar["marka_yok"].append(link)
        if not (u.get("ozellikler") or {}).get("gtin"):
            sorunlar["gtin_yok"].append(link)
        if not u.get("ek_fotolar"):
            sorunlar["ek_foto_yok"].append(link)
        if re.search(r"\b(pana|si|cutii|craciun|prajiti|hartie|tava|rosu|alba)\b", b.lower()) and not re.search(r"[ăâîșțşţ]", b.lower()):
            sorunlar["romence_harf_eksik"].append(link)
    tekrar = {k: v for k, v in basliklar.items() if len(v) > 1}
    toplam = len(katalog) or 1
    return {
        "urun_sayisi": len(katalog),
        "ozet": {k: {"adet": len(v), "oran_%": round(100 * len(v) / toplam, 1)} for k, v in sorunlar.items()},
        "ornekler": {k: v[:8] for k, v in sorunlar.items()},
        "ayni_baslikli_gruplar": len(tekrar),
        "ayni_baslik_ornek": list(tekrar.items())[:5],
    }


def psi(url: str) -> dict:
    r = requests.get(PSI, params=[("url", url), ("strategy", "mobile"), ("category", "performance"),
                                  ("category", "seo"), ("category", "accessibility"), ("category", "best-practices")],
                     timeout=120)
    r.raise_for_status()
    lh = r.json().get("lighthouseResult", {})
    kat = lh.get("categories", {})
    den = lh.get("audits", {})
    seo_kalan = [den[a["id"]]["title"] for a in kat.get("seo", {}).get("auditRefs", [])
                 if a.get("weight") and den.get(a["id"], {}).get("score") not in (None, 1)]
    return {
        "url": url,
        "puan": {k: round((v.get("score") or 0) * 100) for k, v in kat.items()},
        "LCP_sn": round(den.get("largest-contentful-paint", {}).get("numericValue", 0) / 1000, 2),
        "CLS": round(den.get("cumulative-layout-shift", {}).get("numericValue", 0), 3),
        "TBT_ms": round(den.get("total-blocking-time", {}).get("numericValue", 0)),
        "seo_eksikleri": seo_kalan[:10],
        "en_buyuk_firsatlar": [den[k]["title"] for k, v in sorted(
            ((k, v) for k, v in den.items() if v.get("details", {}).get("type") == "opportunity"
             and (v.get("details", {}).get("overallSavingsMs") or 0) > 300),
            key=lambda x: -(x[1]["details"].get("overallSavingsMs") or 0))][:5],
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--psi", action="store_true", help="bugün pazartesi olmasa da PageSpeed ölç")
    a = p.parse_args()
    psi_gunu = a.psi or date.today().weekday() == 0
    for marka, ayar in o.markalar_yukle().items():
        if not ayar.get("aktif", True):
            continue
        sonuc = {"marka": marka, "tarih": date.today().isoformat()}
        try:
            katalog = json.loads((o.VERI / f"katalog-{marka}.json").read_text(encoding="utf-8")).get("katalog", {})
            sonuc["urun_denetimi"] = urun_denetimi(katalog)
        except Exception as e:  # noqa: BLE001
            sonuc["urun_denetimi_hata"] = str(e)[:200]
            katalog = {}
        if psi_gunu:
            sonuc["pagespeed"] = []
            adresler = [ayar.get("site", "").rstrip("/") + "/"] + list(katalog.keys())[:1]
            for url in [u for u in adresler if u.startswith("https://")]:
                try:
                    sonuc["pagespeed"].append(psi(url))
                except Exception as e:  # noqa: BLE001
                    sonuc["pagespeed"].append({"url": url, "hata": str(e)[:200]})
                time.sleep(2)
        else:
            sonuc["pagespeed"] = "bugün ölçülmedi (pazartesileri ölçülür)"
        o.json_yaz(o.VERI / f"seo-denetim-{marka}.json", sonuc)
        print(f"{marka}: denetim yazıldı" + (" + PageSpeed" if psi_gunu else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
