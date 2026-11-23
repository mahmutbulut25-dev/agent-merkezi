"""Facebook sayfası ve Instagram hesabına fotoğraflı paylaşım (Meta Graph API).

Hesap bilgileri GitHub Secrets'taki META_HESAPLAR değişkeninden okunur (JSON):
{
  "ambalajshop": {"token": "...", "fb_sayfa_id": "123", "ig_hesap_id": "178..."},
  "emmar":       {"token": "...", "fb_sayfa_id": "456", "ig_hesap_id": ""}
}
Token, süresi dolmayan bir Sayfa erişim jetonudur (KURULUM.md'de anlatılıyor).
"""
from __future__ import annotations

import json
import os
import time

import requests

SURUM = os.environ.get("META_GRAPH_SURUM", "v26.0")
GRAPH = f"https://graph.facebook.com/{SURUM}"


class MetaHatasi(RuntimeError):
    pass


def hesaplar() -> dict:
    ham = os.environ.get("META_HESAPLAR", "")
    if not ham:
        raise MetaHatasi("META_HESAPLAR tanımlı değil (GitHub Secrets)")
    try:
        return json.loads(ham)
    except json.JSONDecodeError as e:
        raise MetaHatasi(f"META_HESAPLAR geçerli JSON değil: {e}") from e


def _cevap(r: requests.Response) -> dict:
    try:
        veri = r.json()
    except ValueError:
        raise MetaHatasi(f"Meta beklenmeyen cevap verdi ({r.status_code})")
    if "error" in veri:
        h = veri["error"]
        raise MetaHatasi(f"Meta hatası {h.get('code')}: {h.get('message')}")
    return veri


def fb_foto_paylas(sayfa_id: str, token: str, foto_url: str, metin: str) -> str:
    r = requests.post(
        f"{GRAPH}/{sayfa_id}/photos",
        data={"url": foto_url, "caption": metin, "published": "true", "access_token": token},
        timeout=60,
    )
    veri = _cevap(r)
    return veri.get("post_id") or veri.get("id", "")


def ig_foto_paylas(ig_id: str, token: str, foto_url: str, metin: str, bekleme_sn: int = 90) -> str:
    kap = _cevap(requests.post(
        f"{GRAPH}/{ig_id}/media",
        data={"image_url": foto_url, "caption": metin, "access_token": token},
        timeout=60,
    ))["id"]
    bitis = time.time() + bekleme_sn
    while time.time() < bitis:
        durum = _cevap(requests.get(
            f"{GRAPH}/{kap}", params={"fields": "status_code", "access_token": token}, timeout=30,
        )).get("status_code")
        if durum == "FINISHED":
            break
        if durum == "ERROR":
            raise MetaHatasi("Instagram fotoğrafı işleyemedi (biçim/boyut uygun olmayabilir)")
        time.sleep(5)
    else:
        raise MetaHatasi("Instagram fotoğrafı zamanında hazırlanmadı")
    return _cevap(requests.post(
        f"{GRAPH}/{ig_id}/media_publish", data={"creation_id": kap, "access_token": token}, timeout=60,
    ))["id"]


def paylas(marka: str, platformlar: list[str], metin: str, foto_url: str) -> list[str]:
    """Paylaşımı yapar, her platform için sonucu insan diliyle döner."""
    h = hesaplar().get(marka)
    if not h:
        raise MetaHatasi(f"'{marka}' için Meta hesabı tanımlı değil")
    sonuclar = []
    hatalar = []
    for p in platformlar:
        try:
            if p == "facebook":
                if not h.get("fb_sayfa_id"):
                    raise MetaHatasi("fb_sayfa_id yok")
                sonuclar.append(f"Facebook ✓ (gönderi {fb_foto_paylas(h['fb_sayfa_id'], h['token'], foto_url, metin)})")
            elif p == "instagram":
                if not h.get("ig_hesap_id"):
                    raise MetaHatasi("ig_hesap_id yok")
                sonuclar.append(f"Instagram ✓ (gönderi {ig_foto_paylas(h['ig_hesap_id'], h['token'], foto_url, metin)})")
        except MetaHatasi as e:
            hatalar.append(f"{p}: {e}")
    if hatalar and not sonuclar:
        raise MetaHatasi("; ".join(hatalar))
    return sonuclar + [f"{h_} ✗" for h_ in hatalar]
