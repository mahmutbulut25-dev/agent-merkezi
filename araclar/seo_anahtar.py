#!/usr/bin/env python3
"""Hazırlık: Günlük anahtar kelime araştırması (Romanya, Romence) — ücretsiz, anahtarsız.

Kaynak: Google'ın arama kutusu önerileri (insanların gerçekten yazdığı aramalar). Her gün her marka için
tohum kelimeler + soru/niyet kalıpları ile sınırlı sayıda (varsayılan marka başına 45) istek atılır,
istekler arası bekleme vardır; sitelerimize HİÇ istek atılmaz.

Çıktılar:
  calisma/veri/seo-anahtar-<marka>.json  → bugünün sonuçları: yeni kelimeler, niyet grupları, ürün eşleşmesi
  hafiza/seo-analist/anahtar-kelimeler/<marka>.json → birikimli kelime veritabanı (ilk/son görülme, tekrar)

Tohumlar: config/markalar.json → "seo_tohumlar" + katalogdaki en kalabalık kategoriler. Her gün tohum listesi
dönerek ilerler (rotasyon), böylece birkaç günde bütün tohumlar taranır.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

ONERI_URL = "https://suggestqueries.google.com/complete/search"
KALIPLAR = ["{t}", "{t} pret", "{t} en gros", "{t} online", "{t} ieftine", "cel mai bun {t}", "{t} pentru",
            "cum {t}", "ce {t}", "unde gasesc {t}", "{t} personalizate", "{t} bucuresti"]
NIYET = {
    "satin_alma": ["pret", "ieftin", "online", "comanda", "cumpara", "magazin", "en gros", "angro", "oferta", "reducere"],
    "bilgi": ["cum", "ce ", "care", "de ce", "ghid", "diferenta", "tipuri", "dimensiuni", "marimi", "cat "],
    "yerel": ["bucuresti", "cluj", "iasi", "timisoara", "constanta", "brasov", "ilfov", "langa mine"],
    "ozel": ["personalizat", "cu logo", "imprimat"],
}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def sade(m: str) -> str:
    n = unicodedata.normalize("NFKD", (m or "").lower())
    return "".join(c for c in n if not unicodedata.combining(c)).strip()


def oneriler(sorgu: str, oturum: requests.Session) -> list[str]:
    r = oturum.get(ONERI_URL, params={"client": "firefox", "hl": "ro", "gl": "ro", "q": sorgu}, timeout=20)
    r.raise_for_status()
    veri = r.json()
    return [str(x).strip() for x in (veri[1] if len(veri) > 1 else []) if str(x).strip()]


def niyet_bul(kelime: str) -> list[str]:
    s = sade(kelime)
    return [n for n, isaretler in NIYET.items() if any(i in s for i in isaretler)] or ["genel"]


def katalog_kategorileri(marka: str, adet: int = 12) -> list[str]:
    try:
        k = json.loads((o.VERI / f"katalog-{marka}.json").read_text(encoding="utf-8")).get("katalog", {})
    except Exception:  # noqa: BLE001
        return []
    sayac: dict[str, int] = {}
    for u in k.values():
        kat = (u.get("kategori") or "").split(">")[-1].strip()
        if kat and len(kat) < 40:
            sayac[kat] = sayac.get(kat, 0) + 1
    return [k for k, _ in sorted(sayac.items(), key=lambda x: -x[1])[:adet]]


def urun_eslesmesi(marka: str) -> list[set[str]]:
    """Katalogdaki ürün başlıklarının kelime kümeleri (bir arama için ürünümüz var mı?)."""
    try:
        k = json.loads((o.VERI / f"katalog-{marka}.json").read_text(encoding="utf-8")).get("katalog", {})
    except Exception:  # noqa: BLE001
        return []
    return [set(re.findall(r"[a-z]{3,}", sade(u.get("baslik", "")))) for u in k.values()]


def urunumuz_var_mi(kelime: str, basliklar: list[set[str]]) -> bool:
    kk = {w for w in re.findall(r"[a-z]{3,}", sade(kelime)) if w not in {"pret", "pentru", "online", "ieftine", "cel", "mai", "bun"}}
    if not kk:
        return False
    return any(len(kk & b) >= max(1, min(2, len(kk))) for b in basliklar)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--istek", type=int, default=45, help="marka başına günlük en fazla istek")
    p.add_argument("--bekle", type=float, default=1.2)
    a = p.parse_args()
    bugun = date.today().isoformat()
    oturum = requests.Session()
    oturum.headers["User-Agent"] = UA
    hata = 0
    for marka, ayar in o.markalar_yukle().items():
        if not ayar.get("aktif", True):
            continue
        tohumlar = list(dict.fromkeys((ayar.get("seo_tohumlar") or []) + katalog_kategorileri(marka)))
        if not tohumlar:
            continue
        # rotasyon: her gün farklı tohumlardan başla
        bas = date.today().toordinal() % len(tohumlar)
        sira = tohumlar[bas:] + tohumlar[:bas]
        sorgular = [k.format(t=sade(t)) for t in sira for k in KALIPLAR][: a.istek]
        db_yol = o.HAFIZA / "seo-analist" / "anahtar-kelimeler" / f"{marka}.json"
        try:
            db = json.loads(db_yol.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            db = {}
        basliklar = urun_eslesmesi(marka)
        yeni, bugunku = [], {}
        engel = None
        for sorgu in sorgular:
            try:
                for kel in oneriler(sorgu, oturum):
                    anahtar = sade(kel)
                    if anahtar in bugunku:
                        continue
                    bugunku[anahtar] = {"kelime": kel, "tohum": sorgu, "niyet": niyet_bul(kel),
                                        "urunumuz_var": urunumuz_var_mi(kel, basliklar)}
                    kayit = db.get(anahtar)
                    if kayit:
                        kayit["son"] = bugun
                        kayit["gorulme"] = kayit.get("gorulme", 1) + 1
                    else:
                        db[anahtar] = {"kelime": kel, "ilk": bugun, "son": bugun, "gorulme": 1,
                                       "niyet": bugunku[anahtar]["niyet"], "urunumuz_var": bugunku[anahtar]["urunumuz_var"]}
                        yeni.append(bugunku[anahtar])
            except Exception as e:  # noqa: BLE001
                engel = str(e)[:200]
                break
            time.sleep(a.bekle)
        db_yol.parent.mkdir(parents=True, exist_ok=True)
        db_yol.write_text(json.dumps(db, ensure_ascii=False, indent=0), encoding="utf-8")
        gruplar: dict[str, int] = {}
        for v in bugunku.values():
            for n in v["niyet"]:
                gruplar[n] = gruplar.get(n, 0) + 1
        o.json_yaz(o.VERI / f"seo-anahtar-{marka}.json", {
            "marka": marka, "tarih": bugun, "sorgu_sayisi": len(sorgular), "tohumlar_bugun": sira[:4],
            "bugun_bulunan": len(bugunku), "yeni_kelime": len(yeni), "toplam_veritabani": len(db),
            "niyet_dagilimi": gruplar,
            "yeni_kelimeler": yeni[:150],
            "urunumuz_olmayan_talepler": [v["kelime"] for v in bugunku.values() if not v["urunumuz_var"]][:60],
            "hata": engel,
        })
        print(f"{marka}: {len(bugunku)} öneri, {len(yeni)} yeni, veritabanı {len(db)}" + (f" (durdu: {engel})" if engel else ""))
        hata += 1 if engel and not bugunku else 0
    return 0 if hata == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
