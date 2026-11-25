"""Kanal yayıncıları — her biri: (hesap: dict, eylem: dict) -> yayınlanan adres (str).

Sadece uygula.py → dagitim.uygula üzerinden çağrılır; içerik HİÇ DEĞİŞTİRİLMEDEN gönderilir.
Hepsi resmi ve ücretsiz API'ler: Telegram Bot API, Bluesky (AT Protocol), Threads API, Tumblr API v2,
Blogger API v3, WordPress.com REST API.
"""
from __future__ import annotations

import html
import os
import re
import time

import requests

ZAMAN = 60


class YayinHatasi(RuntimeError):
    pass


def _json(r: requests.Response) -> dict:
    try:
        v = r.json()
    except ValueError:
        v = {}
    if not r.ok:
        mesaj = (v.get("error") or {}).get("message") if isinstance(v.get("error"), dict) else v.get("error") or v.get(
            "message") or v.get("description") or r.text[:200]
        raise YayinHatasi(f"HTTP {r.status_code}: {mesaj}")
    return v


def duz_metin(h: str) -> str:
    t = re.sub(r"<\s*(br|/p|/h\d|/li)\s*/?>", "\n", h or "", flags=re.I)
    t = re.sub(r"<li[^>]*>", "• ", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"\n{3,}", "\n\n", t).strip()


# --- Telegram kanalı (bot kanalın yöneticisi olmalı) -------------------------
def telegram_kanal(hesap: dict, e: dict) -> str:
    jeton = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not jeton:
        raise YayinHatasi("TELEGRAM_BOT_TOKEN yok")
    kanal = hesap["kanal"]
    taban = f"https://api.telegram.org/bot{jeton}"
    metin = duz_metin(e["metin"])
    if e.get("foto_url"):
        v = _json(requests.post(f"{taban}/sendPhoto", json={"chat_id": kanal, "photo": e["foto_url"],
                                                             "caption": metin[:1024]}, timeout=ZAMAN))
    else:
        v = _json(requests.post(f"{taban}/sendMessage", json={"chat_id": kanal, "text": metin[:4096]}, timeout=ZAMAN))
    mid = (v.get("result") or {}).get("message_id")
    return f"https://t.me/{kanal.lstrip('@')}/{mid}" if str(kanal).startswith("@") and mid else "(kanal)"


# --- Bluesky -----------------------------------------------------------------
BSKY = "https://bsky.social/xrpc"


def _bsky_facets(metin: str) -> list[dict]:
    """Metindeki linkleri tıklanır yap (bayt konumlarıyla)."""
    facets = []
    b = metin.encode("utf-8")
    for m in re.finditer(rb"https?://[^\s]+", b):
        url = m.group(0).decode("utf-8").rstrip(".,;:!?)")
        son = m.start() + len(url.encode("utf-8"))
        facets.append({"index": {"byteStart": m.start(), "byteEnd": son},
                       "features": [{"$type": "app.bsky.richtext.facet#link", "uri": url}]})
    return facets


def bluesky(hesap: dict, e: dict) -> str:
    s = _json(requests.post(f"{BSKY}/com.atproto.server.createSession",
                            json={"identifier": hesap["handle"], "password": hesap["app_sifre"]}, timeout=ZAMAN))
    bas = {"Authorization": f"Bearer {s['accessJwt']}"}
    metin = duz_metin(e["metin"])
    kayit = {"$type": "app.bsky.feed.post", "text": metin, "langs": ["ro"],
             "createdAt": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())}
    f = _bsky_facets(metin)
    if f:
        kayit["facets"] = f
    if e.get("foto_url"):
        r = requests.get(e["foto_url"], timeout=ZAMAN)
        if r.ok and len(r.content) < 950_000:
            blob = _json(requests.post(f"{BSKY}/com.atproto.repo.uploadBlob", data=r.content, timeout=ZAMAN,
                                       headers=bas | {"Content-Type": r.headers.get("Content-Type", "image/jpeg")}))
            kayit["embed"] = {"$type": "app.bsky.embed.images",
                              "images": [{"image": blob["blob"], "alt": (e.get("alt") or metin)[:300]}]}
    v = _json(requests.post(f"{BSKY}/com.atproto.repo.createRecord", headers=bas, timeout=ZAMAN,
                            json={"repo": s["did"], "collection": "app.bsky.feed.post", "record": kayit}))
    rkey = v.get("uri", "").rsplit("/", 1)[-1]
    return f"https://bsky.app/profile/{hesap['handle']}/post/{rkey}"


# --- Threads -----------------------------------------------------------------
THREADS = "https://graph.threads.net/v1.0"


def threads(hesap: dict, e: dict) -> str:
    uid, tok = hesap["kullanici_id"], hesap["token"]
    p = {"text": duz_metin(e["metin"]), "access_token": tok}
    if e.get("foto_url"):
        p |= {"media_type": "IMAGE", "image_url": e["foto_url"]}
    else:
        p |= {"media_type": "TEXT"}
    kap = _json(requests.post(f"{THREADS}/{uid}/threads", data=p, timeout=ZAMAN))["id"]
    for _ in range(12):  # Meta: medya işlenene kadar bekle
        d = _json(requests.get(f"{THREADS}/{kap}", params={"fields": "status,error_message", "access_token": tok},
                               timeout=ZAMAN))
        if d.get("status") in (None, "FINISHED"):
            break
        if d.get("status") in ("ERROR", "EXPIRED"):
            raise YayinHatasi(f"Threads medya hatası: {d.get('error_message')}")
        time.sleep(5)
    mid = _json(requests.post(f"{THREADS}/{uid}/threads_publish", data={"creation_id": kap, "access_token": tok},
                              timeout=ZAMAN))["id"]
    try:
        return _json(requests.get(f"{THREADS}/{mid}", params={"fields": "permalink", "access_token": tok},
                                  timeout=ZAMAN)).get("permalink", mid)
    except YayinHatasi:
        return mid


# --- Tumblr (NPF) ------------------------------------------------------------
def _npf(baslik: str, govde_html: str, foto: str | None) -> list[dict]:
    bloklar: list[dict] = [{"type": "text", "subtype": "heading1", "text": baslik}]
    if foto:
        bloklar.append({"type": "image", "media": [{"url": foto}]})
    for m in re.finditer(r"<(h2|h3|p|li)[^>]*>(.*?)</\1>", govde_html or "", flags=re.I | re.S):
        t = duz_metin(m.group(2))
        if not t:
            continue
        etiket = m.group(1).lower()
        b = {"type": "text", "text": t}
        if etiket in ("h2", "h3"):
            b["subtype"] = "heading2"
        elif etiket == "li":
            b["subtype"] = "unordered-list-item"
        bloklar.append(b)
    if len(bloklar) <= (2 if foto else 1):  # HTML değilse düz paragraflar
        bloklar += [{"type": "text", "text": p.strip()} for p in duz_metin(govde_html).split("\n\n") if p.strip()]
    return bloklar


def tumblr(hesap: dict, e: dict) -> str:
    v = _json(requests.post(f"https://api.tumblr.com/v2/blog/{hesap['blog']}/posts", timeout=ZAMAN,
                            headers={"Authorization": f"Bearer {hesap['token']}"},
                            json={"content": _npf(e["baslik"], e["metin"], e.get("foto_url")),
                                  "tags": ",".join(e.get("etiketler") or [])}))
    pid = (v.get("response") or {}).get("id_string") or (v.get("response") or {}).get("id")
    return f"https://{hesap['blog']}/post/{pid}" if pid else "(tumblr)"


# --- Blogger -----------------------------------------------------------------
def _google_erisim(hesap: dict) -> str:
    v = _json(requests.post("https://oauth2.googleapis.com/token", timeout=ZAMAN, data={
        "client_id": hesap["client_id"], "client_secret": hesap["client_secret"],
        "refresh_token": hesap["yenileme"], "grant_type": "refresh_token"}))
    return v["access_token"]


def _kapak(e: dict) -> str:
    if not e.get("foto_url"):
        return ""
    alt = html.escape(e.get("alt") or e.get("baslik") or "", quote=True)
    return f'<figure><img src="{html.escape(e["foto_url"], quote=True)}" alt="{alt}" /></figure>\n'


def blogger(hesap: dict, e: dict) -> str:
    tok = hesap.get("erisim") or _google_erisim(hesap)
    v = _json(requests.post(f"https://www.googleapis.com/blogger/v3/blogs/{hesap['blog_id']}/posts/",
                            headers={"Authorization": f"Bearer {tok}"}, timeout=ZAMAN,
                            json={"title": e["baslik"], "content": _kapak(e) + e["metin"],
                                  "labels": e.get("etiketler") or []}))
    return v.get("url", "(blogger)")


# --- WordPress.com -----------------------------------------------------------
def wordpress(hesap: dict, e: dict) -> str:
    v = _json(requests.post(f"https://public-api.wordpress.com/rest/v1.1/sites/{hesap['site']}/posts/new",
                            headers={"Authorization": f"Bearer {hesap['token']}"}, timeout=ZAMAN,
                            data={"title": e["baslik"], "content": _kapak(e) + e["metin"], "status": "publish",
                                  "tags": ",".join(e.get("etiketler") or [])}))
    return v.get("URL", "(wordpress)")


YAYINCILAR = {
    "telegram_kanal": telegram_kanal,
    "bluesky": bluesky,
    "threads": threads,
    "tumblr": tumblr,
    "blogger": blogger,
    "wordpress": wordpress,
}
