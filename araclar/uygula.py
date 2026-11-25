"""Eylem uygulayıcı — dış dünyaya dokunan TEK yer.

Agent'lar eylemi sadece JSON olarak tarif eder. Burada:
  1. Eylem türü izin listesinde mi? (değilse reddedilir)
  2. Alanlar kurallara uyuyor mu?
  3. Onaylanan içerik HİÇ DEĞİŞTİRİLMEDEN uygulanır (yapay zekâ yeniden yazmaz).

Yeni bir eylem türü eklemek = bu dosyaya bir doğrulayıcı + bir uygulayıcı eklemek.
"""
from __future__ import annotations

from urllib.parse import urlparse

import meta
from ortak import markalar_yukle

PLATFORMLAR = {"facebook", "instagram"}


def _https_mi(url: str) -> bool:
    try:
        u = urlparse(url)
        return u.scheme == "https" and bool(u.netloc)
    except Exception:  # noqa: BLE001
        return False


# --- bilgi: hiçbir şey yapmaz; sadece onay kaydı (ör. blog taslağı onayı) ---
def _bilgi_dogrula(e: dict) -> list[str]:
    return []


def _bilgi_uygula(e: dict) -> str:
    return "Kayıt altına alındı (dış dünyada bir işlem yapılmadı)."


# --- meta_paylas: Facebook / Instagram fotoğraflı paylaşım ---
def _meta_dogrula(e: dict) -> list[str]:
    h = []
    markalar = markalar_yukle()
    if e.get("marka") not in markalar:
        h.append(f"bilinmeyen marka: {e.get('marka')}")
    elif not markalar[e["marka"]].get("aktif", True):
        h.append(f"marka pasif: {e.get('marka')}")
    p = e.get("platformlar")
    if not isinstance(p, list) or not p or not set(p) <= PLATFORMLAR:
        h.append("platformlar 'facebook' ve/veya 'instagram' olmalı")
    metin = e.get("metin")
    if not isinstance(metin, str) or not metin.strip():
        h.append("metin boş")
    elif len(metin) > 2200:
        h.append("metin 2200 karakteri aşıyor (Instagram sınırı)")
    elif len(__import__("re").findall(r"#\w", metin)) > 5:
        h.append("5'ten fazla hashtag var (Instagram sınırı: 5)")
    if not _https_mi(e.get("foto_url", "")):
        h.append("foto_url https ile başlayan geçerli bir adres olmalı")
    return h


def _meta_uygula(e: dict) -> str:
    import os
    if not (os.environ.get("META_HESAPLAR") or os.environ.get("META_TOKEN")):
        # Eğitim modu: Facebook/Instagram bağlantısı henüz kurulmadı. Onay kayda geçer, paylaşım yapılmaz.
        return ("🎓 Eğitim modu: onayın kaydedildi ama paylaşılmadı (Facebook/Instagram bağlantısı henüz yok). "
                "Agent bu onaydan öğrenecek.")
    sonuclar = meta.paylas(e["marka"], e["platformlar"], e["metin"], e["foto_url"])
    return f"{e['marka']}: " + ", ".join(sonuclar)


# --- kanal_paylas: blog ve sosyal kanallara otomatik yayın (Telegram kanalı, Bluesky, Threads, Tumblr,
#     Blogger, WordPress.com). Kurallar, sınırlar ve Bekçi kontrolü dagitim.py'de. ---
def _kanal_dogrula(e: dict) -> list[str]:
    import dagitim
    return dagitim.dogrula(e)


def _kanal_uygula(e: dict) -> str:
    import dagitim
    return dagitim.uygula(e)


EYLEMLER = {
    "bilgi": (_bilgi_dogrula, _bilgi_uygula),
    "meta_paylas": (_meta_dogrula, _meta_uygula),
    "kanal_paylas": (_kanal_dogrula, _kanal_uygula),
}


def dogrula(eylem) -> list[str]:
    if eylem is None:
        return []
    if not isinstance(eylem, dict):
        return ["eylem bir nesne olmalı"]
    tur = eylem.get("tur")
    if tur not in EYLEMLER:
        return [f"izin verilmeyen eylem türü: {tur} (izinli: {', '.join(EYLEMLER)})"]
    return EYLEMLER[tur][0](eylem)


def uygula(eylem) -> str:
    if eylem is None:
        return _bilgi_uygula({})
    hatalar = dogrula(eylem)
    if hatalar:
        raise ValueError("Eylem kurallara uymuyor: " + "; ".join(hatalar))
    return EYLEMLER[eylem["tur"]][1](eylem)
