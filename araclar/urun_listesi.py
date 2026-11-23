#!/usr/bin/env python3
"""Hazırlık: her markanın ürünlerini toplar → calisma/veri/urunler-<marka>.json

Öncelik: markalar.json'daki "urun_feed" (Google Merchant XML feed'i).
Feed yoksa: sitemap'teki ürün sayfalarından örnek alır ve og:title / og:image / fiyat okur.
"""
from __future__ import annotations

import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

UA = "Mozilla/5.0 (compatible; AgentMerkezi/1.0)"
G = "{http://base.google.com/ns/1.0}"
ORNEK_SAYFA = 25


def feed_oku(url: str) -> list[dict]:
    r = requests.get(url, timeout=60, headers={"User-Agent": UA})
    r.raise_for_status()
    kok = ET.fromstring(r.content)
    urunler = []
    for item in kok.iter("item"):
        def al(ad):
            e = item.find(G + ad)
            if e is None:
                e = item.find(ad)
            return (e.text or "").strip() if e is not None and e.text else ""
        urun = {
            "id": al("id"), "baslik": al("title"), "fiyat": al("sale_price") or al("price"),
            "liste_fiyati": al("price"), "link": al("link"), "foto": al("image_link"),
            "stok": al("availability"), "kategori": al("product_type") or al("google_product_category"),
        }
        if urun["baslik"] and urun["link"] and urun["foto"]:
            urunler.append(urun)
    return urunler


def sitemap_urlleri(site: str, sinir: int = 5000) -> list[str]:
    urller, kuyruk, gorulen = [], [site.rstrip("/") + "/sitemap.xml"], set()
    while kuyruk and len(urller) < sinir and len(gorulen) < 15:
        s = kuyruk.pop(0)
        if s in gorulen:
            continue
        gorulen.add(s)
        try:
            r = requests.get(s, timeout=30, headers={"User-Agent": UA})
            kok = ET.fromstring(r.content)
        except Exception:  # noqa: BLE001
            continue
        for loc in kok.iter():
            if loc.tag.endswith("loc") and loc.text:
                u = loc.text.strip()
                (kuyruk if u.endswith(".xml") else urller).append(u)
    return urller


def sayfa_bilgisi(url: str) -> dict | None:
    try:
        h = requests.get(url, timeout=20, headers={"User-Agent": UA}).text
    except Exception:  # noqa: BLE001
        return None

    def meta(ozellik):
        m = re.search(rf'<meta[^>]+(?:property|name)=["\']{re.escape(ozellik)}["\'][^>]+content=["\']([^"\']+)', h, re.I)
        if not m:
            m = re.search(rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']{re.escape(ozellik)}["\']', h, re.I)
        return m.group(1).strip() if m else ""

    baslik, foto = meta("og:title"), meta("og:image")
    fiyat = meta("product:price:amount") or meta("og:price:amount")
    if not fiyat:
        m = re.search(r'"price"\s*:\s*"?([\d.,]+)', h)
        fiyat = m.group(1) if m else ""
    if baslik and foto.startswith("https://"):
        return {"baslik": baslik, "fiyat": fiyat, "link": url, "foto": foto}
    return None


def main() -> int:
    for marka, b in o.markalar_yukle().items():
        if not b.get("aktif", True):
            continue
        kaynak, urunler = "", []
        try:
            if b.get("urun_feed"):
                urunler, kaynak = feed_oku(b["urun_feed"]), "feed"
            else:
                adaylar = [u for u in sitemap_urlleri(b["site"]) if re.search(r"/(produs|product|p)/|-p\d+|\.html$", u)]
                random.shuffle(adaylar)
                for u in adaylar[:ORNEK_SAYFA]:
                    bilgi = sayfa_bilgisi(u)
                    if bilgi:
                        urunler.append(bilgi)
                kaynak = "sitemap-ornek"
        except Exception as e:  # noqa: BLE001
            print(f"{marka}: {e}", file=sys.stderr)
        o.json_yaz(o.VERI / f"urunler-{marka}.json", {"marka": marka, "kaynak": kaynak, "adet": len(urunler), "urunler": urunler})
        print(f"{marka}: {len(urunler)} ürün ({kaynak})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
