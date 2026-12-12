"""Gece Shorts partisinin Telegram özeti (patron sorunu hemen görsün; videolar sessizce eksik kalmasın)."""
from __future__ import annotations

import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as o  # noqa: E402


def main() -> int:
    kok = sys.argv[1] if len(sys.argv) > 1 else "calisma/cikti/kuyruk"
    sonuc = sys.argv[2] if len(sys.argv) > 2 else "success"
    markalar = o.markalar_yukle()
    satirlar, sorun = [], sonuc != "success"
    for kj in sorted(glob.glob(os.path.join(kok, "**", "kuyruk.json"), recursive=True)):
        k = json.load(open(kj, encoding="utf-8"))
        m = k.get("marka", "?")
        hedef = (markalar.get(m, {}).get("youtube") or {}).get("gunluk", 6)
        n, red = len(k.get("videolar", [])), len(k.get("reddedilen", []))
        yt = markalar.get(m, {}).get("youtube") or {}
        if yt.get("kanal_id") and yt.get("fb_ig_hemen"):
            nereye = "Facebook + Instagram'da yayınlandı; YouTube'a Mac açılınca"
        elif yt.get("kanal_id"):
            nereye = "kuyrukta: Mac açılınca YouTube + TikTok + Pinterest, sonra Facebook + Instagram"
        else:
            nereye = "Facebook + Instagram'da yayınlandı"
        satirlar.append(f"{'✅' if n >= hedef else '⚠️'} {markalar.get(m, {}).get('ad', m)}: {n}/{hedef} video ({nereye})"
                        + (f", {red} tanesi kontrol ajanınca reddedildi" if red else ""))
        sorun = sorun or n < hedef
    if not satirlar:
        satirlar.append("⚠️ Hiç video üretilemedi (ChatGPT görsel sınırı veya bağlantı sorunu olabilir).")
        sorun = True
    bas = "⚠️ Gece videoları eksik" if sorun else "🎬 Gece videoları hazır"
    o.telegram_gonder(bas + "\n" + "\n".join(satirlar))
    print(bas, *satirlar, sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
