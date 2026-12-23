#!/usr/bin/env python3
"""Satış Beyni, 1. adım: ÖLÇÜM. Yayınlanmış paylaşımların gerçek sonuçlarını okur (hiçbir şey yayınlamaz, değiştirmez).

Kaynak: Facebook sayfaları + Instagram (META_TOKEN, sadece GET) ve YouTube kanallarının herkese açık RSS akışı.
Depo HERKESE AÇIK olduğu için dosyaya sadece zaten herkesin görebildiği sayılar (izlenme, beğeni, yorum) yazılır.
Erişim, kaydetme, gönderme gibi sahibine özel sayılar dosyaya ve günlüğe YAZILMAZ; yalnızca 0-1 arası "puan"a katılır.

Çıktı: hafiza/sosyal-medya/olcum/gonderiler.json
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meta  # noqa: E402
import ortak as o  # noqa: E402

KLASOR = o.HAFIZA / "sosyal-medya" / "olcum"
GUN = 45
URUN = re.compile(r"https?://(?:www\.)?((?:ambalajshop|emmar|ferroshop)\.ro/(?:urun|produs)/[^\s?|)]+)")


def urun_linki(metin: str) -> str:
    m = URUN.search(metin or "")
    return "https://" + m.group(1).rstrip("/.,") if m else ""


def _zaman(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00").replace("+0000", "+00:00"))


def _sayfalar(url: str, params: dict, sinir: datetime, alan: str, en_fazla: int = 12):
    for _ in range(en_fazla):
        d = meta._cevap(requests.get(url, params=params, timeout=60))
        for x in d.get("data", []):
            if x.get(alan) and _zaman(x[alan]) < sinir:
                return
            yield x
        url, params = (d.get("paging") or {}).get("next"), {}
        if not url:
            return


def _say(x: dict, alan: str) -> int:
    return int(((x.get(alan) or {}).get("summary") or {}).get("total_count") or 0)


def facebook(h: dict, sinir: datetime) -> list[dict]:
    ortak_alan = "likes.summary(true).limit(0),comments.summary(true).limit(0)"
    out, tok, sayfa = [], h["token"], h["fb_sayfa_id"]
    for x in _sayfalar(f"{meta.GRAPH}/{sayfa}/video_reels", {
            "fields": f"id,created_time,description,permalink_url,views,{ortak_alan}", "limit": 50,
            "access_token": tok}, sinir, "created_time"):
        p = x.get("permalink_url") or ""
        out.append({"platform": "facebook", "tur": "video", "id": x["id"], "zaman": x["created_time"],
                    "metin": x.get("description") or "", "adres": p if p.startswith("http") else "https://www.facebook.com" + p,
                    "izlenme": x.get("views"), "begeni": _say(x, "likes"), "yorum": _say(x, "comments"), "ozel": 0})
    videolar = {x["id"] for x in out}
    for x in _sayfalar(f"{meta.GRAPH}/{sayfa}/published_posts", {
            "fields": f"id,created_time,message,permalink_url,status_type,shares,{ortak_alan}", "limit": 50,
            "access_token": tok}, sinir, "created_time"):
        if x.get("status_type") == "added_video" or "/reel/" in (x.get("permalink_url") or "") \
                or x["id"].split("_")[-1] in videolar:
            continue
        out.append({"platform": "facebook", "tur": "gorsel", "id": x["id"], "zaman": x["created_time"],
                    "metin": x.get("message") or "", "adres": x.get("permalink_url") or "", "izlenme": None,
                    "begeni": _say(x, "likes"), "yorum": _say(x, "comments"),
                    "ozel": 5 * int((x.get("shares") or {}).get("count") or 0)})
    return out


def instagram(h: dict, sinir: datetime) -> tuple[list[dict], str]:
    out, tok, uyari = [], h["token"], ""
    for x in _sayfalar(f"{meta.GRAPH}/{h['ig_hesap_id']}/media", {
            "fields": "id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count",
            "limit": 50, "access_token": tok}, sinir, "timestamp"):
        k = {"platform": "instagram", "tur": "video" if x.get("media_type") == "VIDEO" else "gorsel", "id": x["id"],
             "zaman": x["timestamp"], "metin": x.get("caption") or "", "adres": x.get("permalink") or "",
             "izlenme": None, "begeni": int(x.get("like_count") or 0), "yorum": int(x.get("comments_count") or 0), "ozel": 0}
        if not uyari:
            try:
                d = meta._cevap(requests.get(f"{meta.GRAPH}/{x['id']}/insights", params={
                    "metric": "views,saved,shares", "access_token": tok}, timeout=30))
                v = {m["name"]: int((m.get("values") or [{}])[0].get("value") or 0) for m in d.get("data", [])}
                if k["tur"] == "video":  # Reels izlenmesi zaten herkese açık
                    k["izlenme"] = v.get("views")
                else:
                    k["_izlenme"] = v.get("views")
                k["ozel"] = 4 * v.get("saved", 0) + 5 * v.get("shares", 0)
            except meta.MetaHatasi as e:
                if "10:" in str(e) or "200:" in str(e) or "ermission" in str(e):
                    uyari = "Instagram istatistik izni yok (instagram_manage_insights); beğeni ve yorumla ölçülüyor"
        out.append(k)
    return out, uyari


NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}


def youtube_coz(xml: bytes) -> list[dict]:
    out = []
    for e in ET.fromstring(xml).findall("a:entry", NS):
        g = e.find("m:group", NS)
        ist = g.find("m:community/m:statistics", NS) if g is not None else None
        oy = g.find("m:community/m:starRating", NS) if g is not None else None
        vid = e.findtext("y:videoId", "", NS)
        out.append({"platform": "youtube", "tur": "video", "id": vid, "zaman": e.findtext("a:published", "", NS),
                    "metin": e.findtext("a:title", "", NS) + "\n" + (g.findtext("m:description", "", NS) if g is not None else ""),
                    "adres": f"https://youtube.com/shorts/{vid}",
                    "izlenme": int(ist.get("views")) if ist is not None else None,
                    "begeni": int(oy.get("count") or 0) if oy is not None else 0, "yorum": 0, "ozel": 0})
    return out


def _yuzdelik(deger: float, hepsi: list[float]) -> float:
    n = len(hepsi)
    return (sum(x < deger for x in hepsi) + 0.5 * sum(x == deger for x in hepsi)) / n if n else 0.5


def puanla(kayitlar: list[dict], simdi: datetime) -> None:
    """Her gönderiyi KENDİ marka+platform+tür grubuyla karşılaştırır. 24 saatten genç gönderi puanlanmaz."""
    gruplar: dict[tuple, list[dict]] = {}
    for k in kayitlar:
        k["puan"] = None
        if simdi - _zaman(k["zaman"]) >= timedelta(hours=24):
            gruplar.setdefault((k["marka"], k["platform"], k["tur"]), []).append(k)
    for g in gruplar.values():
        if len(g) < 5:
            continue
        etk = [k["begeni"] + 3 * k["yorum"] + k.get("ozel", 0) for k in g]
        izl = [k.get("izlenme") if k.get("izlenme") is not None else k.get("_izlenme") for k in g]
        dolu = [x for x in izl if x is not None]
        for k, e, i in zip(g, etk, izl):
            p = _yuzdelik(e, etk)
            k["puan"] = round((p + _yuzdelik(i, dolu)) / 2 if i is not None else p, 3)


def main() -> int:
    simdi = datetime.now(timezone.utc)
    sinir = simdi - timedelta(days=GUN)
    KLASOR.mkdir(parents=True, exist_ok=True)
    yol = KLASOR / "gonderiler.json"
    # YouTube akışı sadece son 15 videoyu verir; önceki ölçümler korunur ki geçmiş birikirken kaybolmasın.
    kayitlar = {(k["platform"], k["id"]): k for k in o.json_oku(yol, {}).get("gonderiler", []) if _zaman(k["zaman"]) >= sinir}
    markalar, uyarilar, taze = o.markalar_yukle(), [], 0
    hesaplar = {}
    try:
        # Önce jetondan keşfet; olmazsa elle tanımlı hesaplar.
        import os
        t = os.environ.get("META_TOKEN", "").strip()
        hesaplar = meta.kesfet(t, list(markalar)) if t else meta.hesaplar()
    except (meta.MetaHatasi, requests.RequestException) as e:
        uyarilar.append(f"Meta: {str(e)[:160]}")
    for marka, b in markalar.items():
        yeni: list[dict] = []
        h = hesaplar.get(marka) or {}
        for ad in ("facebook", "instagram", "youtube"):
            try:
                if ad == "facebook" and h.get("fb_sayfa_id"):
                    yeni += facebook(h, sinir)
                elif ad == "instagram" and h.get("ig_hesap_id"):
                    r, u = instagram(h, sinir)
                    yeni += r
                    if u and u not in uyarilar:
                        uyarilar.append(u)
                elif ad == "youtube" and (b.get("youtube") or {}).get("kanal_id"):
                    r = requests.get("https://www.youtube.com/feeds/videos.xml",
                                     params={"channel_id": b["youtube"]["kanal_id"]}, timeout=30)
                    r.raise_for_status()
                    yeni += youtube_coz(r.content)
            except (meta.MetaHatasi, requests.RequestException, ET.ParseError, KeyError) as e:
                # Adresi (jeton içerebilir) yazma: sadece hata türü ve Meta'nın kendi mesajı.
                uyarilar.append(f"{marka} {ad}: " + (str(e)[:160] if isinstance(e, meta.MetaHatasi) else type(e).__name__))
        for k in yeni:
            k["marka"], k["urun"] = marka, urun_linki(k["metin"])
            k["kanca"] = next((s.strip() for s in k.pop("metin").splitlines() if s.strip()), "")[:140]
            kayitlar[(k["platform"], k["id"])] = k
        taze += len(yeni)
        print(f"{marka}: {len(yeni)} gönderi okundu")
    if not taze:
        print("Hiç gönderi okunamadı: " + "; ".join(uyarilar), file=sys.stderr)
        return 1
    liste = sorted(kayitlar.values(), key=lambda k: k["zaman"], reverse=True)
    eski_puan = {(k["platform"], k["id"]): k.get("puan") for k in liste}
    puanla(liste, simdi)
    for k in liste:
        if "ozel" not in k and eski_puan[(k["platform"], k["id"])] is not None:
            k["puan"] = eski_puan[(k["platform"], k["id"])]  # bugün okunamayan eski kayıt: özel sayı yok, eski puan geçerli
        k.pop("ozel", None)
        k.pop("_izlenme", None)
    o.json_yaz(yol, {"olcum": simdi.isoformat(timespec="minutes"), "uyarilar": uyarilar, "gonderiler": liste})
    print("Uyarılar: " + ("; ".join(uyarilar) or "yok"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
