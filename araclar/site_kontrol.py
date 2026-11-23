#!/usr/bin/env python3
"""Hazırlık: aktif markaların sitelerini kontrol eder → calisma/veri/site_kontrol.json

Ölçülenler: erişilebilirlik, HTTP kodu, yanıt süresi, sayfa başlığı var mı,
SSL sertifikasının bitmesine kalan gün, sitemap.xml erişilebilir mi.
"""
from __future__ import annotations

import re
import socket
import ssl
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

UA = "Mozilla/5.0 (compatible; AgentMerkezi-SiteSagligi/1.0)"


def ssl_kalan_gun(alan: str) -> int | None:
    try:
        baglam = ssl.create_default_context()
        with socket.create_connection((alan, 443), timeout=10) as s:
            with baglam.wrap_socket(s, server_hostname=alan) as ss:
                bitis = ss.getpeercert()["notAfter"]
        bitis_dt = datetime.strptime(bitis, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        return (bitis_dt - datetime.now(timezone.utc)).days
    except Exception:  # noqa: BLE001
        return None


def cloudflare_korumasi_mi(kod: int, basliklar, sayfa_basligi) -> bool:
    """Cloudflare bot korumasının doğrulama sayfası mı? (Site ayakta; sadece bot'umuz sorgulanıyor.)"""
    if kod not in (403, 429, 503):
        return False
    if str(basliklar.get("cf-mitigated", "")).lower() == "challenge":
        return True
    sunucu = str(basliklar.get("server", "")).lower()
    return sunucu == "cloudflare" and (sayfa_basligi or "").strip().lower().startswith("just a moment")


def sayfa_kontrol(url: str) -> dict:
    sonuc = {"url": url}
    try:
        t0 = time.time()
        r = requests.get(url, timeout=30, headers={"User-Agent": UA}, allow_redirects=True)
        sonuc["sure_ms"] = round((time.time() - t0) * 1000)
        sonuc["kod"] = r.status_code
        sonuc["son_url"] = r.url
        sonuc["boyut_kb"] = round(len(r.content) / 1024)
        m = re.search(r"<title[^>]*>(.*?)</title>", r.text, re.I | re.S)
        sonuc["baslik"] = m.group(1).strip()[:120] if m else None
        sonuc["cloudflare_korumasi"] = cloudflare_korumasi_mi(r.status_code, r.headers, sonuc["baslik"])
    except requests.RequestException as e:
        sonuc["hata"] = str(e)[:200]
    return sonuc


def kontrol_et(marka: str, bilgi: dict) -> dict:
    site = bilgi["site"].rstrip("/")
    alan = urlparse(site).hostname
    ana = sayfa_kontrol(site + "/")
    sitemap = sayfa_kontrol(site + "/sitemap.xml")
    sorunlar = []
    korumali = bool(ana.get("cloudflare_korumasi"))
    if "hata" in ana:
        sorunlar.append(f"site açılmıyor: {ana['hata']}")
    elif korumali:
        pass  # Cloudflare doğrulama sayfası: sunucu yanıt veriyor, bu bir arıza değil
    else:
        if ana["kod"] >= 400:
            sorunlar.append(f"ana sayfa HTTP {ana['kod']}")
        if ana.get("sure_ms", 0) > 4000:
            sorunlar.append(f"yavaş: {ana['sure_ms']} ms")
        if not ana.get("baslik"):
            sorunlar.append("sayfa başlığı (title) bulunamadı")
    if not sitemap.get("cloudflare_korumasi") and ("hata" in sitemap or sitemap.get("kod", 500) >= 400):
        sorunlar.append("sitemap.xml erişilemiyor")
    kalan = ssl_kalan_gun(alan) if alan else None
    if kalan is None:
        sorunlar.append("SSL sertifikası okunamadı")
    elif kalan < 14:
        sorunlar.append(f"SSL sertifikası {kalan} gün içinde bitiyor")
    return {"marka": marka, "site": site, "ana_sayfa": ana, "sitemap": sitemap,
            "ssl_kalan_gun": kalan, "cloudflare_korumasi": korumali, "sorunlar": sorunlar}


def main() -> int:
    sonuclar = [kontrol_et(m, b) for m, b in o.markalar_yukle().items() if b.get("aktif", True)]
    o.json_yaz(o.VERI / "site_kontrol.json", {"zaman": o.zaman_bilgisi(), "siteler": sonuclar})
    print(f"{len(sonuclar)} site kontrol edildi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
