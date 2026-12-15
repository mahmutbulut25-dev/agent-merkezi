#!/usr/bin/env python3
"""Talep Analisti — "en çok tercih edilen ürünler" listesi (videolar ve paylaşımlar için ürün seçimi).

Patron talimatı (10 Aralık 2026): "reklamlara ve sepetlere baksınlar, en çok ne tercih ediliyorsa onu video yapsınlar".
Kaynak (patron seçimi): Google Merchant Center — son 30 günde ürün başına tıklama (Google reklamları + ücretsiz
listelemeler). SADECE OKUMA: Merchant API reports:search. Hiçbir ayar, ürün veya reklam değiştirilmez.

Kurulum: GSC_HESAP_JSON'daki hizmet hesabı, her markanın Merchant Center hesabına "Salt okunur" (Read only) kullanıcı
olarak eklenir; config/markalar.json → markalar.<marka>.merchant_id doldurulur.

Çıktı: hafiza/talep/populer-<marka>.json → {"kaynak", "tarih", "urunler": [ürün linki, ...]} (tıklamaya göre sıralı).
Merchant id'si olmayan marka atlanır. Hizmet hesabının e-posta adresi her çalışmada günlüğe yazılır (kurulum için).
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402
import urun_listesi as ul  # noqa: E402

KAPSAM = ["https://www.googleapis.com/auth/content"]
API = "https://merchantapi.googleapis.com/reports/v1beta/accounts/{id}/reports:search"


def jeton() -> str:
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    bilgi = json.loads(os.environ["GSC_HESAP_JSON"])
    e = str(bilgi.get("client_email") or "")
    print(f"hizmet hesabı: {e[:3]}…@{e.split('@')[-1] if '@' in e else '?'}")  # açık depo: tam adres loglara yazılmaz
    k = service_account.Credentials.from_service_account_info(bilgi, scopes=KAPSAM)
    k.refresh(Request())
    return k.token


def tiklamalar(tok: str, merchant_id: str, gun: int = 30) -> list[dict]:
    bit = date.today() - timedelta(days=1)
    bas = bit - timedelta(days=gun - 1)
    sorgu = ("SELECT offer_id, title, clicks, impressions FROM product_performance_view "
             f"WHERE date BETWEEN '{bas.isoformat()}' AND '{bit.isoformat()}' ORDER BY clicks DESC LIMIT 500")
    satirlar, sayfa = [], None
    while True:
        govde = {"query": sorgu, **({"pageToken": sayfa} if sayfa else {})}
        r = requests.post(API.format(id=merchant_id), json=govde, timeout=60,
                          headers={"Authorization": f"Bearer {tok}"})
        if r.status_code >= 400:
            raise RuntimeError(f"Merchant API {r.status_code}: {r.text[:300]}")
        d = r.json()
        for s in d.get("results", []):
            p = s.get("productPerformanceView", {})
            satirlar.append({"offer_id": p.get("offerId", ""), "baslik": p.get("title", ""),
                             "tiklama": int(p.get("clicks") or 0), "gosterim": int(p.get("impressions") or 0)})
        sayfa = d.get("nextPageToken")
        if not sayfa:
            return satirlar


def main() -> int:
    if not os.environ.get("GSC_HESAP_JSON"):
        print("GSC_HESAP_JSON yok; atlandı.")
        return 0
    tok = jeton()
    markalar = json.loads((o.KOK / "config" / "markalar.json").read_text(encoding="utf-8"))["markalar"]
    hedef = o.HAFIZA / "talep"
    hedef.mkdir(parents=True, exist_ok=True)
    for kod, m in markalar.items():
        mid = str(m.get("merchant_id") or "").strip()
        if not mid:
            print(f"{kod}: merchant_id yok, atlandı.")
            continue
        try:
            veri = tiklamalar(tok, mid)
        except Exception as e:  # noqa: BLE001
            print(f"⚠️ {kod}: {e}")
            continue
        try:  # offer_id → ürün linki (sitenin feed'i)
            harita = {u["id"]: ul.ana_link(u["link"]) for u in ul.feed_indir(m["urun_feed"]) if u.get("id")}
        except Exception as e:  # noqa: BLE001
            print(f"⚠️ {kod}: feed okunamadı ({e})")
            continue
        sirali, gorulen = [], set()
        for s in sorted(veri, key=lambda x: (-x["tiklama"], -x["gosterim"])):
            link = harita.get(s["offer_id"])
            if link and link not in gorulen and (s["tiklama"] or s["gosterim"]):
                gorulen.add(link)
                sirali.append(link)
        (hedef / f"populer-{kod}.json").write_text(json.dumps(
            {"kaynak": "Merchant Center — son 30 gün tıklama/gösterim (salt okunur)", "tarih": date.today().isoformat(),
             "urunler": sirali[:200]}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{kod}: {len(sirali)} ürün sıralandı (ilk: {sirali[:3]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
