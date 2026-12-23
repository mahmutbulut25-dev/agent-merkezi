"""AmbalajShop ambalaj hesaplayıcısı sayfası (rehber sitesinde /calculator/).

İşletme sahibi günlük siparişini yazar; aylık ambalaj listesini, sipariş başına ambalaj maliyetini, ürün linklerini görür
ve listeyi WhatsApp'tan AmbalajShop'a KENDİSİ gönderir (biz kimseye mesaj atmayız).
Fiyat ve stok her gün feed'den gelir; ürün listesi config/hesaplayici.json'dadır. Canlı siteye istek atılmaz.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

AYAR = o.KOK / "config" / "hesaplayici.json"
SABLON = Path(__file__).resolve().parent / "sablonlar" / "calculator.html"


def _anahtarlar(link: str) -> set[str]:
    a = {link.split("?")[0].rstrip("/").split("/")[-1]}
    m = re.search(r"[?&]v=(\d+)", link)
    return {m.group(1)} if m else a


def veri(urunler: list[dict], ayar: dict) -> tuple[list[dict], list[str]]:
    """Feed + ayar → sayfanın verisi. Feed'de olmayan, stoksuz ya da set adedi doğrulanamayan seçenek çıkarılır."""
    harita: dict[str, dict] = {}
    for u in urunler:
        for a in _anahtarlar(u["link"]):
            harita[a] = u
    tipler, eksik = [], []
    for t in ayar["tipuri"]:
        satirlar = []
        for r in t["randuri"]:
            vs = []
            for v in r["variante"]:
                u = harita.get(v["id"]) or harita.get(v.get("alt", ""))
                m = re.match(r"^\s*(\d+(?:[.,]\d+)?)\s*(RON|lei)", str((u or {}).get("fiyat") or ""), re.I)
                if not u or not m:
                    eksik.append(f"{t['cod']}/{r['cod']}/{v['ad']}: feed'de yok veya fiyatsız")
                    continue
                if not re.search(rf"(?<!\d){v['buc']}(?!\d)", u["baslik"]):
                    eksik.append(f"{t['cod']}/{r['cod']}/{v['ad']}: başlıkta {v['buc']} adet yok")
                    continue
                vs.append({"id": v["id"], "ad": v["ad"], "buc": v["buc"], "pret": float(m.group(1).replace(",", ".")),
                           "link": u["link"]})
            if vs:
                satirlar.append({**{k: r[k] for k in ("cod", "ad", "per", "activ") if k in r},
                                 "implicit": r.get("implicit", ""), "cu": r.get("cu"), "variante": vs})
        if satirlar and satirlar[0]["cod"] == t["randuri"][0]["cod"]:  # ana ürün yoksa o işletme türü gösterilmez
            tipler.append({"cod": t["cod"], "ad": t["ad"], "comenzi": t["comenzi"], "randuri": satirlar})
    return tipler, eksik


def olustur(urunler: list[dict], cikti: Path, taban: str) -> bool:
    tipler, eksik = veri(urunler, json.loads(AYAR.read_text(encoding="utf-8")))
    for e in eksik:
        print("hesaplayıcı atladı →", e)
    if not tipler:
        return False
    h = SABLON.read_text(encoding="utf-8")
    h = h.replace("__DATE__", json.dumps(tipler, ensure_ascii=False).replace("</", "<\\/"))
    h = h.replace("__ZI__", datetime.now(o.TZ).strftime("%d.%m.%Y")).replace("__TABAN__", taban)
    (cikti / "calculator").mkdir(parents=True, exist_ok=True)
    (cikti / "calculator" / "index.html").write_text(h, encoding="utf-8")
    kart = SABLON.with_name("calculator-card.png")
    if kart.exists():
        (cikti / "calculator" / "card.png").write_bytes(kart.read_bytes())
    return True
