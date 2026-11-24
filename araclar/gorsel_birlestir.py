"""Gerçek ürün fotoğrafını yapay zekânın hazırladığı reklam tasarımına yerleştirir.

Patron kuralı: "ürün resimleri ile oynama" + "ürünler hakkında sıfır yanlış".
Yapay zekâ ürünü yeniden çizince etiket/baskı bozuluyor (23-24 Kasım 2026: CS28 etiketi, patates kutusu baskısı).
Çözüm: ChatGPT tasarımı ORTASI BOŞ çizer (çerçeve, logo, başlık, fiyat rozeti, uygulama fotoğrafı, ikonlar,
buton); ürünün sitedeki GERÇEK fotoğrafı arka planı temizlenip bu boşluğa yerleştirilir. Ürün pikseli pikseline aynı.
"""
from __future__ import annotations

import io
from collections import deque

from PIL import Image, ImageFilter

# Ürün yerleştirme alanı (görsel genişlik/yükseklik oranı olarak). İstemdeki YERLESIM_EKI ile aynı olmalı.
KAHRAMAN_KUTU = (0.05, 0.25, 0.64, 0.74)  # sol, üst, sağ, alt

YERLESIM_EKI = """
STRICT LAYOUT (very important): Keep the HERO ZONE completely EMPTY — the area from 5% to 64% of the width and
from 25% to 74% of the height must contain ONLY the plain background surface (table/counter/marble, softly lit),
with NO product, NO object, NO text, NO icon, NO badge inside it. The real product photo will be placed there later.
Do NOT draw the product anywhere except, small, inside the corner application inset photo.
Put the title and logo above the hero zone (top 0-24%), the price badge and the rounded-square application inset
photo in the right column (66-96% of the width, between 25% and 74% of the height), the benefit icons row and the
button below the hero zone (75-97% of the height). Thin brand-colored frame around the whole image."""


_OTURUM = None


def _yukle(veri: bytes) -> Image.Image:
    return Image.open(io.BytesIO(veri))


def arka_plan_kaldir(veri: bytes) -> Image.Image:
    """Ürün fotoğrafının arka planını kaldırır → RGBA. Önce rembg (yapay zekâ maskesi), olmazsa beyaz zemin taşması."""
    try:
        from rembg import new_session, remove  # type: ignore
        global _OTURUM
        if _OTURUM is None:
            _OTURUM = new_session("isnet-general-use")  # ~170 MB, ürün fotoğraflarında iyi
        im = _yukle(remove(veri, session=_OTURUM)).convert("RGBA")
        if im.getbbox() and _dolu_oran(im) > 0.03:
            return _kirp(im)
    except Exception:  # noqa: BLE001
        pass
    return _kirp(_beyaz_zemin_kaldir(_yukle(veri).convert("RGB")))


def _dolu_oran(im: Image.Image) -> float:
    a = im.getchannel("A")
    return sum(1 for p in a.getdata() if p > 128) / (im.width * im.height)


def _beyaz_zemin_kaldir(im: Image.Image, esik: int = 28) -> Image.Image:
    """Kenarlardan başlayıp beyaza yakın pikselleri boyar (ürünün içindeki beyazlara dokunmaz)."""
    w, h = im.size
    px = im.load()
    maske = Image.new("L", (w, h), 255)
    mp = maske.load()
    gorulen = bytearray(w * h)
    q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])

    def beyaz(c):
        return 255 - min(c) <= esik and max(c) - min(c) <= 18

    while q:
        x, y = q.popleft()
        i = y * w + x
        if gorulen[i]:
            continue
        gorulen[i] = 1
        if not beyaz(px[x, y]):
            continue
        mp[x, y] = 0
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not gorulen[ny * w + nx]:
                q.append((nx, ny))
    maske = maske.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGBA")
    out.putalpha(maske)
    return out


def _kirp(im: Image.Image) -> Image.Image:
    a = im.getchannel("A").point(lambda p: 255 if p > 20 else 0)
    kutu = a.getbbox()
    return im.crop(kutu) if kutu else im


def kahraman_temizle(zemin: Image.Image, kutu_px: tuple[int, int, int, int]) -> Image.Image:
    """Alanın kenar renklerinden yumuşak bir zemin üretip içini kaplar (Coons dolgu + yumuşak geçiş).
    ChatGPT boş bırakılması gereken alana ürün çizdiyse, gerçek ürün yapıştırılmadan önce o çizim silinir
    (24 Kasım: Ferroshop racord görselinde 2 yerine 4 hortum görünmüştü)."""
    import numpy as np
    x0, y0, x1, y1 = kutu_px
    a = np.asarray(zemin.convert("RGB"), dtype=np.float32)
    w, h = x1 - x0, y1 - y0
    if w < 8 or h < 8:
        return zemin
    p = max(2, min(w, h) // 60)  # kenardan biraz içeri: çerçeve çizgisini değil zemini örnekle

    def yumusat(seri):  # kenar boyunca gürültüyü/yazıyı bastır
        k = max(3, len(seri) // 12)
        cek = np.ones(k) / k
        return np.stack([np.convolve(np.pad(seri[:, c], (k, k), mode="edge"), cek, mode="same")[k:-k]
                         for c in range(3)], axis=1)

    ust = yumusat(np.median(a[y0:y0 + p, x0:x1], axis=0))
    alt = yumusat(np.median(a[y1 - p:y1, x0:x1], axis=0))
    sol = yumusat(np.median(a[y0:y1, x0:x0 + p], axis=1))
    sag = yumusat(np.median(a[y0:y1, x1 - p:x1], axis=1))
    u = np.linspace(0, 1, w)[None, :, None]
    v = np.linspace(0, 1, h)[:, None, None]
    c00, c10, c01, c11 = ust[0], ust[-1], alt[0], alt[-1]
    dolgu = ((1 - v) * ust[None] + v * alt[None] + (1 - u) * sol[:, None] + u * sag[:, None]
             - ((1 - u) * (1 - v) * c00 + u * (1 - v) * c10 + (1 - u) * v * c01 + u * v * c11))
    dolgu = np.clip(dolgu, 0, 255).astype(np.uint8)
    yama = Image.fromarray(dolgu, "RGB").convert("RGBA")
    # hafif doku: tamamen düz görünmesin
    yama = yama.filter(ImageFilter.GaussianBlur(1))
    maske = Image.new("L", (w, h), 0)
    from PIL import ImageDraw
    pay = max(4, min(w, h) // 25)
    ImageDraw.Draw(maske).rectangle((pay, pay, w - pay, h - pay), fill=255)
    maske = maske.filter(ImageFilter.GaussianBlur(pay / 1.5))
    out = zemin.copy()
    out.paste(yama, (x0, y0), maske)
    return out


def birlestir(tasarim: bytes, urun_foto: bytes, kutu=KAHRAMAN_KUTU) -> bytes:
    """Tasarımın kahraman alanına gerçek ürünü (gölgesiyle) yerleştirir, PNG döner."""
    zemin = _yukle(tasarim).convert("RGBA")
    W, H = zemin.size
    kutu_px = (int(kutu[0] * W), int(kutu[1] * H), int(kutu[2] * W), int(kutu[3] * H))
    # Her zaman temizle: ChatGPT "boş bırak" talimatına her seferinde uymuyor; ölçüyle tahmin etmek güvenilir değil.
    zemin = kahraman_temizle(zemin, kutu_px)
    urun = arka_plan_kaldir(urun_foto)
    x0, y0, x1, y1 = int(kutu[0] * W), int(kutu[1] * H), int(kutu[2] * W), int(kutu[3] * H)
    kw, kh = int((x1 - x0) * 0.92), int((y1 - y0) * 0.94)
    olcek = min(kw / urun.width, kh / urun.height)
    urun = urun.resize((max(1, int(urun.width * olcek)), max(1, int(urun.height * olcek))), Image.LANCZOS)
    px = x0 + ((x1 - x0) - urun.width) // 2
    py = y1 - int((y1 - y0) * 0.03) - urun.height  # zemine otursun

    # yumuşak gölge: ürünün alt kısmında yatay elips
    golge = Image.new("RGBA", zemin.size, (0, 0, 0, 0))
    from PIL import ImageDraw
    gw, gh = int(urun.width * 0.9), max(8, int(urun.height * 0.06))
    ImageDraw.Draw(golge).ellipse((px + (urun.width - gw) // 2, py + urun.height - gh // 2,
                                   px + (urun.width + gw) // 2, py + urun.height + gh // 2), fill=(0, 0, 0, 110))
    golge = golge.filter(ImageFilter.GaussianBlur(max(4, gh // 2)))
    zemin = Image.alpha_composite(zemin, golge)
    zemin.alpha_composite(urun, (px, py))
    b = io.BytesIO()
    zemin.convert("RGB").save(b, "PNG")
    return b.getvalue()
