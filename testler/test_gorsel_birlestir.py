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
