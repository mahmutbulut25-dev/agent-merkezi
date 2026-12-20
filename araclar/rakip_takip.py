#!/usr/bin/env python3
"""Hazırlık: rakip sitelerdeki değişiklikleri bulur → calisma/veri/rakip-degisiklikler.json

- Sitemap'i okur, önceki taramayla karşılaştırır: yeni eklenen / kaldırılan sayfalar.
- "izlenecek_sayfalar" listesindeki sayfaların başlık ve fiyatını okur, değişeni bildirir.
Önceki tarama hafiza/rakip-takip/ klasöründe saklanır.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

UA = "Mozilla/5.0 (compatible; AgentMerkezi/1.0)"
HAF = o.HAFIZA / "rakip-takip"


def sitemap_adresleri(site: str) -> list[str]:
    """Sitemap adresi her sitede /sitemap.xml değil (20.12.2026 teşhisi: PrestaShop → /1_index_sitemap.xml,
    Romstal → /sitemap-index.xml, www. yönlendirmesi). Önce robots.txt'deki "Sitemap:" satırları, sonra yaygın yollar."""
    kok = site.rstrip("/")
    bulunan = []
    try:
        r = requests.get(kok + "/robots.txt", timeout=20, headers={"User-Agent": UA})
        for satir in r.text.splitlines():
            m = re.match(r"\s*sitemap\s*:\s*(\S+)", satir, re.I)
            if m and m.group(1).startswith("http"):
                bulunan.append(m.group(1).strip())
    except Exception:  # noqa: BLE001
        pass
    return bulunan + [kok + y for y in ("/sitemap.xml", "/sitemap_index.xml", "/sitemap-index.xml", "/1_index_sitemap.xml")
                      if kok + y not in bulunan]


def _sitemap_tara(baslangic: str, sinir: int) -> list[str]:
    import xml.etree.ElementTree as ET
    urller, kuyruk, gorulen = [], [baslangic], set()
    while kuyruk and len(urller) < sinir and len(gorulen) < 15:
        s = kuyruk.pop(0)
        if s in gorulen:
            continue
        gorulen.add(s)
        try:
            kok = ET.fromstring(requests.get(s, timeout=30, headers={"User-Agent": UA}).content)
        except Exception:  # noqa: BLE001
            continue
        indeks = kok.tag.lower().endswith("sitemapindex")  # dizin ise altındakiler sitemap'tir (uzantıya bakma)
        for loc in kok.iter():
            if loc.tag.endswith("loc") and loc.text:
                u = loc.text.strip()
                (kuyruk if indeks or u.endswith(".xml") else urller).append(u)
    return urller


def sitemap_urlleri(site: str, sinir: int = 5000) -> list[str]:
    """Aday sitemap adreslerini sırayla dener; sayfa dönen ilk adayda durur (en fazla 3 deneme, rakibi yormaz)."""
    for aday in sitemap_adresleri(site)[:3]:
        u = _sitemap_tara(aday, sinir)
        if u:
            return u
    return []


def dosya_adi(ad: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", ad.lower()).strip("-") or "rakip"


def sayfa_ozeti(url: str) -> dict:
    try:
        h = requests.get(url, timeout=20, headers={"User-Agent": UA}).text
    except Exception as e:  # noqa: BLE001
        return {"hata": str(e)[:150]}
    baslik = re.search(r"<title[^>]*>(.*?)</title>", h, re.I | re.S)
    fiyat = re.search(r'(?:product:price:amount["\'][^>]+content=["\']|"price"\s*:\s*"?)([\d.,]+)', h)
    return {"baslik": baslik.group(1).strip()[:150] if baslik else "", "fiyat": fiyat.group(1) if fiyat else ""}


def main() -> int:
    rakipler = o.json_oku(o.KOK / "config" / "rakipler.json", {}).get("rakipler", [])
    rakipler = [r for r in rakipler if r.get("site") and "ornek-rakip" not in r["site"]]
    if not rakipler:
        (o.VERI / "rakip-NOT.txt").write_text("config/rakipler.json henüz doldurulmadı.", encoding="utf-8")
        print("Rakip listesi boş.")
        return 0

    rapor = []
    for r in rakipler:
        ad = dosya_adi(r.get("ad", r["site"]))
        onceki = o.json_oku(HAF / f"{ad}.json", {"urller": [], "sayfalar": {}})
        urller = sorted(set(sitemap_urlleri(r["site"]))) if r.get("sitemap", True) else []
        ilk_tarama = not onceki["urller"]
        yeni = sorted(set(urller) - set(onceki["urller"])) if urller else []
        kaldirilan = sorted(set(onceki["urller"]) - set(urller)) if urller else []

        sayfalar, degisenler = {}, []
        for u in r.get("izlenecek_sayfalar", [])[:50]:
            s = sayfa_ozeti(u)
            sayfalar[u] = s
            e = onceki["sayfalar"].get(u)
            if e and (e.get("fiyat") != s.get("fiyat") or e.get("baslik") != s.get("baslik")):
                degisenler.append({"url": u, "onceki": e, "simdi": s})

        o.json_yaz(HAF / f"{ad}.json", {"urller": urller or onceki["urller"], "sayfalar": sayfalar or onceki["sayfalar"]})
        rapor.append({
            "rakip": r.get("ad"), "marka": r.get("marka"), "site": r["site"], "ilk_tarama": ilk_tarama,
            "toplam_sayfa": len(urller), "yeni_sayfalar": [] if ilk_tarama else yeni[:100],
            "kaldirilan_sayfalar": [] if ilk_tarama else kaldirilan[:100], "degisen_sayfalar": degisenler,
        })
    o.json_yaz(o.VERI / "rakip-degisiklikler.json", {"zaman": o.zaman_bilgisi(), "rakipler": rapor})
    print(f"{len(rapor)} rakip tarandı.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
