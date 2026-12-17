#!/usr/bin/env python3
"""Hazırlık: Google Search Console'dan anahtar kelime sıralamaları → calisma/veri/gsc-<marka>.json

Ücretsiz ve resmi veri: her sorgu için tıklama, gösterim, TO ve ortalama sıra.
Son N gün ile ondan önceki N gün karşılaştırılır.

Gerekenler:
  - GitHub Secrets: GSC_HESAP_JSON  (Google Cloud hizmet hesabı anahtarı, JSON içeriğinin tamamı)
  - Hizmet hesabının e-postası Search Console'da mülke "Kullanıcı" olarak eklenmeli
  - config/markalar.json'da markaya "gsc_mulk": "sc-domain:ambalajshop.ro"
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

KAPSAM = ["https://www.googleapis.com/auth/webmasters.readonly"]


def erisim_jetonu() -> str:
    from google.auth.transport.requests import Request
    from google.oauth2 import service_account

    bilgi = json.loads(os.environ["GSC_HESAP_JSON"])
    kimlik = service_account.Credentials.from_service_account_info(bilgi, scopes=KAPSAM)
    kimlik.refresh(Request())
    return kimlik.token


def sorgula(jeton: str, mulk: str, bas: date, bit: date, boyutlar: list[str], satir: int = 1000) -> list[dict]:
    r = requests.post(
        f"https://searchconsole.googleapis.com/webmasters/v3/sites/{quote(mulk, safe='')}/searchAnalytics/query",
        headers={"Authorization": f"Bearer {jeton}"},
        json={"startDate": bas.isoformat(), "endDate": bit.isoformat(), "dimensions": boyutlar, "rowLimit": satir},
        timeout=60,
    )
    r.raise_for_status()
    return [
        {**dict(zip(boyutlar, s["keys"])), "tiklama": s["clicks"], "gosterim": s["impressions"],
         "to": round(s["ctr"] * 100, 2), "sira": round(s["position"], 1)}
        for s in r.json().get("rows", [])
    ]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--gun", type=int, default=28)
    gun = p.parse_args().gun

    if not os.environ.get("GSC_HESAP_JSON"):
        # Anahtar yoksa: Mac görevinin GSC arayüzünden okuduğu veri (araclar/gsc_metin.py) kullanılır.
        hazir = sorted((o.KOK / "hafiza" / "seo-analist" / "gsc").glob("*.json")) if hasattr(o, "KOK") else []
        hazir = [h for h in hazir if not h.stem.endswith("-onceki")]
        for h in hazir:
            (o.VERI / f"gsc-{h.stem}.json").write_text(h.read_text(encoding="utf-8"), encoding="utf-8")
        if hazir:
            print("GSC: arayüzden alınan veri kullanıldı:", ", ".join(h.stem for h in hazir))
            return 0
        (o.VERI / "gsc-NOT.txt").write_text(
            "Search Console bağlantısı henüz kurulmadı (GSC_HESAP_JSON yok). KURULUM.md → Bölüm 7.", encoding="utf-8")
        print("GSC_HESAP_JSON yok; atlandı.")
        return 0

    jeton = erisim_jetonu()
    bit = date.today() - timedelta(days=3)  # GSC verisi ~2-3 gün gecikmeli gelir
    bas = bit - timedelta(days=gun - 1)
    onceki_bit = bas - timedelta(days=1)
    onceki_bas = onceki_bit - timedelta(days=gun - 1)

    for marka, b in o.markalar_yukle().items():
        mulk = b.get("gsc_mulk")
        if not b.get("aktif", True) or not mulk:
            continue
        try:
            simdi_sorgu = sorgula(jeton, mulk, bas, bit, ["query"])
            onceki = {s["query"]: s for s in sorgula(jeton, mulk, onceki_bas, onceki_bit, ["query"])}
            for s in simdi_sorgu:
                e = onceki.get(s["query"])
                s["onceki_sira"] = e["sira"] if e else None
                s["sira_degisim"] = round(e["sira"] - s["sira"], 1) if e else None  # + = yükseldi
            sayfalar = sorgula(jeton, mulk, bas, bit, ["page"], 200)
            firsatlar = sorted(
                [s for s in simdi_sorgu if 4 <= s["sira"] <= 20 and s["gosterim"] >= 30],
                key=lambda s: -s["gosterim"],
            )[:50]
            o.json_yaz(o.VERI / f"gsc-{marka}.json", {
                "marka": marka, "mulk": mulk, "donem": [bas.isoformat(), bit.isoformat()],
                "onceki_donem": [onceki_bas.isoformat(), onceki_bit.isoformat()],
                "sorgular": simdi_sorgu[:500], "sayfalar": sayfalar,
                "firsatlar_sira_4_20": firsatlar,
            })
            print(f"{marka}: {len(simdi_sorgu)} sorgu")
        except Exception as e:  # noqa: BLE001
            print(f"{marka}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
