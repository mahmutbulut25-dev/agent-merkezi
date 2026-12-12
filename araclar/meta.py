"""Facebook sayfası ve Instagram hesabına fotoğraflı paylaşım (Meta Graph API).

EN KOLAY YOL: GitHub Secrets'a tek bir META_TOKEN (Business Manager "sistem kullanıcısı" jetonu, süresiz).
Sistem, jetonun eriştiği sayfaları ve bağlı Instagram hesaplarını kendisi bulur; sayfa adı/kullanıcı adı
marka adını içeriyorsa (ambalajshop, emmar, ferroshop) o markaya eşler.

Elle ayar (isteğe bağlı) META_HESAPLAR (JSON):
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


def bagli_mi() -> bool:
    return bool(os.environ.get("META_HESAPLAR", "").strip() or os.environ.get("META_TOKEN", "").strip())


def kesfet(token: str, markalar: list[str]) -> dict:
    """Jetonun eriştiği sayfalar + bağlı Instagram hesapları → {marka: {token, fb_sayfa_id, ig_hesap_id}}."""
    veri = _cevap(requests.get(f"{GRAPH}/me/accounts", params={
        "fields": "id,name,username,access_token,instagram_business_account{id,username}",
        "limit": 100, "access_token": token}, timeout=30))
    sonuc: dict = {}
    for s in veri.get("data", []):
        ig = s.get("instagram_business_account") or {}
        ad = " ".join([s.get("name", ""), s.get("username", "") or "", ig.get("username", "") or ""]).lower().replace(" ", "")
        for m in markalar:
            if m.lower() in ad and m not in sonuc:
                sonuc[m] = {"token": s.get("access_token") or token, "fb_sayfa_id": s["id"],
                            "ig_hesap_id": ig.get("id", ""), "sayfa_adi": s.get("name", "")}
    return sonuc


def hesaplar() -> dict:
    ham = os.environ.get("META_HESAPLAR", "")
    if not ham and os.environ.get("META_TOKEN", "").strip():
        import ortak
        return kesfet(os.environ["META_TOKEN"].strip(), list(ortak.markalar_yukle().keys()))
    if not ham:
        raise MetaHatasi("Facebook/Instagram bağlantısı yok (META_TOKEN tanımlı değil)")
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


RUPLOAD = "https://rupload.facebook.com"


def _video_yukle(adres: str, token: str, video: str) -> None:
    """Meta'nın 'resumable' yükleme sunucusuna videonun baytlarını tek seferde gönderir."""
    boyut = os.path.getsize(video)
    with open(video, "rb") as f:
        r = requests.post(adres, data=f, timeout=300, headers={
            "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(boyut),
            "Content-Type": "application/octet-stream"})
    veri = _cevap(r)
    if veri.get("success") is False:
        raise MetaHatasi(f"video yüklenemedi: {veri}")


def fb_reel_paylas(sayfa_id: str, token: str, video: str, metin: str, bekleme_sn: int = 300) -> str:
    """Facebook sayfasına Reel (dikey video) paylaşır; video kimliğini döner."""
    bas = _cevap(requests.post(f"{GRAPH}/{sayfa_id}/video_reels",
                               data={"upload_phase": "start", "access_token": token}, timeout=60))
    vid = bas["video_id"]
    _video_yukle(bas.get("upload_url") or f"{RUPLOAD}/video-upload/{SURUM}/{vid}", token, video)
    _cevap(requests.post(f"{GRAPH}/{sayfa_id}/video_reels", data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": metin, "access_token": token}, timeout=120))
    bitis = time.time() + bekleme_sn
    while time.time() < bitis:  # yayın durumunu kontrol et (hata varsa yakala)
        try:  # yükleme sonrası ilk saniyelerde Facebook "nesne yok" diyebiliyor (12.12.2026) → işleniyor say
            d = _cevap(requests.get(f"{GRAPH}/{vid}", params={"fields": "status", "access_token": token},
                                    timeout=30)).get("status") or {}
        except (MetaHatasi, requests.RequestException):
            time.sleep(10)
            continue
        if d.get("video_status") == "ready" or (d.get("publishing_phase") or {}).get("status") == "complete":
            return vid
        if d.get("video_status") == "error" or (d.get("processing_phase") or {}).get("status") == "error":
            raise MetaHatasi("Facebook videoyu işleyemedi")
        time.sleep(10)
    return vid  # işleniyor; Facebook kendisi yayınlayacak


def ig_reel_paylas(ig_id: str, token: str, video: str, metin: str, bekleme_sn: int = 600) -> str:
    """Instagram'a Reel paylaşır (akışta da görünür); gönderi kimliğini döner."""
    kap = _cevap(requests.post(f"{GRAPH}/{ig_id}/media", data={
        "media_type": "REELS", "upload_type": "resumable", "caption": metin,
        "share_to_feed": "true", "access_token": token}, timeout=60))
    _video_yukle(kap.get("uri") or f"{RUPLOAD}/ig-api-upload/{SURUM}/{kap['id']}", token, video)
    bitis = time.time() + bekleme_sn
    while time.time() < bitis:
        durum = _cevap(requests.get(f"{GRAPH}/{kap['id']}", params={
            "fields": "status_code,status", "access_token": token}, timeout=30))
        if durum.get("status_code") == "FINISHED":
            break
        if durum.get("status_code") == "ERROR":
            raise MetaHatasi(f"Instagram videoyu işleyemedi: {durum.get('status', '')}")
        time.sleep(10)
    else:
        raise MetaHatasi("Instagram videosu zamanında hazırlanmadı")
    return _cevap(requests.post(f"{GRAPH}/{ig_id}/media_publish",
                                data={"creation_id": kap["id"], "access_token": token}, timeout=120))["id"]


def video_paylas(marka: str, video: str, metin: str, platformlar=("facebook", "instagram")) -> dict:
    """Aynı videoyu Facebook ve Instagram'a Reel olarak koyar → {platform: "✓ kimlik" | "✗ hata"}."""
    h = hesaplar().get(marka)
    if not h:
        raise MetaHatasi(f"'{marka}' için Meta hesabı bulunamadı")
    sonuc = {}
    for p in platformlar:
        try:
            if p == "facebook":
                if not h.get("fb_sayfa_id"):
                    raise MetaHatasi("Facebook sayfası yok")
                sonuc[p] = "✓ " + fb_reel_paylas(h["fb_sayfa_id"], h["token"], video, metin)
            elif p == "instagram":
                if not h.get("ig_hesap_id"):
                    raise MetaHatasi("Instagram hesabı sayfaya bağlı değil")
                sonuc[p] = "✓ " + ig_reel_paylas(h["ig_hesap_id"], h["token"], video, metin)
        except (MetaHatasi, requests.RequestException, KeyError) as e:
            sonuc[p] = f"✗ {e}"[:200]
    return sonuc


def kontrol_raporu() -> str:
    """Paylaşım yapmadan bağlantıyı dener: hangi markanın sayfası/Instagram'ı bulundu, izinler tamam mı."""
    import ortak
    token = os.environ.get("META_TOKEN", "").strip()
    if not token:
        return "❌ META_TOKEN tanımlı değil."
    satirlar = ["🔎 Facebook/Instagram bağlantı kontrolü (paylaşım yapılmadı)"]
    try:
        izin = _cevap(requests.get(f"{GRAPH}/me/permissions", params={"access_token": token}, timeout=30))
        verilen = {p["permission"] for p in izin.get("data", []) if p.get("status") == "granted"}
        gerekli = ["pages_show_list", "pages_manage_posts", "pages_read_engagement", "instagram_basic",
                   "instagram_content_publish"]
        eksik = [g for g in gerekli if g not in verilen]
        satirlar.append("✅ İzinler tamam" if not eksik else "⚠️ Eksik izin: " + ", ".join(eksik))
    except MetaHatasi as e:
        satirlar.append(f"⚠️ İzinler okunamadı: {e}")
    try:
        h = kesfet(token, list(ortak.markalar_yukle().keys()))
    except MetaHatasi as e:
        return "\n".join(satirlar + [f"❌ Sayfalar okunamadı: {e}"])
    for m in ortak.markalar_yukle():
        if m in h:
            ig = "Instagram ✓" if h[m].get("ig_hesap_id") else "Instagram ✗ (sayfaya bağlı değil)"
            satirlar.append(f"• {m}: Facebook ✓ ({h[m].get('sayfa_adi')}) · {ig}")
        else:
            satirlar.append(f"• {m}: ❌ sayfa bulunamadı")
    return "\n".join(satirlar)
