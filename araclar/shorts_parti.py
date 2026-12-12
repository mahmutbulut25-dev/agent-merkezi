#!/usr/bin/env python3
"""Gece toplu Shorts üretimi: kontrolden GEÇEN N video üretir, kuyruk klasörüne koyar.

Patron kararı (10 Aralık 2026): "bilgisayar ilk açıldığında bütün videoları üret ve onları yayınla", "zamana yayma".
Videolar gece GitHub'da üretilir (Mac kapalıyken); Mac açılınca saat başı görev kuyruğu bulur ve hepsini hemen yükler.
Kontrolden geçmeyen video kuyruğa girmez; yerine başka ürün denenir (en fazla 2N deneme).
ChatGPT görsel üretemezse (sınır/bağlantı) parti orada durur: kalitesiz video üretilmez.

Kullanım: python3 araclar/shorts_parti.py --adet 6 --cikti calisma/cikti/kuyruk
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
MARKALAR = json.loads((KOK / "config" / "markalar.json").read_text(encoding="utf-8"))["markalar"]


def _bugun() -> str:
    """Bükreş saatine göre bugünün tarihi (yükleyici görev de bunu karşılaştırır)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Europe/Bucharest")).date().isoformat()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--marka", default="ambalajshop")
    p.add_argument("--adet", type=int, default=6)
    p.add_argument("--cikti", default=str(KOK / "calisma" / "cikti" / "kuyruk"))
    p.add_argument("--baslangic-sira", type=int, default=0)
    a = p.parse_args()
    cikti = Path(a.cikti)
    shutil.rmtree(cikti, ignore_errors=True)
    cikti.mkdir(parents=True)
    secilen, videolar, reddedilen = [], [], []
    deneme = 0
    while len(videolar) < a.adet and deneme < 3 * a.adet:  # kontrol ajanı ~%40 geçiriyor
        deneme += 1
        # AmbalajShop: öncelik grubu sırası; diğerleri: her denemede başka kategori (reddedilen ürünün kategorisinde takılmasın)
        sira = a.baslangic_sira + (len(videolar) if a.marka == "ambalajshop" else deneme - 1)
        klasor = cikti / f"{len(videolar) + 1:02d}"
        shutil.rmtree(klasor, ignore_errors=True)
        oncelik = []
        if a.marka == "ambalajshop":
            oncelik = ["--oncelik", "cutie pizza"]  # grup sırası shorts_uret içinde döner
        else:
            for k in MARKALAR.get(a.marka, {}).get("oncelikli_kelimeler", [])[:8]:
                oncelik += ["--oncelik", k]
        r = subprocess.run([sys.executable, str(KOK / "araclar" / "shorts_uret.py"), "--marka", a.marka, *oncelik,
                            "--mod", "hikaye", "--sira", str(sira),
                            "--klasor", str(klasor), "--haric", ",".join(secilen)], cwd=KOK)
        jsonlar = list(klasor.glob("*.json")) if klasor.exists() else []
        if r.returncode != 0 or not jsonlar:
            print(f"⚠️ deneme {deneme}: video üretilemedi (çıkış {r.returncode}); parti durduruldu.")
            break
        meta = json.loads(jsonlar[0].read_text(encoding="utf-8"))
        secilen.append(meta["urun_link"])
        if meta.get("bilgi", {}).get("tur") == "stok" or not meta.get("bilgi", {}).get("yapay_zeka"):
            print("⚠️ ChatGPT sahne üretemedi (sınır dolmuş olabilir); parti durduruldu.")
            shutil.rmtree(klasor, ignore_errors=True)
            break
        if not meta.get("yayinla"):
            reddedilen.append({"urun_link": meta["urun_link"], "sorunlar": meta.get("kontrol", {}).get("sorunlar", [])})
            print(f"⛔ reddedildi: {meta['urun_link']}")
            shutil.rmtree(klasor, ignore_errors=True)
            continue
        mp4 = next(klasor.glob("*.mp4"))
        videolar.append({"klasor": klasor.name, "mp4": mp4.name, "baslik": meta["baslik"],
                         "aciklama": meta["aciklama"], "urun_link": meta["urun_link"], "blog": meta.get("blog", ""),
                         "puan": meta.get("kontrol", {}).get("puan")})
        print(f"✅ {len(videolar)}/{a.adet}: {meta['baslik']}")
    (cikti / "kuyruk.json").write_text(json.dumps({"tarih": _bugun(), "marka": a.marka,
                                                   "kanal": MARKALAR.get(a.marka, {}).get("youtube", {}),
                                                   "videolar": videolar,
                                                   "reddedilen": reddedilen}, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    print(f"Kuyruk: {len(videolar)} video hazır, {len(reddedilen)} reddedildi.")
    return 0 if videolar else 1


if __name__ == "__main__":
    sys.exit(main())
