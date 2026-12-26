#!/usr/bin/env python3
"""Shorts video motoru — kare kare animasyon + kendi ürettiğimiz müzik ve ses efektleri.

Telif sorunu yok: müzik ve efektler burada matematikle sentezlenir (hazır parça kullanılmaz).
Görsel: lacivert marka zemini, gölgeli beyaz kart içinde ürün fotoğrafı (zıplayarak girer),
kelime kelime "pop" eden yazılar, sahne başlarında hızlı kaydırma (whip) geçişi, altta ilerleme çubuğu.

Kullanım (shorts_uret.py çağırır):
    sahneler = [Sahne(...), ...]
    video_uret(sahneler, cikti_mp4, tohum="urun-linki")
"""
from __future__ import annotations

import math
import random
import subprocess
import re
import textwrap
import wave
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
SR = 44100
SAHNE_SN = 2.6
LACIVERT = (24, 48, 84)
LACIVERT_ACIK = (44, 86, 140)
SARI = (255, 210, 90)
BEYAZ = (255, 255, 255)


# ───────────────────────── yazı tipleri ─────────────────────────
def font(boyut: int, kalin: bool = True) -> ImageFont.FreeTypeFont:
    adlar = (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"] if kalin
             else ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"])
    for kok in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/", ""):
        for ad in adlar:
            try:
                return ImageFont.truetype(kok + ad, boyut)
            except OSError:
                continue
    return ImageFont.load_default()


def yazi_resmi(metin: str, boyut: int, renk=BEYAZ, kalin: bool = True, golge: bool = True,
               kutu: tuple | None = None) -> np.ndarray:
    """Tek parça yazıyı RGBA dizi olarak çizer (isteğe bağlı vurgu kutusu ve gölge)."""
    f = font(boyut, kalin)
    b = f.getbbox(metin)
    pad = int(boyut * 0.28)
    w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kutu:
        d.rounded_rectangle([0, 0, w, h], radius=int(boyut * 0.25), fill=kutu)
    elif golge:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text((pad - b[0] + 5, pad - b[1] + 6), metin, font=f, fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(5)))
        d = ImageDraw.Draw(im)
    d.text((pad - b[0], pad - b[1]), metin, font=f, fill=renk)
    return np.array(im)


# ───────────────────────── sahne tanımı ─────────────────────────
@dataclass
class Yazi:
    dizi: np.ndarray        # RGBA
    merkez: tuple[int, int]  # ekranda merkez (x, y)
    baslangic: float         # sahne içi saniye


@dataclass
class Sahne:
    tur: str                       # "kanca" | "urun" | "cagri"
    foto: Image.Image | None
    baslik: str = ""
    alt: str = ""
    vurgu: str = ""                # kancada sarı kutuyla vurgulanacak kelime
    yazilar: list[Yazi] = field(default_factory=list)
    zemin: np.ndarray | None = None
    kart: np.ndarray | None = None  # RGBA
    klip: Path | None = None        # lisanslı stok video (arka plan)
    sure: float = SAHNE_SN          # sahne süresi (seslendirmeye göre uzar)
    logo: Image.Image | None = None # final sahnesinde marka logosu
    marka_ad: str = "AmbalajShop.ro"  # üst köşedeki küçük marka etiketi
    ses: np.ndarray | None = None   # bu sahnenin Romence seslendirmesi (44.1 kHz mono)
    _cap: object | None = None
    _son_kare: np.ndarray | None = None
    canli: object | None = None     # hazır video zemin (hikaye_video.VideoKaynak); yoksa klasik yakınlaşma
    altyazi: str = ""               # seslendirmenin BİREBİR altyazısı (patron 24.12.2026: "altyazı eksiksiz")


def _zemin_marka() -> np.ndarray:
    """Lacivert degrade + yumuşak çapraz ışık. Hareket için ekrandan biraz uzun."""
    y = np.linspace(0, 1, H + 240)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    a = np.clip(0.55 * (1 - y) + 0.45 * np.exp(-((x - 0.8) ** 2 + (y - 0.15) ** 2) / 0.08), 0, 1)
    c1, c2 = np.array(LACIVERT, float), np.array(LACIVERT_ACIK, float)
    z = c1[None, None, :] * (1 - a[..., None]) + c2[None, None, :] * a[..., None]
    return z.astype(np.uint8)


def _zemin_foto(foto: Image.Image) -> np.ndarray:
    """Kanca ve çağrı sahnesi: ürün fotoğrafı bulanık + koyu lacivert örtü."""
    f = ImageOps.fit(foto.convert("RGB"), (W, H + 240)).filter(ImageFilter.GaussianBlur(28))
    z = np.array(f).astype(np.float32)
    ortu = np.array(LACIVERT, np.float32)[None, None, :]
    return (z * 0.28 + ortu * 0.72).astype(np.uint8)


def beyaz_kirp(foto: Image.Image, esik: int = 242, pay: float = 0.04) -> Image.Image:
    """Ürün fotoğrafındaki boş beyaz kenarları kırpar (küçük ürünler kartta minik görünmesin)."""
    g = np.array(foto.convert("L"))
    ys, xs = np.where(g < esik)
    if len(xs) < 50:
        return foto
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    px, py = int((x1 - x0) * pay) + 2, int((y1 - y0) * pay) + 2
    return foto.crop((max(0, x0 - px), max(0, y0 - py), min(foto.width, x1 + px), min(foto.height, y1 + py)))


def _kart(foto: Image.Image, en: int = 900, boy: int = 900) -> np.ndarray:
    """Beyaz yuvarlak köşeli kart + yumuşak gölge, içinde ürün fotoğrafı."""
    pad, golge = 36, 40
    tw, th = en + 2 * golge, boy + 2 * golge
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    g = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle([golge, golge + 18, golge + en, golge + boy + 18], 48, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(22)))
    ImageDraw.Draw(im).rounded_rectangle([golge, golge, golge + en, golge + boy], 48, fill=(255, 255, 255, 255))
    f = ImageOps.contain(beyaz_kirp(foto.convert("RGB")), (en - 2 * pad, boy - 2 * pad))
    im.paste(f, (golge + (en - f.width) // 2, golge + (boy - f.height) // 2))
    return np.array(im)


def _satirlar_kelime_kelime(metin: str, boyut: int, genislik: int, y_merkez: int, t0: float,
                            aralik: float, vurgu: str) -> list[Yazi]:
    """Metni satırlara böler, her kelimeyi ayrı 'pop' öğesi yapar."""
    f = font(boyut)
    bosluk = f.getlength(" ")
    satirlar, satir = [], []
    for k in metin.split():
        deneme = " ".join(satir + [k])
        if satir and f.getlength(deneme) > genislik:
            satirlar.append(satir)
            satir = [k]
        else:
            satir.append(k)
    if satir:
        satirlar.append(satir)
    satir_h = int(boyut * 1.32)
    y0 = y_merkez - (len(satirlar) - 1) * satir_h // 2
    yazilar, t = [], t0
    for i, s in enumerate(satirlar):
        genis = sum(f.getlength(k) for k in s) + bosluk * (len(s) - 1)
        x = W / 2 - genis / 2
        for k in s:
            kw = f.getlength(k)
            vurgulu = vurgu and k.strip("?!.,").lower() == vurgu.lower()
            d = yazi_resmi(k, boyut, renk=LACIVERT if vurgulu else BEYAZ, kutu=SARI + (255,) if vurgulu else None)
            yazilar.append(Yazi(d, (int(x + kw / 2), y0 + i * satir_h), t))
            x += kw + bosluk
            t += aralik
    return yazilar


def _kapla(kare: np.ndarray) -> np.ndarray:
    """Yatay/dikey her videoyu 1080x1920 dikey kadraja ortadan kırparak oturtur."""
    h, w = kare.shape[:2]
    olcek = max(W / w, H / h)
    kare = cv2.resize(kare, (int(w * olcek + 1), int(h * olcek + 1)), interpolation=cv2.INTER_LINEAR)
    h, w = kare.shape[:2]
    x0, y0 = (w - W) // 2, (h - H) // 2
    return kare[y0:y0 + H, x0:x0 + W]


def _klip_karesi(s: Sahne) -> np.ndarray | None:
    if s.klip is None:
        return None
    if s._cap is None:
        s._cap = cv2.VideoCapture(str(s.klip))
    ok, kare = s._cap.read()
    if not ok:  # klip bittiyse son kareyi tut
        return s._son_kare
    kare = cv2.cvtColor(_kapla(kare), cv2.COLOR_BGR2RGB)
    karart = 0.42 if s.tur in ("kanca", "cagri") else 0.30
    ortu = np.full_like(kare, LACIVERT)
    s._son_kare = cv2.addWeighted(kare, karart, ortu, 1 - karart, 0)
    return s._son_kare


def _karartma(boy: int) -> np.ndarray:
    y = np.linspace(0, 1, boy, dtype=np.float32)[:, None, None]
    return 1 - 0.55 * np.clip((0.30 - y) / 0.30, 0, 1) - 0.60 * np.clip((y - 0.62) / 0.38, 0, 1)


def _zemin_tam(foto: Image.Image) -> np.ndarray:
    """Çizgi film sahnesi: tam ekran (Ken Burns için %10 büyük), yazılar okunsun diye üst/alt hafif karartma."""
    W2, H2 = int(W * 1.1), int(H * 1.1)
    z = np.array(ImageOps.fit(foto.convert("RGB"), (W2, H2))).astype(np.float32)
    return (z * _karartma(H2)).astype(np.uint8)


def _bolunmez(metin: str) -> str:
    """Ölçüler satır sonunda bölünmesin: "129 × 179 cm", "2 m", "Ø 22" tek parça kalır."""
    metin = re.sub(r"(\d)\s+([×x])\s+(?=\d)", "\\1\u00a0\\2\u00a0", metin)
    metin = re.sub(r"(\d)\s+(cm|mm|m|ml|l|kg|g|buc|bucăți|OZ)\b", "\\1\u00a0\\2", metin)
    return re.sub(r"([ØøΦ])\s+(?=\d)", "\\1\u00a0", metin)


def _blok(metin: str, boyut: int, y: int, t0: float, renk=BEYAZ, kutu=None, genislik: int = 26) -> list[Yazi]:
    metin = _bolunmez(metin)
    return [Yazi(yazi_resmi(sat, boyut, renk=renk, kutu=kutu), (W // 2, y + i * int(boyut * 1.3)), t0 + i * 0.08)
            for i, sat in enumerate(textwrap.wrap(metin, genislik, break_on_hyphens=False)[:3])]


def _altyazi(metin: str, y: int, kucuk: bool = False) -> list[Yazi]:
    """Seslendirme altyazısı: beyaz yazı, yarı saydam siyah şerit, en fazla 3 satır, sahne başından itibaren görünür."""
    metin = _bolunmez(metin.strip())
    satirlar = textwrap.wrap(metin, 30, break_on_hyphens=False)
    boyut = 40 if kucuk else (46 if len(satirlar) <= 3 else 40)
    if len(satirlar) > 3 or kucuk:
        satirlar = textwrap.wrap(metin, 36, break_on_hyphens=False)
    return [Yazi(yazi_resmi(sat, boyut, renk=BEYAZ, kutu=(0, 0, 0, 170)), (W // 2, y + i * int(boyut * 1.32)), 0.0)
            for i, sat in enumerate(satirlar[:4])]


def _logo_rozeti(logo: Image.Image, en: int = 560) -> np.ndarray:
    """Logoyu beyaz, yuvarlak köşeli, gölgeli bir rozet içine koyar (logo beyaz zemine göre tasarlanmış)."""
    lg = logo.convert("RGBA")
    lg = lg.resize((en - 80, int(lg.height * (en - 80) / lg.width)), Image.LANCZOS)
    boy = lg.height + 60
    g = 24
    im = Image.new("RGBA", (en + 2 * g, boy + 2 * g), (0, 0, 0, 0))
    gol = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gol).rounded_rectangle([g, g + 10, g + en, g + boy + 10], 36, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, gol.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).rounded_rectangle([g, g, g + en, g + boy], 36, fill=(255, 255, 255, 255))
    im.alpha_composite(lg, (g + 40, g + 30))
    return np.array(im)


def sahne_hazirla(s: Sahne) -> Sahne:
    if s.tur == "final":
        s.zemin = _zemin_marka()
        s.kart = _kart(s.foto, 900, 900)
        s.yazilar = []
        if s.logo is not None:
            s.yazilar.append(Yazi(_logo_rozeti(s.logo), (W // 2, 250), 0.05))
        else:
            s.yazilar.append(Yazi(yazi_resmi(s.marka_ad, 76, renk=SARI), (W // 2, 250), 0.05))
        ad = _blok(s.baslik, 58, 1470, 0.45)
        s.yazilar += ad
        s.yazilar.append(Yazi(yazi_resmi(s.alt or "ambalajshop.ro", 60, renk=LACIVERT, kutu=SARI + (255,)),
                              (W // 2, 1470 + len(ad) * 75 + 85), 0.7))
        if s.altyazi:  # logo ile ürün kartı arasındaki boşluk; kart küçülür ki çakışma olmasın
            logo_alt = 250 + s.yazilar[0].dizi.shape[0] // 2
            alt_y = logo_alt + 50
            s.yazilar += _altyazi(s.altyazi, alt_y, kucuk=True)
            s.kart = _kart(s.foto, 680, 680)
        return s
    if s.tur == "tam":
        s.zemin = _zemin_tam(s.foto)
        if s.vurgu or s.baslik.endswith("?"):  # kanca: üstte dev, kelime kelime
            s.yazilar = _satirlar_kelime_kelime(s.baslik, 92, W - 140, 370, 0.02, 0.09, s.vurgu)
        elif s.baslik:
            s.yazilar = _blok(s.baslik, 68, 230, 0.10, kutu=(16, 28, 48, 190))   # koyu şerit: her zemin üstünde okunur
        alt_son = 0
        if s.alt and s.altyazi:  # altyazı ürün adını zaten söylüyorsa aynı ad iki kez yazılmasın (kontrol ajanı 26.12)
            kel = [w.strip(",.;:!?()").lower() for w in s.alt.split() if len(w.strip(",.;:!?()")) > 2]
            alty = s.altyazi.lower()
            if kel and sum(w in alty for w in kel) / len(kel) >= 0.6:
                s.alt = ""
        if s.alt:
            kutu = SARI + (255,) if "." in s.alt and " " not in s.alt else (16, 28, 48, 200)
            ab = _blok(s.alt, 52, 1150 if s.altyazi else 1420, 0.35,
                       renk=LACIVERT if kutu[:3] == SARI else BEYAZ, kutu=kutu, genislik=28)
            s.yazilar += ab
            alt_son = max(y.merkez[1] + y.dizi.shape[0] // 2 for y in ab) if ab else 0
        if s.altyazi:  # alt yazı bloğunun ALTINDA, Shorts arayüzünün üstünde; asla üst üste binmez
            s.yazilar += _altyazi(s.altyazi, max(1400, alt_son + 60))
        s.yazilar.append(Yazi(yazi_resmi(s.marka_ad, 34, renk=SARI, golge=True), (W // 2, 120), 0.0))
        return s
    if s.tur in ("kanca", "cagri"):
        s.zemin = _zemin_foto(s.foto) if s.foto is not None else _zemin_marka()
        s.yazilar = _satirlar_kelime_kelime(s.baslik, 96, W - 150, H // 2 - 140, 0.08, 0.11, s.vurgu)
        if s.alt:
            s.yazilar.append(Yazi(yazi_resmi(s.alt, 54, renk=LACIVERT, kutu=SARI + (255,)),
                                  (W // 2, H // 2 + 260), 0.08 + 0.11 * len(s.baslik.split()) + 0.1))
    else:
        s.zemin = _zemin_marka()
        s.kart = _kart(s.foto)
        s.yazilar = _satirlar_kelime_kelime(s.baslik, 70, W - 160, 300, 0.12, 0.07, s.vurgu)
        if s.alt:
            for i, satir in enumerate(textwrap.wrap(s.alt, 30)[:3]):
                s.yazilar.append(Yazi(yazi_resmi(satir, 50), (W // 2, 1480 + i * 66), 0.55 + i * 0.06))
    s.yazilar.append(Yazi(yazi_resmi(s.marka_ad, 34, renk=SARI, golge=False), (W // 2, 120), 0.0))
    return s  # noqa


# ───────────────────────── kare çizimi ─────────────────────────
def _ease_back(p: float) -> float:
    p = min(max(p, 0.0), 1.0)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def _yapistir(kare: np.ndarray, rgba: np.ndarray, cx: float, cy: float, olcek: float, alfa: float) -> None:
    if alfa <= 0.01 or olcek <= 0.02:
        return
    if abs(olcek - 1) > 0.005:
        rgba = cv2.resize(rgba, None, fx=olcek, fy=olcek,
                          interpolation=cv2.INTER_LINEAR if olcek > 1 else cv2.INTER_AREA)
    h, w = rgba.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    ax0, ay0, ax1, ay1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if ax0 >= ax1 or ay0 >= ay1:
        return
    parca = rgba[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
    a = (parca[..., 3:4].astype(np.float32) / 255.0) * alfa
    hedef = kare[ay0:ay1, ax0:ax1].astype(np.float32)
    kare[ay0:ay1, ax0:ax1] = (hedef * (1 - a) + parca[..., :3].astype(np.float32) * a).astype(np.uint8)


def kare_ciz(s: Sahne, t: float, t_toplam: float, toplam: float) -> np.ndarray:
    klip = _klip_karesi(s)
    if s.tur == "tam" and s.canli is not None:
        kare = s.canli.kare(t, s.sure)
    elif s.tur == "tam":
        H2, W2 = s.zemin.shape[:2]
        z = 1.0 + 0.10 * min(t / max(s.sure, 0.1), 1.0)          # yavaş yakınlaşma
        cw, ch = int(W2 / z), int(H2 / z)
        x0, y0 = (W2 - cw) // 2, int((H2 - ch) * 0.45)
        kare = cv2.resize(s.zemin[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
    elif klip is not None:
        kare = klip.copy()
    else:
        kaydir = int(120 + 120 * math.sin(t_toplam * 0.6))
        kare = s.zemin[kaydir:kaydir + H].copy()
    if s.kart is not None:
        giris = _ease_back(t / 0.42)
        olcek = (0.78 + 0.22 * giris) * (1 + 0.025 * t)
        kart_y = (1010 if s.altyazi else 930) if s.tur == "final" else 960
        _yapistir(kare, s.kart, W / 2, kart_y + (1 - min(t / 0.42, 1)) * 120, olcek, min(1.0, t / 0.15))
    for y in s.yazilar:
        dt = t - y.baslangic
        if dt <= 0:
            continue
        _yapistir(kare, y.dizi, y.merkez[0], y.merkez[1] + (1 - min(dt / 0.22, 1)) * 24,
                  0.55 + 0.45 * _ease_back(dt / 0.26), min(1.0, dt / 0.1))
    surekli = getattr(s.canli, "surekli", False)  # tek parça video zemin (Veo): sahne geçişinde kaydırma yok
    if t < 0.18 and t_toplam - t > 0.05 and not surekli:  # whip (ilk sahnede yok: ilk kare = net kapak görseli)
        p = t / 0.18
        k = int(70 * (1 - p)) * 2 + 1
        if k > 1:
            kare = cv2.blur(kare, (k, 1))
        kare = np.roll(kare, int(W * 0.18 * (1 - p) ** 2), axis=1)
    cv2.rectangle(kare, (0, H - 16), (int(W * t_toplam / toplam), H), SARI, -1)
    return kare


# ───────────────────────── ses ─────────────────────────
def _lp(x: np.ndarray, kesim: float) -> np.ndarray:
    """Tek kutuplu alçak geçiren filtre (vektörel, scipy gerekmez)."""
    from scipy.signal import lfilter
    a = math.exp(-2 * math.pi * kesim / SR)
    return lfilter([1 - a], [1, -a], x)


def _hp(x: np.ndarray, kesim: float) -> np.ndarray:
    return x - _lp(x, kesim)


def _nota(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def muzik(sure: float, rnd: random.Random) -> np.ndarray:
    n = int(sure * SR)
    t = np.arange(n) / SR
    bpm = rnd.choice([112, 116, 120, 124])
    vurus = 60 / bpm
    trans = rnd.choice([-3, -2, 0, 2, 3])
    ilerlemeler = [
        [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]],   # Am F C G
        [[53, 57, 60], [55, 60, 64], [57, 60, 64], [55, 59, 62]],   # F C Am G
        [[57, 60, 64], [55, 59, 62], [53, 57, 60], [55, 60, 64]],   # Am G F C
    ]
    akor = [[m + trans for m in a] for a in rnd.choice(ilerlemeler)]
    pompa = 1 - 0.65 * np.exp(-(t % vurus) / 0.11)          # sidechain hissi
    out = np.zeros(n)

    # pad (detune testere, alçak geçiren)
    pad = np.zeros(n)
    for i, a in enumerate(akor * 4):
        b0 = i * 4 * vurus
        if b0 >= sure:
            break
        m = (t >= b0) & (t < b0 + 4 * vurus)
        tt = t[m] - b0
        env = np.minimum(1, tt / 0.04) * np.minimum(1, (4 * vurus - tt) / 0.08)
        for nota in a:
            for det in (-0.08, 0.08):
                f = _nota(nota + 12 + det)
                pad[m] += (2 * ((tt * f) % 1) - 1) * env
    out += _lp(pad, 1800) * 0.05 * pompa

    # bas (8'lik, kök nota)
    bas = np.zeros(n)
    for i in range(int(sure / (vurus / 2)) + 1):
        b0 = i * vurus / 2
        a = akor[int(b0 / (4 * vurus)) % 4]
        m = (t >= b0) & (t < b0 + vurus / 2)
        tt = t[m] - b0
        f = _nota(a[0] - 12)
        bas[m] += np.tanh(2.5 * np.sin(2 * np.pi * f * tt)) * np.exp(-tt / 0.16)
    out += _lp(bas, 900) * 0.22 * pompa

    # pluck arpej (16'lık) + yankı
    pl = np.zeros(n)
    desen = [rnd.random() < 0.55 for _ in range(16)]
    for i in range(int(sure / (vurus / 4)) + 1):
        if not desen[i % 16]:
            continue
        b0 = i * vurus / 4
        a = akor[int(b0 / (4 * vurus)) % 4]
        f = _nota(a[(i * 2) % 3] + 24)
        m = (t >= b0) & (t < b0 + 0.35)
        tt = t[m] - b0
        pl[m] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / 0.09)
    gecikme = int(vurus * 0.75 * SR)
    pl[gecikme:] += 0.35 * pl[:-gecikme].copy()
    out += pl * 0.06

    # davul: kick (her vuruş), clap (2 ve 4), hihat (8'lik ara)
    gurultu = np.random.default_rng(rnd.randint(0, 9999)).standard_normal(n)
    for i in range(int(sure / vurus) + 1):
        b0 = i * vurus
        m = (t >= b0) & (t < b0 + 0.4)
        tt = t[m] - b0
        faz = 2 * np.pi * (45 * tt + 80 * 0.03 * (1 - np.exp(-tt / 0.03)))
        out[m] += np.sin(faz) * np.exp(-tt / 0.22) * 0.55
        if i % 2 == 1:
            m2 = (t >= b0) & (t < b0 + 0.25)
            tt2 = t[m2] - b0
            out[m2] += _hp(_lp(gurultu[m2], 3000), 900) * np.exp(-tt2 / 0.07) * 0.32
        hb = b0 + vurus / 2
        m3 = (t >= hb) & (t < hb + 0.08)
        out[m3] += _hp(gurultu[m3], 7000) * np.exp(-(t[m3] - hb) / 0.02) * 0.18
    # açılış darbesi (ilk saniye dikkat çeker)
    m = t < 1.2
    out[m] += np.sin(2 * np.pi * 50 * t[m]) * np.exp(-t[m] / 0.35) * 0.5 + _lp(gurultu[m], 2500) * np.exp(-t[m] / 0.25) * 0.15
    # bitiş: son 0.6 sn yumuşak kısma
    out *= np.clip((sure - t) / 0.6, 0, 1)
    return out


def efektler(sure: float, gecisler: list[float], poplar: list[float]) -> np.ndarray:
    n = int(sure * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(7)
    for g in gecisler:  # whoosh
        bas, uz = g - 0.16, 0.38
        i0, i1 = max(0, int(bas * SR)), min(n, int((bas + uz) * SR))
        if i1 <= i0:
            continue
        tt = np.linspace(0, 1, i1 - i0)
        z = rng.standard_normal(i1 - i0)
        parcalar = np.array_split(np.arange(i1 - i0), 8)   # kesim frekansı yükselen süpürme
        z = np.concatenate([_lp(z[ix], 1200 + 5000 * (j / 7)) for j, ix in enumerate(parcalar)])
        z = _hp(z, 300)
        out[i0:i1] += z * np.sin(np.pi * tt) ** 2 * 0.35
    for p in poplar:  # pop
        i0 = int(p * SR)
        i1 = min(n, i0 + int(0.07 * SR))
        if i0 >= n:
            continue
        tt = np.arange(i1 - i0) / SR
        out[i0:i1] += np.sin(2 * np.pi * (650 * tt + 4000 * tt ** 2)) * np.exp(-tt / 0.018) * 0.22
    return out


def _wav_yaz(yol: Path, x: np.ndarray) -> None:
    x = np.tanh(x * 1.2)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    with wave.open(str(yol), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


# ───────────────────────── ana fonksiyon ─────────────────────────
def video_uret(sahneler: list[Sahne], cikti: Path, tohum: str = "") -> None:
    rnd = random.Random(tohum)
    sahneler = [sahne_hazirla(s) for s in sahneler]
    baslar, t = [], 0.0
    for s in sahneler:
        baslar.append(t)
        t += s.sure
    toplam = t
    kare_sayisi = int(round(toplam * FPS))

    gecisler = baslar[1:]
    poplar = sorted({round(b + y.baslangic, 2) for b, s in zip(baslar, sahneler)
                     for y in s.yazilar if y.baslangic > 0})
    n = int(toplam * SR)
    ses = np.zeros(n)
    for b, s in zip(baslar, sahneler):
        if s.ses is not None and len(s.ses):
            i0 = int((b + (0.05 if b == 0 else 0.18)) * SR)
            parca = s.ses[: max(0, n - i0)]
            ses[i0:i0 + len(parca)] += parca
    # müzik, ses varken kısılır (ducking)
    zarf = np.convolve(np.abs(ses), np.ones(2205) / 2205, mode="same")
    zarf = np.clip(zarf / (zarf.max() + 1e-9) * 3, 0, 1)
    muzik_kazanc = (0.75 if not np.any(ses) else 0.42) - 0.22 * zarf
    toplam_ses = muzik(toplam, rnd) * muzik_kazanc + efektler(toplam, gecisler, poplar) * 0.8 + ses * 1.15
    wav = cikti.with_suffix(".wav")
    _wav_yaz(wav, toplam_ses)

    komut = ["ffmpeg", "-y", "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-i", str(wav),
             "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "1500k", "-bufsize", "3000k",
             "-pix_fmt", "yuv420p",  # dosya < 3,8 MB kalsın (tarayıcıdan yükleme sınırı)
             "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(cikti)]
    p = subprocess.Popen(komut, stdin=subprocess.PIPE)
    i = 0
    for k in range(kare_sayisi):
        tt = k / FPS
        while i + 1 < len(sahneler) and tt >= baslar[i + 1]:
            i += 1
        p.stdin.write(kare_ciz(sahneler[i], tt - baslar[i], tt, toplam).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg video üretemedi")
    wav.unlink(missing_ok=True)
