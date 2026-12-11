"""Tek seferlik bakım (11.12.2026): Emmar ile FerroShop'un ürünleri yer değiştirdi.

Bloglar konularıyla birlikte yeni markaya geçti (config/blog-agi.json). Daha önce yayınlanmış yazılarda okura
"ürünü nereden bulacağı" söylenen site adı eski markayı gösteriyor. Bu araç, her blogdaki yazılarda eski
site adını yeni adla değiştirir:
  - tesisat blogları (artık emmar):   FerroShop.ro → Emmar.ro
  - hediye/parti blogları (artık ferroshop): Emmar.ro → FerroShop.ro
Sadece site ADI değişir; başka hiçbir kelimeye, linke, görsele dokunulmaz. Önce --deneme ile ne değişeceği
listelenir; --uygula ile yazılar güncellenir. Şifre/anahtar görmez: kısa ömürlü anahtar kapıdan alınır.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dagitim  # noqa: E402
import ortak as o  # noqa: E402

ZAMAN = 60
# hedef marka → (eski adı yakalayan desen, yeni ad kökü)
DEGISIM = {
    # Adres/öznitelik içindekiler (https://ferroshop.ro/..., www.emmar.ro, foto yolları) DEĞİŞMEZ: önünde / . @ - veya
    # harf, arkasında / harf - varsa atlanır. Sadece okurun gördüğü düz site adı değişir.
    "emmar": (re.compile(r"(?<![/\w.@-])ferro\s?shop(\.ro)?(?![\w/-])(?!\.\w)", re.I), "Emmar"),
    "ferroshop": (re.compile(r"(?<![/\w.@-])emmar(\.ro)?(?![\w/-])(?!\.\w)", re.I), "FerroShop"),
}


def degistir(marka: str, metin: str) -> tuple[str, int]:
    desen, yeni = DEGISIM[marka]
    return desen.subn(lambda m: yeni + (".ro" if m.group(1) else ""), metin or "")


def _j(r: requests.Response) -> dict:
    try:
        v = r.json()
    except ValueError:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
    if r.status_code >= 400:
        raise RuntimeError(f"HTTP {r.status_code}: {json.dumps(v)[:300]}")
    return v


# --- Blogger -----------------------------------------------------------------
def blogger(marka: str, h: dict, uygula: bool) -> list[str]:
    bas = {"Authorization": f"Bearer {h['erisim']}"}
    taban = f"https://www.googleapis.com/blogger/v3/blogs/{h['blog_id']}/posts"
    sonuc, sayfa = [], None
    while True:
        p = {"maxResults": 50, "fetchBodies": "true", "status": "live"}
        if sayfa:
            p["pageToken"] = sayfa
        v = _j(requests.get(taban, headers=bas, params=p, timeout=ZAMAN))
        for post in v.get("items", []):
            t, n1 = degistir(marka, post.get("title", ""))
            c, n2 = degistir(marka, post.get("content", ""))
            if n1 + n2 == 0:
                continue
            if uygula:
                _j(requests.patch(f"{taban}/{post['id']}", headers=bas, timeout=ZAMAN,
                                  json={"title": t, "content": c}))
            sonuc.append(f"{post.get('url')} ({n1 + n2} yer)")
        sayfa = v.get("nextPageToken")
        if not sayfa:
            return sonuc


# --- WordPress.com -----------------------------------------------------------
def wordpress(marka: str, h: dict, uygula: bool) -> list[str]:
    bas = {"Authorization": f"Bearer {h['token']}"}
    taban = f"https://public-api.wordpress.com/rest/v1.1/sites/{h['site']}/posts"
    sonuc, sayfa = [], 1
    while True:
        v = _j(requests.get(taban + "/", headers=bas, timeout=ZAMAN, params={
            "number": 100, "page": sayfa, "context": "edit", "status": "publish",
            "fields": "ID,title,content,URL"}))
        yazilar = v.get("posts", [])
        for post in yazilar:
            t, n1 = degistir(marka, post.get("title", ""))
            c, n2 = degistir(marka, post.get("content", ""))
            if n1 + n2 == 0:
                continue
            if uygula:
                _j(requests.post(f"{taban}/{post['ID']}", headers=bas, timeout=ZAMAN,
                                 data={"title": t, "content": c}))
            sonuc.append(f"{post.get('URL')} ({n1 + n2} yer)")
        if len(yazilar) < 100:
            return sonuc
        sayfa += 1


# --- Tumblr (NPF) ------------------------------------------------------------
def _npf_degistir(marka: str, bloklar: list) -> tuple[list, int]:
    """Metin bloklarında adı değiştirir; biçim aralıkları (formatting) kayarsa diye uzunluk değişen blokta
    biçimi atar (sadece o blok düz metin olur)."""
    toplam, yeni = 0, []
    for b in bloklar:
        b = dict(b)
        if b.get("type") == "text":
            t, n = degistir(marka, b.get("text", ""))
            if n:
                toplam += n
                if len(t) != len(b.get("text", "")):
                    b.pop("formatting", None)
                b["text"] = t
        yeni.append(b)
    return yeni, toplam


def tumblr(marka: str, h: dict, uygula: bool) -> list[str]:
    bas = {"Authorization": f"Bearer {h['token']}"}
    taban = f"https://api.tumblr.com/v2/blog/{h['blog']}"
    sonuc, ofset = [], 0
    while True:
        v = _j(requests.get(f"{taban}/posts", headers=bas, timeout=ZAMAN,
                            params={"npf": "true", "limit": 20, "offset": ofset}))
        yazilar = (v.get("response") or {}).get("posts", [])
        for post in yazilar:
            icerik, n = _npf_degistir(marka, post.get("content") or [])
            etiketler = post.get("tags") or []
            yeni_et = [degistir(marka, x)[0] for x in etiketler]
            n += sum(1 for a, b in zip(etiketler, yeni_et) if a != b)
            if n == 0:
                continue
            if uygula:
                govde = {"content": icerik, "tags": ",".join(yeni_et)}
                if post.get("layout"):
                    govde["layout"] = post["layout"]
                _j(requests.put(f"{taban}/posts/{post['id_string']}", headers=bas, timeout=ZAMAN, json=govde))
            sonuc.append(f"{post.get('post_url')} ({n} yer)")
        if len(yazilar) < 20:
            return sonuc
        ofset += 20


ISLE = {"blogger": blogger, "wordpress": wordpress, "tumblr": tumblr}


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--deneme", action="store_true")
    g.add_argument("--uygula", action="store_true")
    a = ap.parse_args()
    agi = o.json_oku(o.KOK / "config" / "blog-agi.json", {}) or {}
    satirlar = [f"🛠 Blog site adı düzeltmesi ({'UYGULANDI' if a.uygula else 'deneme, değişiklik yapılmadı'})"]
    hata = 0
    for marka in ("emmar", "ferroshop"):
        for kanal, blog in (agi.get(marka) or {}).items():
            if kanal not in ISLE or not isinstance(blog, dict):
                continue
            try:
                h = dagitim.hesap_getir(marka, kanal)
                liste = ISLE[kanal](marka, h, a.uygula)
                satirlar.append(f"• {marka} {kanal} ({blog.get('adres')}): {len(liste)} yazı")
                satirlar += [f"   - {x}" for x in liste[:40]]
            except Exception as e:  # noqa: BLE001
                hata += 1
                satirlar.append(f"• {marka} {kanal} ({blog.get('adres')}): ❌ {str(e)[:300]}")
    print("\n".join(satirlar), flush=True)
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
