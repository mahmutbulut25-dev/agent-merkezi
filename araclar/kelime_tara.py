#!/usr/bin/env python3
"""Tek konu için derin anahtar kelime taraması (Google arama önerileri, Romanya, Romence).

Kullanım: python3 araclar/kelime_tara.py --tohum "cutii pizza" --tohum "cutie pizza" --ad pizza
Her tohum için: niyet kalıpları + alfabe genişletmesi (tohum a..z). Sonuç kelimeler, kaç farklı
sorguda önerildiği (sıklık) ve niyet grubuyla calisma/veri/kelime-tara-<ad>.json dosyasına yazılır.
Not: sıklık arama HACMİ DEĞİLDİR; sadece Google'ın bu kelimeyi ne kadar sık önerdiğini gösterir.
Sitelerimize istek atılmaz; istekler arası bekleme vardır.
"""
from __future__ import annotations

import argparse
import json
import string
import sys
import time
from collections import Counter
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from seo_anahtar import UA, niyet_bul, oneriler, sade  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
KALIPLAR = ["{t}", "{t} pret", "{t} en gros", "{t} ieftine", "{t} personalizate", "{t} cu logo", "{t} carton",
            "{t} bucuresti", "{t} producator", "{t} dimensiuni", "{t} 32", "{t} 40", "{t} 50", "{t} emag",
            "{t} pentru", "cum {t}", "ce {t}", "unde {t}", "{t} reciclare", "{t} eco", "{t} kraft",
            "{t} albe", "{t} imprimate", "{t} 100 buc", "{t} online", "{t} la bax"]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--tohum", action="append", required=True)
    p.add_argument("--ad", required=True)
    p.add_argument("--bekle", type=float, default=1.0)
    a = p.parse_args()
    sorgular: list[str] = []
    for t in a.tohum:
        t = sade(t)
        sorgular += [k.format(t=t) for k in KALIPLAR] + [f"{t} {h}" for h in string.ascii_lowercase]
    sorgular = list(dict.fromkeys(sorgular))
    oturum = requests.Session()
    oturum.headers["User-Agent"] = UA
    sayac: Counter = Counter()
    hata = 0
    for s in sorgular:
        try:
            for k in oneriler(s, oturum):
                sayac[sade(k)] += 1
        except Exception:  # noqa: BLE001
            hata += 1
        time.sleep(a.bekle)
    sonuc = [{"kelime": k, "siklik": n, "niyet": niyet_bul(k)} for k, n in sayac.most_common()]
    cikti = KOK / "calisma" / "veri" / f"kelime-tara-{a.ad}.json"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(json.dumps({"sorgu": len(sorgular), "hata": hata, "kelimeler": sonuc},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(sorgular)} sorgu, {hata} hata, {len(sonuc)} kelime")
    for r in sonuc:
        print(f"{r['siklik']:>3}  {r['kelime']}  [{','.join(r['niyet'])}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
