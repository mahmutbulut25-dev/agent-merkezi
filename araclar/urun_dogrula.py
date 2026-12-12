"""Ürün Bilgi Bekçisi — sosyal medya taslağındaki ürün bilgisini sitenin GERÇEK verisiyle karşılaştırır.

Yapay zekâ değil, sabit kurallar. Patronun kuralı: "ürünler hakkında sıfır yanlış".
Bir taslak (meta_paylas) patrona gitmeden ÖNCE ve patron onayladıktan sonra paylaşımdan HEMEN ÖNCE
(o anki canlı feed ile) buradan geçer. Tek bir hata bile varsa taslak durdurulur.

Kontroller:
  1. urun_link markanın sitesinde mi, katalogda var mı, stokta mı?
  2. foto_url markanın kendi sitesinden mi?
  3. Metindeki ve görsel yazılarındaki HER SAYI (fiyat, ölçü, adet, saat, yüzde) ürünün feed verisinde
     (varyant başlıkları, açıklama, fiyatlar) veya markanın onaylı sayılarında geçiyor mu?
  4. "RON / lei" yanındaki her tutar gerçek bir varyant fiyatı mı? "De la X" en düşük stoktaki fiyat mı?
  5. Yasak ifadeler: link, "en ucuz / nr. 1 / garantat" gibi kanıtlanamaz iddialar, sahte yorum, şirket adı,
     kaynakta olmayan "gratuit / reducere".
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

import ortak as o

# Kaynakta yoksa ASLA yazılmayacak ifadeler (aksansız, küçük harf karşılaştırılır).
YASAK_IFADELER = {
    "http": "link (URL) yazılmaz",
    "www.": "link (URL) yazılmaz",
    "cel mai ieftin": "kanıtlanamaz üstünlük iddiası",
    "cele mai ieftine": "kanıtlanamaz üstünlük iddiası",
    "cel mai mic pret": "kanıtlanamaz üstünlük iddiası",
    "cel mai bun pret": "kanıtlanamaz üstünlük iddiası",
    "cele mai bune preturi": "kanıtlanamaz üstünlük iddiası",
    "nr. 1": "kanıtlanamaz üstünlük iddiası",
    "nr.1": "kanıtlanamaz üstünlük iddiası",
    "numarul 1": "kanıtlanamaz üstünlük iddiası",
    "lider": "kanıtlanamaz üstünlük iddiası",
    "garantat": "garanti iddiası",
    "garantie": "garanti iddiası",
    "recenzi": "yorum/değerlendirme iddiası (sahte yorum yasak)",
    "clientul nostru": "müşteri referansı iddiası (sahte yorum yasak)",
    "clientii nostri": "müşteri referansı iddiası (sahte yorum yasak)",
    "clientii spun": "müşteri referansı iddiası (sahte yorum yasak)",
    "novapak": "şirket adı müşteriye gösterilmez",
}
# Bunlar ancak ürünün kendi verisinde geçiyorsa yazılabilir (kampanya ve ÜRÜN ÖZELLİĞİ iddiaları).
KAYNAKTA_OLMALI = ["gratuit", "reducere", "promo", "oferta", "lichidare", "stoc limitat", "ultimele",
                   "sigur pentru alimente", "contact alimentar", "rezistent", "durabil", "impermeabil",
                   "etans", "biodegradabil", "compostabil", "reciclabil", "ecologic", "eco-friendly",
                   "microunde", "cuptor", "congelator", "grasime", "premium", "calitate superioara",
                   "certificat", "fsc", "fabricat in romania", "produs in romania", "handmade", "manual",
                   "termoizol", "pastreaza", "izotermic"]
# Görsel yazılarında ürün verisinde olmasa da kullanılabilecek genel kelimeler (buton, birim, bağlaç, marka).
GORSEL_GENEL = {"de", "la", "ron", "lei", "tva", "inclus", "buc", "set", "seturi", "bax", "comanda", "acum", "pe",
                "si", "sau", "cu", "in", "din", "pentru", "livrare", "toata", "romania", "cm", "mm", "ml", "kg",
                "x", "ambalajshop", "ro", "emmar", "ferroshop", "shop", "ambalaj", "nou", "disponibil", "disponibile",
                "doar", "pret", "acum", "comanda", "pe", "site", "online", "loc", "inainte"}


# Romence çekim ekleri (tekil/çoğul/belirli): diblu↔dibluri, cifra↔cifre, lumanare↔lumanari, tacam↔tacamuri.
EKLER = {"", "a", "e", "i", "u", "uri", "ri", "le", "ul", "ului", "ele", "lor", "ii", "ia", "ie", "ile", "elor", "ilor"}


def ayni_kok(a: str, b: str) -> bool:
    """İki (aksansız) Romence kelime aynı kökten mi — sadece çekim eki farkı? ('carton'≠'cartofi')."""
    if a == b:
        return True
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    return i >= 4 and a[i:] in EKLER and b[i:] in EKLER


def sade(metin: str) -> str:
    """Aksanları kaldırır, küçük harfe çevirir (ș/ş, ț/ţ farkı da gider)."""
    n = unicodedata.normalize("NFKD", metin or "")
    return "".join(c for c in n if not unicodedata.combining(c)).lower()


def sayi_normal(t: str) -> str | None:
    """'6.576,57' → '6576.57', '38,12' → '38.12', '20.000' → '20000', '600,00' → '600'."""
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", t):
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", t):
        t = t.replace(",", "")
    else:
        t = t.replace(",", ".")
    try:
        d = Decimal(t)
    except InvalidOperation:
        return None
    s = format(d.normalize(), "f")
    return s


def sayilar(metin: str) -> set[str]:
    out = set()
    for t in re.findall(r"\d+(?:[.,]\d+)*", metin or ""):
        n = sayi_normal(t)
        if n is not None:
            out.add(n)
    return out


def tutarlar(metin: str) -> list[tuple[str, bool]]:
    """Metindeki para tutarları → [(normal_tutar, 'de la' ile mi başlıyor)]."""
    out = []
    s = sade(metin)
    for m in re.finditer(r"(de la\s*:?\s*)?(\d+(?:[.,]\d+)*)\s*(ron|lei)\b", s):
        n = sayi_normal(m.group(2))
        if n is not None:
            out.append((n, bool(m.group(1))))
    return out


def _host(url: str) -> str:
    try:
        return urlparse(url).netloc.lower().removeprefix("www.")
    except Exception:  # noqa: BLE001
        return ""


def katalog_yukle(marka: str) -> dict:
    yol = o.VERI / f"katalog-{marka}.json"
    if not yol.exists():
        raise FileNotFoundError(f"katalog-{marka}.json yok (ürün verisi hazırlanamadı)")
    return json.loads(yol.read_text(encoding="utf-8")).get("katalog", {})


def canli_katalog(marka: str) -> dict:
    """Paylaşımdan hemen önce: sitenin feed'ini o an indirip katalog çıkarır."""
    import urun_listesi as ul
    b = o.markalar_yukle()[marka]
    return ul.katalog_olustur(ul.feed_indir(b["urun_feed"]))


def kontrol(eylem: dict, katalog: dict | None = None) -> list[str]:
    """Hataların listesini döner. Boş liste = geçti."""
    if not isinstance(eylem, dict) or eylem.get("tur") != "meta_paylas":
        return []
    h: list[str] = []
    marka = eylem.get("marka")
    markalar = o.markalar_yukle()
    if marka not in markalar:
        return [f"bilinmeyen marka: {marka}"]
    ayar = markalar[marka]
    site = _host(ayar.get("site", ""))

    link = str(eylem.get("urun_link") or "").split("?", 1)[0].rstrip("/")
    if not link:
        return ["urun_link yok: her paylaşım tek bir ürün sayfasına dayanmalı"]
    if _host(link) != site:
        h.append(f"urun_link markanın sitesinde değil: {link}")
    foto = str(eylem.get("foto_url") or "")
    kapi = os.environ.get("KAPI_URL", "").rstrip("/")
    uretilmis = bool(kapi) and foto.startswith(kapi + "/gorsel/")
    if uretilmis:
        if _host(str(eylem.get("urun_foto") or "")) != site:
            h.append("üretilmiş görselin dayandığı ürün fotoğrafı (urun_foto) markanın sitesinden değil")
    elif _host(foto) != site:
        h.append(f"foto_url markanın kendi sitesinden olmalı: {foto}")

    try:
        katalog = katalog if katalog is not None else katalog_yukle(marka)
    except Exception as e:  # noqa: BLE001
        return h + [f"ürün verisi okunamadı, doğrulanamadı: {e}"]
    urun = katalog.get(link) or katalog.get(link.replace("://www.", "://")) \
        or next((v for k, v in katalog.items() if _host(k) == _host(link) and urlparse(k).path.rstrip("/") == urlparse(link).path.rstrip("/")), None)
    if not urun:
        return h + [f"ürün sitenin feed'inde bulunamadı: {link}"]
    stoktaki = [v for v in urun["varyantlar"] if v.get("stokta", True)]
    if not stoktaki:
        h.append("ürün stokta değil")

    # Kaynak: ürünün kendi verisi + markanın onaylı sayıları
    oz = " ".join(f"{k} {v}" for k, v in (urun.get("ozellikler") or {}).items()
                  if k not in ("gtin", "mpn", "google_kategori"))
    # kategori yolu da ürün verisidir (sitede ürünün üstünde görünür: "Crăciun > Brazi artificiali", "Tacâmuri")
    kategori = str(urun.get("kategori") or "").replace(">", " ").replace("&gt;", " ")
    kaynak = " ".join([urun.get("baslik", ""), urun.get("aciklama", ""), oz, urun.get("marka_adi", ""), kategori]
                      + [f"{v['baslik']} {v['fiyat']} {v.get('eski_fiyat', '')}" for v in urun["varyantlar"]])
    onayli = " ".join((ayar.get("onayli_sayilar") or []) + (ayar.get("onayli_gorsel_metinler") or []))
    from datetime import date
    yil = date.today().year
    izinli_sayilar = sayilar(kaynak) | sayilar(onayli) | {str(yil), str(yil + 1)}
    fiyatlar = {sayi_normal(re.sub(r"[^\d.,]", "", v["fiyat"])) for v in stoktaki if v.get("fiyat")}
    eski_fiyatlar = {sayi_normal(re.sub(r"[^\d.,]", "", v["eski_fiyat"])) for v in stoktaki if v.get("eski_fiyat")}
    fiyatlar.discard(None)
    en_dusuk = min(fiyatlar, key=Decimal) if fiyatlar else None

    metin = str(eylem.get("metin") or "")
    gorsel = eylem.get("gorsel_yazilari")
    if not isinstance(gorsel, list):
        h.append("gorsel_yazilari listesi yok: görsele girecek her yazı ayrıca bildirilmeli (yoksa boş liste)")
        gorsel = []
    parcalar = [("metin", metin)] + [("görsel", str(g)) for g in gorsel]

    sade_kaynak = sade(kaynak)
    sade_onayli = sade(onayli)  # sitede yazan, patronun onayladığı metinler ("Livrare gratuită de la 250 lei")
    for yer, parca in parcalar:
        s = sade(parca)
        for sayi in sorted(sayilar(parca) - izinli_sayilar):
            h.append(f"{yer}: '{sayi}' sayısı ürün verisinde yok (uydurma ölçü/adet/fiyat olabilir)")
        for ifade, neden in YASAK_IFADELER.items():
            if ifade in s:
                h.append(f"{yer}: '{ifade}' — {neden}")
        for ifade in KAYNAKTA_OLMALI:
            if ifade in s and ifade not in sade_kaynak and ifade not in sade_onayli:
                h.append(f"{yer}: '{ifade}' ürün verisinde yok (kampanya/indirim uydurulamaz)")
    for yer, parca in (("metin", metin), ("görsel", " ".join(str(g) for g in gorsel))):
        for tutar, de_la in tutarlar(parca):
            if tutar not in fiyatlar and tutar not in eski_fiyatlar:
                h.append(f"{yer}: {tutar} RON gerçek bir varyant fiyatı değil (stoktaki fiyatlar: {', '.join(sorted(fiyatlar, key=Decimal))})")
            elif de_la and tutar not in eski_fiyatlar and tutar != en_dusuk:
                h.append(f"{yer}: 'De la {tutar} RON' yanlış; en düşük stoktaki fiyat {en_dusuk} RON")
    # Görseldeki her kelime ürün verisinde (veya genel listede) olmalı: uydurma slogan/özellik görsele giremez.
    kaynak_kelimeler = set(re.findall(r"[a-z]+", sade_kaynak + " " + sade(onayli)))
    for g in gorsel:
        for k in re.findall(r"[a-z]+", sade(str(g))):
            if k in GORSEL_GENEL or k in kaynak_kelimeler:
                continue
            if len(k) >= 5 and any(w.startswith(k[:5]) for w in kaynak_kelimeler if len(w) >= 5):
                continue
            if any(ayni_kok(k, w) for w in kaynak_kelimeler):  # Romence tekil/çoğul: tacam↔tacamuri
                continue
            h.append(f"görsel: '{g}' içindeki '{k}' kelimesi ürün verisinde yok (uydurma slogan/özellik olabilir)")
    if any(t for t, _ in tutarlar(metin)) and "tva" not in sade(metin):
        h.append("metin: fiyat var ama 'TVA inclus' yazmıyor")
    # aynı hatayı tekrar listeleme
    return list(dict.fromkeys(h))
