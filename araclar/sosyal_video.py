"""YouTube'a yüklenen Shorts videolarını AYNI ANDA Facebook ve Instagram'a Reel olarak koyar.

Tetik: hafiza/youtube/yuklenenler*.md dosyasına yeni satır eklendiğinde (GitHub iş akışı).
Video, 'shorts-kuyruk' ve 'shorts-video' dallarından ürün bağlantısına göre bulunur.
Paylaşılanlar hafiza/sosyal-medya/video-paylasilan.md dosyasına yazılır; aynı video iki kez paylaşılmaz.
Para harcamaz, reklam açmaz; sadece organik paylaşım.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ortak as o  # noqa: E402

KAYIT_BASLIK = "| Tarih | Marka | YouTube | Facebook | Instagram |\n|---|---|---|---|---|\n"


def yuklenenler(dizin: str, gun: int) -> list[dict]:
    """YouTube kayıtlarından son 'gun' günde yüklenen (bağlantısı olan) videolar."""
    sinir = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=2)).date() - dt.timedelta(days=gun)
    out = []
    for yol in sorted(glob.glob(os.path.join(dizin, "yuklenenler*.md"))):
        ad = os.path.basename(yol)[:-3]
        marka = ad.split("-", 1)[1] if "-" in ad else "ambalajshop"
        for satir in open(yol, encoding="utf-8"):
            h = [x.strip() for x in re.split(r"(?<!\\)\|", satir.strip())[1:-1]]
            if len(h) < 5 or not re.match(r"\d{4}-\d{2}-\d{2}$", h[0]):
                continue
            yt = next((x for x in h if "youtube.com/" in x or "youtu.be/" in x), "")
            if not yt or dt.date.fromisoformat(h[0]) < sinir:
                continue
            out.append({"tarih": h[0], "marka": marka, "baslik": h[1].replace("\\|", "|"),
                        "urun_link": h[2], "youtube": yt})
    return out


def paylasilanlar(kayit: str) -> set[str]:
    if not os.path.exists(kayit):
        return set()
    return set(re.findall(r"https?://(?:www\.)?youtu[^\s|]+", open(kayit, encoding="utf-8").read()))


def video_dizini(klasorler: list[str]) -> dict:
    """ürün bağlantısı → (meta, mp4). Önce kuyruk, sonra tek video dalı."""
    harita: dict = {}
    for k in klasorler:
        for j in glob.glob(os.path.join(k, "**", "*.json"), recursive=True):
            try:
                m = json.load(open(j, encoding="utf-8"))
            except (ValueError, OSError):
                continue
            mp4 = os.path.join(os.path.dirname(j), m.get("dosya") or os.path.basename(j)[:-5] + ".mp4")
            if m.get("urun_link") and os.path.exists(mp4):
                harita.setdefault(m["urun_link"].rstrip("/"), (m, mp4))
    return harita


def metin_yap(m: dict, baslik: str) -> str:
    """Reel açıklaması: YouTube metninin aynısı, #Shorts yerine #reels."""
    b = re.sub(r"\s*#Shorts\b", "", m.get("baslik") or baslik).strip()
    a = (m.get("aciklama") or "").replace("#Shorts", "#reels").strip()
    # Instagram'da EN FAZLA 5 diyez (CLAUDE.md, sert sınır): sıra korunur, fazlası atılır (sezon diyezi başta kalır).
    say = [0]

    def _kes(mt):
        say[0] += 1
        return mt.group(0) if say[0] <= 5 else ""
    a = re.sub(r"\s*#\w+", _kes, a).strip()
    return f"{b}\n\n{a}" if a else b


def hemen_mi(markalar: dict, marka: str) -> bool:
    """FB/IG paylaşımı gece, üretimden hemen sonra mı yapılır? (Emmar, FerroShop: evet; YouTube'a Mac ayrıca yükler.)
    Kanalı hiç olmayan marka için de evet."""
    yt = markalar.get(marka, {}).get("youtube") or {}
    return bool(yt.get("fb_ig_hemen") or not yt.get("kanal_id"))


def kanalsiz(kuyruk_kok: str, kayit: str, deneme: bool) -> int:
    """YouTube kanalı OLMAYAN markalar (11.12.2026: Emmar, FerroShop): gece üretilip kontrol ajanından geçen videoları
    doğrudan kendi Facebook sayfası + Instagram hesabına Reel olarak koyar (patron: "bana sormadan yayınla",
    "kendi hesaplarından paylaş"). Kayıt: video-paylasilan.md + hafiza/youtube/yuklenenler-<marka>.md (aynı ürün
    tekrar seçilmesin diye)."""
    import meta
    markalar = o.markalar_yukle()
    yapilan = open(kayit, encoding="utf-8").read() if os.path.exists(kayit) else ""
    bugun = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=2)).date().isoformat()
    satirlar, marka_satir = [], {}
    for kj in sorted(glob.glob(os.path.join(kuyruk_kok, "**", "kuyruk.json"), recursive=True)):
        k = json.load(open(kj, encoding="utf-8"))
        marka = k.get("marka", "")
        if not marka or not hemen_mi(markalar, marka):
            continue  # AmbalajShop: FB/IG, YouTube yüklemesinden sonra (Mac görevi → yuklenenler.md)
        for v in k.get("videolar", []):
            mp4 = os.path.join(os.path.dirname(kj), v["klasor"], v["mp4"]) if v.get("klasor") else \
                os.path.join(os.path.dirname(kj), v["mp4"])
            anahtar = f"{marka}:{v['urun_link']}:{bugun}"
            if anahtar in yapilan or not os.path.exists(mp4):
                print(f"- atlandı ({'zaten paylaşıldı' if anahtar in yapilan else 'dosya yok'}): {v['urun_link']}")
                continue
            metin = metin_yap(v, v.get("baslik", ""))
            if deneme:
                print(f"- [deneme] {marka} {mp4}\n{metin}\n")
                continue
            if not meta.bagli_mi():
                print("META_TOKEN yok; paylaşım atlandı.")
                return 0
            s = meta.video_paylas(marka, mp4, metin)
            print(f"- {marka} {v['urun_link']}: {s}")
            if any(x.startswith("✓") for x in s.values()):
                satirlar.append(f"| {bugun} | {marka} | {anahtar} | {s.get('facebook', '-')} | {s.get('instagram', '-')} |\n")
                b = v.get("baslik", "").replace("|", "\\|")
                marka_satir.setdefault(marka, []).append(
                    f"| {bugun} | {b} | {v['urun_link']} | {v.get('blog') or ''} | FB+IG: {s.get('facebook', '-')} |\n")
    if satirlar:
        ilk = not os.path.exists(kayit)
        os.makedirs(os.path.dirname(kayit), exist_ok=True)
        with open(kayit, "a", encoding="utf-8") as f:
            if ilk:
                f.write("# Facebook + Instagram Reels (YouTube Shorts ile aynı videolar)\n\n" + KAYIT_BASLIK)
            f.writelines(satirlar)
    for marka, sat in marka_satir.items():
        yol = os.path.join("hafiza", "youtube", markalar[marka]["youtube"].get("kayit") or f"yuklenenler-{marka}.md")
        ilk = not os.path.exists(yol)
        with open(yol, "a", encoding="utf-8") as f:
            if ilk:
                f.write(f"# {markalar[marka]['ad']} — Shorts videoları (YouTube kanalı yok; Facebook + Instagram Reels)\n\n"
                        "| Tarih | Başlık | Ürün | Blog | Paylaşım |\n|---|---|---|---|---|\n")
            f.writelines(sat)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kanalsiz-kuyruk", help="YouTube kanalı olmayan markaların kuyruk klasörü (doğrudan FB+IG)")
    ap.add_argument("--kayit-dizini", default="hafiza/youtube")
    ap.add_argument("--video", action="append", default=[])
    ap.add_argument("--kayit", default="hafiza/sosyal-medya/video-paylasilan.md")
    ap.add_argument("--gun", type=int, default=1)
    ap.add_argument("--en-fazla", type=int, default=12)
    ap.add_argument("--deneme", action="store_true", help="paylaşmadan ne yapılacağını yazar")
    a = ap.parse_args()
    if a.kanalsiz_kuyruk:
        return kanalsiz(a.kanalsiz_kuyruk, a.kayit, a.deneme)

    yapilan = paylasilanlar(a.kayit)
    markalar = o.markalar_yukle()
    # FB/IG'si gece zaten yapılan markalar (Emmar, FerroShop) burada TEKRAR paylaşılmaz.
    bekleyen = [v for v in yuklenenler(a.kayit_dizini, a.gun)
                if v["youtube"] not in yapilan and not hemen_mi(markalar, v["marka"])]
    harita = video_dizini(a.video)
    print(f"Bekleyen: {len(bekleyen)} video; bulunan dosya: {len(harita)}")
    if not bekleyen:
        return 0
    import meta
    if not a.deneme and not meta.bagli_mi():
        print("META_TOKEN yok; paylaşım atlandı.")
        return 0
    for v in bekleyen[: a.en_fazla]:
        if v["youtube"] in yapilan:  # aynı çalışmada iki satır olursa
            continue
        bul = harita.get(v["urun_link"].rstrip("/"))
        if not bul:
            print(f"- video dosyası bulunamadı, atlandı: {v['youtube']} ({v['urun_link']})")
            continue
        m, mp4 = bul
        metin = metin_yap(m, v["baslik"])
        if a.deneme:
            print(f"- [deneme] {v['marka']} {os.path.basename(mp4)}\n{metin}\n")
            continue
        try:
            s = meta.video_paylas(v["marka"], mp4, metin)
        except meta.MetaHatasi as e:
            print(f"- {v['youtube']}: {e}")
            continue
        print(f"- {v['youtube']}: {s}")
        if any(x.startswith("✓") for x in s.values()):
            # Kayıt HER paylaşımdan hemen sonra yazılır (iş yarıda kesilse bile video tekrar paylaşılmasın).
            satir = (f"| {dt.date.today().isoformat()} | {v['marka']} | {v['youtube']} | "
                     f"{s.get('facebook', '-')} | {s.get('instagram', '-')} |")
            os.makedirs(os.path.dirname(a.kayit), exist_ok=True)
            ilk = not os.path.exists(a.kayit)
            with open(a.kayit, "a", encoding="utf-8") as f:
                if ilk:
                    f.write("# Facebook + Instagram Reels (YouTube Shorts ile aynı videolar)\n\n" + KAYIT_BASLIK)
                f.write(satir.replace("\n", " ").rstrip() + "\n")
            yapilan.add(v["youtube"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
