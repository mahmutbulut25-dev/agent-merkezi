"""WordPress.com bloglarına Search Console / Bing doğrulama kodu ekler (site ayarı, yazılara dokunmaz).

Kodlar config/blog-agi.json'da blogun "dogrulama" alanındadır, ör. {"google": "...", "bing": "..."}.
Bu kodlar GİZLİ DEĞİLDİR (sitenin herkese açık <meta> etiketinde görünür). Erişim anahtarı yayın anında kapıdan
kısa ömürlü alınır; bu araç anahtarı görmez, yazmaz.
Kullanım: python3 araclar/blog_dogrulama.py [--marka emmar] [--deneme]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_ad_duzelt  # noqa: E402
import dagitim  # noqa: E402
import ortak as o  # noqa: E402

API = "https://public-api.wordpress.com/rest/v1.1/sites"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--marka", default="")
    ap.add_argument("--deneme", action="store_true")
    a = ap.parse_args()
    agi = o.json_oku(o.KOK / "config" / "blog-agi.json", {}) or {}
    hata = 0
    for marka, bloglar in agi.items():
        if marka.startswith("_") or not isinstance(bloglar, dict) or (a.marka and marka != a.marka):
            continue
        wp = bloglar.get("wordpress") or {}
        if not wp.get("adres"):
            continue
        kodlar = {k: v for k, v in (wp.get("dogrulama") or {}).items() if v}
        h = dagitim.hesap_getir(marka, "wordpress")
        bas = {"Authorization": f"Bearer {h['token']}"}
        mevcut = requests.get(f"{API}/{h['site']}/settings", headers=bas, timeout=60)
        ayar = (mevcut.json().get("settings") or {}) if mevcut.ok else {}
        eski = ayar.get("verification_services_codes")
        govde: dict = {}
        if kodlar:
            yeni = dict(eski) if isinstance(eski, dict) else {}
            yeni.update(kodlar)
            if yeni != eski:
                govde["verification_services_codes"] = yeni
        # 11.12.2026 marka takası: blog sloganında (tagline) eski marka adı kaldıysa düzelt
        slogan = ayar.get("blogdescription") or (mevcut.json().get("description") if mevcut.ok else "") or ""
        if marka in blog_ad_duzelt.DEGISIM and slogan:
            yeni_slogan, n = blog_ad_duzelt.degistir(marka, slogan)
            if n:
                govde["blogdescription"] = yeni_slogan
        print(f"{marka} {h['site']}: doğrulama={json.dumps(eski, ensure_ascii=False)} slogan={slogan!r} → "
              f"{json.dumps(govde, ensure_ascii=False)}")
        if a.deneme or not govde:
            continue
        r = requests.post(f"{API}/{h['site']}/settings", headers=bas, timeout=60, json=govde)
        sonuc = (r.json().get("updated") or {}) if r.ok else r.text[:300]
        print(f"  → {r.status_code} {json.dumps(sonuc, ensure_ascii=False)[:300]}")
        hata += 0 if r.ok else 1
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
