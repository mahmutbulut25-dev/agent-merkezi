#!/usr/bin/env python3
"""Hazırlık: her markanın ürün feed'inden bugünün ADAY ürünlerini seçer → calisma/veri/urunler-<marka>.json

Kaynak: config/markalar.json → "urun_feed" (Google Merchant XML feed'i; sitenin gerçek verisi).
Seçim kuralları (agent'a binlerce ürün değil, iyi bir kısa liste gider):
  - stokta olmayanlar çıkar
  - markanın "haric_kelimeler" listesindeki ürünler çıkar (ör. ferroshop'ta deterjan)
  - varyantlar tek ürün sayılır (aynı ürün sayfası / aynı fotoğraf)
  - son 30 günde taslağı hazırlanmış ürünler çıkar (hafiza/sosyal-medya/hazirlananlar.jsonl)
  - "oncelikli_kelimeler" geçen ürünler öne alınır (ör. ferroshop'ta Noel ve hediye)
Ayrıca her markanın TAM kataloğunu (ürün sayfası başına bütün varyantlar ve fiyatlar) yazar →
calisma/veri/katalog-<marka>.json. Ürün Bilgi Bekçisi (urun_dogrula.py) taslakları bununla karşılaştırır.
Feed okunamazsa (ör. Cloudflare doğrulaması) bu açıkça hata olarak raporlanır.
"""
from __future__ import annotations

import json
import random
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

UA = "Mozilla/5.0 (compatible; AgentMerkezi/1.0; +https://github.com)"
G = "{http://base.google.com/ns/1.0}"
ADAY_SAYISI = 15
TEKRAR_GUN = 30
GECMIS = o.HAFIZA / "sosyal-medya" / "hazirlananlar.jsonl"


class FeedEngeli(RuntimeError):
    pass


def _metin(item, ad: str) -> str:
    e = item.find(G + ad)
    if e is None:
        e = item.find(ad)
    return (e.text or "").strip() if e is not None and e.text else ""


OZELLIK_ALANLARI = {"gtin": "gtin", "mpn": "mpn", "color": "renk", "material": "malzeme", "size": "olcu",
                    "pattern": "desen", "unit_pricing_measure": "birim", "condition": "durum",
                    "google_product_category": "google_kategori"}


def _ozellikler(item) -> dict:
    o = {}
    for alan, ad in OZELLIK_ALANLARI.items():
        v = _metin(item, alan)
        if v:
            o[ad] = v
    # g:product_detail → {attribute_name: attribute_value}
    for d in item.findall(G + "product_detail"):
        a = d.find(G + "attribute_name")
        v = d.find(G + "attribute_value")
        if a is not None and v is not None and a.text and v.text:
            o[a.text.strip()[:60]] = v.text.strip()[:200]
    return o


def feed_cozumle(icerik: bytes) -> list[dict]:
    kok = ET.fromstring(icerik)
    urunler = []
    for item in kok.iter("item"):
        urun = {
            "id": _metin(item, "id"),
            "baslik": _metin(item, "title"),
            "aciklama": re.sub(r"\s+", " ", _metin(item, "description"))[:400],
            "fiyat": _metin(item, "sale_price") or _metin(item, "price"),
            # Sadece feed'de GERÇEK indirim (sale_price) varsa eski fiyat dolu olur; yoksa indirim gösterilemez.
            "eski_fiyat": _metin(item, "price") if _metin(item, "sale_price") else "",
            "link": _metin(item, "link"),
            "foto": _metin(item, "image_link"),
            "stok": _metin(item, "availability").lower(),
            "kategori": _metin(item, "product_type") or _metin(item, "google_product_category"),
            "marka": _metin(item, "brand"),
            # Ürün bilgisi (sosyal medya ve SEO için): tam açıklama, teknik özellikler, ek fotoğraflar
            "aciklama_tam": re.sub(r"\s+", " ", _metin(item, "description"))[:2000],
            "ozellikler": _ozellikler(item),
            "ek_fotolar": [e.text.strip() for e in item.findall(G + "additional_image_link") if e.text][:5],
        }
        if urun["baslik"] and urun["link"] and urun["foto"].startswith("https://"):
            urunler.append(urun)
    return urunler


def feed_indir(url: str) -> list[dict]:
    r = requests.get(url, timeout=90, headers={"User-Agent": UA})
    if r.status_code in (403, 429, 503) and ("cloudflare" in r.headers.get("server", "").lower()
                                             or r.headers.get("cf-mitigated") == "challenge"):
        raise FeedEngeli(f"Cloudflare doğrulaması feed'i engelledi ({r.status_code}): {url}")
    r.raise_for_status()
    try:
        return feed_cozumle(r.content)
    except ET.ParseError as e:
        raise FeedEngeli(f"feed XML olarak okunamadı ({e}); büyük ihtimalle doğrulama sayfası döndü: {url}")


def son_hazirlananlar(marka: str, bugun: date) -> set[str]:
    sinir = (bugun - timedelta(days=TEKRAR_GUN)).isoformat()
    linkler = set()
    if not GECMIS.exists():
        return linkler
    for satir in GECMIS.read_text(encoding="utf-8").splitlines():
        try:
            k = json.loads(satir)
        except json.JSONDecodeError:
            continue
        if k.get("marka") == marka and str(k.get("tarih", "")) >= sinir and k.get("link"):
            linkler.add(ana_link(k["link"]))
    return linkler


def ana_link(link: str) -> str:
    return link.split("?", 1)[0].rstrip("/")


def stokta_mi(u: dict) -> bool:
    return not u["stok"] or u["stok"].replace("_", " ") in ("in stock", "preorder", "backorder")


def katalog_olustur(urunler: list[dict]) -> dict[str, dict]:
    """Ürün sayfası (ana link) → ürün + bütün varyantları. Varyantlar feed'deki başlık ve fiyatla aynen."""
    k: dict[str, dict] = {}
    for u in urunler:
        anahtar = ana_link(u["link"])
        g = k.setdefault(anahtar, {"link": anahtar, "baslik": u["baslik"], "aciklama": u.get("aciklama_tam") or u["aciklama"],
                                   "foto": u["foto"], "kategori": u["kategori"], "marka_adi": u.get("marka", ""),
                                   "ozellikler": {}, "ek_fotolar": u.get("ek_fotolar", []), "varyantlar": []})
        if len(u.get("aciklama_tam") or "") > len(g["aciklama"]):
            g["aciklama"] = u["aciklama_tam"]
        for ad, deger in (u.get("ozellikler") or {}).items():
            g["ozellikler"].setdefault(ad, deger)
        g["varyantlar"].append({"baslik": u["baslik"], "fiyat": u["fiyat"], "eski_fiyat": u.get("eski_fiyat", ""),
                                "stokta": stokta_mi(u), "ozellikler": u.get("ozellikler", {})})
    return k


def _sade(m: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", m.lower()) if not unicodedata.combining(c))


def _iceriyor(urun: dict, kelimeler: list[str]) -> bool:
    """Aksan duyarsız (ă/ș/ț/î/â = a/s/t/i/a) kelime araması."""
    metin = _sade(f"{urun['baslik']} {urun['kategori']} {urun['marka']}")
    return any(_sade(k) in metin for k in kelimeler)


def sezon_disi(urun: dict, kelimeler: list[str]) -> bool:
    """Sezonu geçmiş ürün mü (ör. FerroShop'ta 21.12.2026'dan sonra Crăciun). KELİME BAŞI eşleşme: 'mos' → 'Moș' evet,
    'frumos' hayır; 'ren' → 'ren' evet, 'tren' hayır. Başlık + kategoriye bakar."""
    if not kelimeler:
        return False
    metin = " " + re.sub(r"[^a-z0-9]+", " ", _sade(f"{urun.get('baslik', '')} {urun.get('kategori', '')}")) + " "
    for k in kelimeler:
        kk = re.sub(r"[^a-z0-9]+", " ", _sade(k)).strip()
        if kk and re.search(r"(?<![a-z0-9])" + re.escape(kk) + (r"(?![a-z0-9])" if len(kk) <= 3 else ""), metin):
            return True
    return False


def talep_sirasi(marka: str) -> dict[str, int]:
    """Satış Beyni'nin çıkardığı talep sırası (hafiza/talep/populer-<marka>.json): link → sıra. Yoksa boş."""
    try:
        v = json.loads((o.HAFIZA / "talep" / f"populer-{marka}.json").read_text(encoding="utf-8"))
        return {ana_link(x): i for i, x in enumerate(v.get("urunler", []))}
    except Exception:  # noqa: BLE001
        return {}


def adaylari_sec(urunler: list[dict], ayar: dict, haric_linkler: set[str], n: int, tohum: str,
                 talep: dict[str, int] | None = None) -> list[dict]:
    haric = ayar.get("haric_kelimeler") or []
    sezon = ayar.get("sezon_disi_kelimeler") or []
    oncelikli = ayar.get("oncelikli_kelimeler") or []
    gruplar: dict[str, dict] = {}
    for u in urunler:
        if not stokta_mi(u):
            continue
        if haric and _iceriyor(u, haric):
            continue
        if sezon_disi(u, sezon):
            continue
        anahtar = ana_link(u["link"])
        if anahtar in haric_linkler:
            continue
        g = gruplar.setdefault(anahtar, {**u, "link": anahtar if "?" in u["link"] else u["link"], "varyant_sayisi": 0})
        g["varyant_sayisi"] += 1
        g.setdefault("varyantlar", []).append({"baslik": u["baslik"], "fiyat": u["fiyat"]})
    adaylar = list(gruplar.values())
    rnd = random.Random(tohum)
    rnd.shuffle(adaylar)
    if talep:  # en çok aranan ürünler önce; listede olmayanlar karışık sırayla arkada
        adaylar.sort(key=lambda u: talep.get(ana_link(u["link"]), len(talep)))
    if oncelikli:
        adaylar.sort(key=lambda u: 0 if _iceriyor(u, oncelikli) else 1)
    for u in adaylar:
        u["oncelikli"] = bool(oncelikli) and _iceriyor(u, oncelikli)
    return adaylar[:n]


def main() -> int:
    bugun = date.today()
    hatalar = []
    for marka, b in o.markalar_yukle().items():
        if not b.get("aktif", True):
            continue
        kayit = {"marka": marka, "kaynak": b.get("urun_feed") or "", "toplam_urun": 0, "adaylar": []}
        try:
            if not b.get("urun_feed"):
                raise FeedEngeli("markalar.json'da urun_feed tanımlı değil")
            urunler = feed_indir(b["urun_feed"])
            kayit["toplam_urun"] = len(urunler)
            o.json_yaz(o.VERI / f"katalog-{marka}.json", {"marka": marka, "katalog": katalog_olustur(urunler)})
            kayit["adaylar"] = adaylari_sec(urunler, b, son_hazirlananlar(marka, bugun), ADAY_SAYISI,
                                            f"{bugun.isoformat()}-{marka}", talep_sirasi(marka))
        except Exception as e:  # noqa: BLE001
            kayit["hata"] = str(e)[:300]
            hatalar.append(f"{marka}: {kayit['hata']}")
        o.json_yaz(o.VERI / f"urunler-{marka}.json", kayit)
        print(f"{marka}: {kayit['toplam_urun']} ürün, {len(kayit['adaylar'])} aday" + (f" — HATA: {kayit['hata']}" if "hata" in kayit else ""))
    if hatalar:
        print("\n".join(hatalar), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
