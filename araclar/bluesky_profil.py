"""Bluesky profil fotoğrafı (avatar) — profilde avatar yoksa markanın logosunu yükler; ad ve tanıtım yazısına DOKUNMAZ.
Web'de dosya seçici açılamadığı için (20.12.2026) API ile yapılır. Logo: agents/sosyal-medya/referans/avatar-<marka>.png
Çalıştırma: GitHub Actions → "Bluesky Profil" (elle). Uygulama şifresi secret'tan (BLUESKY_SIFRE_<MARKA>).
"""
from __future__ import annotations

import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dagitim  # noqa: E402

BSKY = "https://bsky.social/xrpc"
KOK = Path(__file__).resolve().parent.parent


def main() -> int:
    for marka, kanallar in dagitim.hesaplar().items():
        h = (kanallar or {}).get("bluesky")
        logo = KOK / "agents" / "sosyal-medya" / "referans" / f"avatar-{marka}.png"
        if not h or not logo.exists():
            continue
        s = requests.post(f"{BSKY}/com.atproto.server.createSession",
                          json={"identifier": h["handle"], "password": h["app_sifre"]}, timeout=30).json()
        bas = {"Authorization": f"Bearer {s['accessJwt']}"}
        r = requests.get(f"{BSKY}/com.atproto.repo.getRecord", headers=bas, timeout=30,
                         params={"repo": s["did"], "collection": "app.bsky.actor.profile", "rkey": "self"})
        kayit = r.json().get("value", {}) if r.ok else {"$type": "app.bsky.actor.profile"}
        if kayit.get("avatar"):
            print(f"{marka}: avatar zaten var")
            continue
        blob = requests.post(f"{BSKY}/com.atproto.repo.uploadBlob", data=logo.read_bytes(), timeout=60,
                             headers=bas | {"Content-Type": "image/png"}).json()["blob"]
        kayit["avatar"] = blob
        kayit.setdefault("$type", "app.bsky.actor.profile")
        w = requests.post(f"{BSKY}/com.atproto.repo.putRecord", headers=bas, timeout=30,
                          json={"repo": s["did"], "collection": "app.bsky.actor.profile", "rkey": "self",
                                "record": kayit})
        print(f"{marka}: avatar {'yüklendi' if w.ok else 'HATA ' + str(w.status_code)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
