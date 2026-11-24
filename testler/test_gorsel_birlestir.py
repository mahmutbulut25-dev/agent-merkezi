"""Gerçek ürün fotoğrafı tasarımın boş alanına yerleşir (yapay zekâ ürünü çizmez)."""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

from PIL import Image, ImageDraw  # noqa: E402

import gorsel_birlestir as gb  # noqa: E402


def _png(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def test_beyaz_zeminli_urun_kesilip_ortaya_yerlesir(monkeypatch):
    # rembg yokmuş gibi: beyaz zemin yöntemi
    monkeypatch.setitem(sys.modules, "rembg", None)
    tasarim = Image.new("RGB", (1000, 1250), (20, 40, 120))
    urun = Image.new("RGB", (400, 400), (255, 255, 255))
    ImageDraw.Draw(urun).rectangle((150, 50, 250, 350), fill=(200, 20, 20))
    sonuc = Image.open(io.BytesIO(gb.birlestir(_png(tasarim), _png(urun)))).convert("RGB")
    assert sonuc.size == (1000, 1250)
    # kahraman alanın ortasında ürünün kırmızısı var
    x = int((gb.KAHRAMAN_KUTU[0] + gb.KAHRAMAN_KUTU[2]) / 2 * 1000)
    y = int((gb.KAHRAMAN_KUTU[1] + gb.KAHRAMAN_KUTU[3]) / 2 * 1250)
    r, g, b = sonuc.getpixel((x, y))
    assert r > 150 and g < 80
    # ürünün beyaz zemini tasarıma taşınmamış (köşe hâlâ lacivert)
    assert sonuc.getpixel((int(gb.KAHRAMAN_KUTU[0] * 1000) + 5, int(gb.KAHRAMAN_KUTU[1] * 1250) + 5)) == (20, 40, 120)
    # sağ sütun ve üst alan değişmemiş
    assert sonuc.getpixel((900, 600)) == (20, 40, 120) and sonuc.getpixel((500, 50)) == (20, 40, 120)


def test_yerlesim_eki_bos_alani_tarif_eder():
    assert "EMPTY" in gb.YERLESIM_EKI and "5% to 64%" in gb.YERLESIM_EKI and "25% to 74%" in gb.YERLESIM_EKI


def test_kahraman_alanina_cizilen_urun_silinir():
    """ChatGPT boş alana ürün çizerse gerçek ürün yapıştırılmadan önce silinir (24.11: 4 hortum)."""
    import io
    from PIL import Image, ImageDraw
    import gorsel_birlestir as gb
    W, H = 600, 750
    zemin = Image.new("RGB", (W, H), (230, 225, 215))
    x0, y0, x1, y1 = int(0.05 * W), int(0.25 * H), int(0.64 * W), int(0.74 * H)
    ImageDraw.Draw(zemin).rectangle((x0 + 60, y0 + 60, x1 - 60, y1 - 60), fill=(20, 20, 200))  # sahte çizim
    temiz = gb.kahraman_temizle(zemin.convert("RGBA"), (x0, y0, x1, y1)).convert("RGB")
    r, g, b = temiz.getpixel(((x0 + x1) // 2, (y0 + y1) // 2))
    assert b < 240 and abs(r - 230) < 12 and abs(g - 225) < 12  # mavi gitti, zemin rengi geldi
    assert temiz.getpixel((W - 5, 5)) == (230, 225, 215)  # alan dışı değişmedi
