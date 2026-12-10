#!/usr/bin/env python3
"""YouTube Shorts üretici (AmbalajShop) — gerçek ürün fotoğraflarından 1080x1920 dikey video.

Ne yapar:
  1. Markanın canlı ürün feed'ini okur (config/markalar.json → urun_feed), stokta olan ürünleri alır,
     "haric_kelimeler"i çıkarır, daha önce video yapılmış ürünleri (hafiza/youtube/yuklenenler.md) atlar.
  2. Öncelik kelimelerine (ör. pizza) uyan bir ürün seçer, ürünün GERÇEK fotoğraflarını indirir.
  3. 3 sahneli (~18 sn) sessiz bir video yapar: soru → ürün adı → "Detalii pe ambalajshop.ro".
     Yazılar sadece ürün başlığından ve sabit, doğru cümlelerden gelir: FİYAT YOK, uydurma iddia YOK.
  4. calisma/cikti/shorts/ altına <ad>.mp4 + <ad>.json (YouTube başlığı/açıklaması) yazar.

Kullanım: python3 araclar/shorts_uret.py --marka ambalajshop --oncelik pizza --oncelik hartie [--blog URL]
Anahtar/jeton kullanmaz.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import subprocess
import sys
import textwrap
import unicodedata
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402
import urun_listesi as ul  # noqa: E402

W, H = 1080, 1920
SAHNE_SN = 2.6   # hızlı kesmeler: 5 vuruş ≈ 12-13 sn (Shorts'ta tekrar izlenme artar)
FPS = 30
LACIVERT = (30, 58, 95)
KAYIT = o.HAFIZA / "youtube" / "yuklenenler.md"
CIKTI = o.CALISMA / "cikti" / "shorts"
UA = "Mozilla/5.0 (compatible; AgentMerkezi/1.0; +https://github.com)"

# (aranacak kelimeler, kanca sorusu, merak cümlesi) — ilk eşleşen kullanılır.
# Hepsi SORU veya davet: sayı, fiyat, "en iyi", "kanıtlanmış" gibi doğrulanamayan iddia YOK.
SORULAR = [
    (("hartie", "hârtie"), "Ce pui sub pizza în cutie?", "Detaliul pe care clientul îl observă"),
    (("pizza",), "Ce cutie folosești pentru livrarea pizzei?", "Uite o variantă pentru pizzeria ta"),
    (("caserol",), "În ce trimiți mâncarea la pachet?", "Uite o variantă pentru take-away"),
    (("pahar",), "În ce servești cafeaua la pachet?", "Uite o variantă pentru cafenea"),
    (("tort", "prajitur", "prăjitur", "cofetar", "cofetăr", "patiser"),
     "Cum ambalezi prăjiturile pentru client?", "Uite o variantă pentru cofetărie"),
    (("burger", "hamburger"), "În ce livrezi burgerii?", "Uite o variantă pentru fast-food"),
    (("punga", "pungă", "pungi", "sacos", "sacoș"), "Cum pleacă clientul cu comanda?", "Uite o variantă pentru magazin"),
]
SORU_VARSAYILAN = ("Ce ambalaj folosești în localul tău?", "Uite o variantă pentru HoReCa")


def sade(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", t.lower()) if not unicodedata.combining(c))


def soru_bul(baslik: str) -> tuple[str, str]:
    s = sade(baslik)
    for kelimeler, soru, merak in SORULAR:
        if any(sade(k) in s for k in kelimeler):
            return soru, merak
    return SORU_VARSAYILAN


def yapilanlar() -> set[str]:
    if not KAYIT.exists():
        return set()
    return {ul.ana_link(u) for u in re.findall(r"https://[^\s|)]+", KAYIT.read_text(encoding="utf-8"))}


def urun_sec(urunler: list[dict], marka_ayar: dict, oncelik: list[str], haric: set[str]) -> dict | None:
    haric_k = [sade(k) for k in marka_ayar.get("haric_kelimeler", [])]
    adaylar, gorulen = [], set()
    for u in urunler:
        link = ul.ana_link(u["link"])
        metin = sade(f"{u['baslik']} {u.get('kategori', '')}")
        if link in gorulen or link in haric or not ul.stokta_mi(u) or any(k in metin for k in haric_k):
            continue
        gorulen.add(link)
        adaylar.append(u)
    for kelime in oncelik:
        for u in adaylar:
            if sade(kelime) in sade(u["baslik"]):
                return u
    return adaylar[0] if adaylar else None


def foto_indir(url: str) -> Image.Image:
    r = requests.get(url, timeout=60, headers={"User-Agent": UA})
    r.raise_for_status()
    im = Image.open(io.BytesIO(r.content))
    im = ImageOps.exif_transpose(im).convert("RGBA")
    arka = Image.new("RGBA", im.size, (255, 255, 255, 255))
    return Image.alpha_composite(arka, im).convert("RGB")


def font(boyut: int, kalin: bool = True) -> ImageFont.FreeTypeFont:
    adaylar = (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"] if kalin
               else ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"])
    for kok in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/", ""):
        for ad in adaylar:
            try:
                return ImageFont.truetype(kok + ad, boyut)
            except OSError:
                continue
    return ImageFont.load_default()


def yazi_blok(d: ImageDraw.ImageDraw, metin: str, y: int, boyut: int, renk, genislik_karakter: int,
              kalin: bool = True) -> int:
    f = font(boyut, kalin)
    for satir in textwrap.wrap(metin, genislik_karakter):
        b = d.textbbox((0, 0), satir, font=f)
        d.text(((W - (b[2] - b[0])) / 2, y), satir, font=f, fill=renk)
        y += int(boyut * 1.25)
    return y


def detay(foto: Image.Image, oran: float = 0.6) -> Image.Image:
    """Fotoğrafın ortasından yakın plan (detay çekimi hissi)."""
    w, h = foto.size
    cw, ch = int(w * oran), int(h * oran)
    return foto.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2))


def sahne(foto: Image.Image | None, ust: str, alt: str = "", alt_kucuk: str = "",
          tam_ekran_yazi: bool = False) -> Image.Image:
    im = Image.new("RGB", (W, H), LACIVERT if tam_ekran_yazi else (255, 255, 255))
    d = ImageDraw.Draw(im)
    if tam_ekran_yazi:  # kanca ekranı: koyu zemin, dev yazı, arkada soluk ürün
        if foto is not None:
            arka = ImageOps.fit(foto, (W, H)).convert("L").convert("RGB")
            im = Image.blend(im, arka, 0.18)
            d = ImageDraw.Draw(im)
        satirlar = textwrap.wrap(ust, 14)
        y = (H - len(satirlar) * int(92 * 1.25)) // 2 - 120
        yazi_blok(d, ust, y, 92, (255, 255, 255), 14)
        if alt:
            yazi_blok(d, alt, y + len(satirlar) * 115 + 60, 56, (255, 214, 102), 28)
        return im
    d.rectangle([0, 0, W, 430], fill=LACIVERT)
    yazi_blok(d, ust, 150, 68, (255, 255, 255), 24)
    kutu = ImageOps.contain(foto, (W - 160, 900))  # küçük fotoğrafları da büyütür
    im.paste(kutu, ((W - kutu.width) // 2, 500 + (900 - kutu.height) // 2))
    y = 1440
    if alt:
        y = yazi_blok(d, alt, y, 52, LACIVERT, 28)
    if alt_kucuk:
        yazi_blok(d, alt_kucuk, y + 20, 44, (90, 90, 90), 38, kalin=False)
    # alt kısım Shorts arayüzünün altında kalır; marka adı üst bandın altında, güvenli alanda
    yazi_blok(d, "AmbalajShop.ro", 365, 34, (255, 214, 102), 30)
    return im


def video_yap(sahneler: list[Path], cikti: Path) -> None:
    girdiler, filtre = [], []
    for i, s in enumerate(sahneler):
        girdiler += ["-i", str(s)]  # tek kare; zoompan d= ile tam SAHNE_SN uzunluğunda kare üretir
        # dinamik yakınlaştırma: ilk sahne hızlı "punch-in", diğerleri yavaş Ken Burns
        hiz = 0.0035 if i == 0 else 0.0012
        kare = int(SAHNE_SN * FPS)
        filtre.append(f"[{i}:v]scale=1296:2304,zoompan=z='min(zoom+{hiz},1.15)':d={kare}"
                      f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS},trim=duration={SAHNE_SN},setpts=PTS-STARTPTS,setsar=1[v{i}]")
    gecis = 0.25
    gecisler = ["slideleft", "smoothup", "fade", "slideleft", "smoothup"]
    akis, ofset = "[v0]", SAHNE_SN - gecis
    for i in range(1, len(sahneler)):
        cikis = f"[x{i}]"
        filtre.append(f"{akis}[v{i}]xfade=transition={gecisler[i % len(gecisler)]}:duration={gecis}"
                      f":offset={ofset:.2f}{cikis}")
        akis, ofset = cikis, ofset + SAHNE_SN - gecis
    toplam = SAHNE_SN * len(sahneler) - gecis * (len(sahneler) - 1)
    # alttaki ilerleme çubuğu (izleyiciyi sona kadar tutar)
    filtre.append(f"{akis}drawbox=x=0:y={H - 14}:w='iw*t/{toplam:.2f}':h=14:color=0xFFD666@1:t=fill[son]")
    akis = "[son]"
    komut = ["ffmpeg", "-y", "-loglevel", "error", *girdiler, "-filter_complex", ";".join(filtre),
             "-map", akis, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(cikti)]
    subprocess.run(komut, check=True)


def kisalt(t: str, n: int) -> str:
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--marka", default="ambalajshop")
    p.add_argument("--oncelik", action="append", default=[])
    p.add_argument("--blog", default="", help="İlgili blog yazısının adresi (açıklamaya eklenir)")
    a = p.parse_args()

    ayar = json.loads((o.KOK / "config" / "markalar.json").read_text(encoding="utf-8"))["markalar"][a.marka]
    urunler = ul.feed_indir(ayar["urun_feed"])
    u = urun_sec(urunler, ayar, a.oncelik or ["pizza"], yapilanlar())
    if not u:
        print("Uygun ürün bulunamadı.")
        return 1

    fotolar = []
    for url in [u["foto"], *u.get("ek_fotolar", [])][:3]:
        try:
            fotolar.append(foto_indir(url))
        except Exception as e:  # noqa: BLE001
            print(f"foto atlandı: {url} ({e})")
    if not fotolar:
        print("Ürün fotoğrafı indirilemedi.")
        return 1
    while len(fotolar) < 3:
        fotolar.append(fotolar[0])

    soru, merak = soru_bul(u["baslik"])
    ad = re.sub(r"[^a-z0-9]+", "-", sade(u["baslik"]))[:50].strip("-")
    klasor = CIKTI
    klasor.mkdir(parents=True, exist_ok=True)
    yollar = []
    son_yazi = "Ghidul complet e în descriere" if a.blog else "Link în descriere"
    for i, im in enumerate([
        sahne(fotolar[0], soru, tam_ekran_yazi=True),                       # 1 kanca
        sahne(detay(fotolar[0]), merak),                                    # 2 merak + yakın plan
        sahne(fotolar[1], "Uite produsul", kisalt(u["baslik"], 90)),         # 3 ürün (ad alt bölümde)
        sahne(detay(fotolar[2], 0.7), "Vezi detaliile produsului"),          # 4 detay
        sahne(fotolar[0], son_yazi, "ambalajshop.ro", tam_ekran_yazi=True),  # 5 çağrı
    ]):
        yol = klasor / f"{ad}-{i}.png"
        im.save(yol)
        yollar.append(yol)
    mp4 = klasor / f"{ad}.mp4"
    video_yap(yollar, mp4)
    for y in yollar:
        y.unlink()

    link = ul.ana_link(u["link"])
    aciklama = [kisalt(u["baslik"], 200), "", f"Detalii produs: {link}"]
    if a.blog:
        aciklama += [f"Ghid complet: {a.blog}"]
    aciklama += ["", "AmbalajShop.ro – ambalaje pentru HoReCa în România.", "", "#Shorts #ambalaje #horeca"]
    meta = {
        "baslik": kisalt(soru, 90) + " #Shorts",
        "aciklama": "\n".join(aciklama),
        "urun_link": link,
        "blog": a.blog,
        "dosya": mp4.name,
    }
    (klasor / f"{ad}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
