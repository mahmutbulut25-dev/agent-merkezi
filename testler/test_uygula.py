import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

import meta  # noqa: E402
import uygula  # noqa: E402

GECERLI = {
    "tur": "meta_paylas", "marka": "ambalajshop", "platformlar": ["facebook"],
    "metin": "Cutii pizza 32x32, de la 1,20 lei. #ambalaje", "foto_url": "https://ambalajshop.ro/a.jpg",
}


def test_gecerli_eylem():
    assert uygula.dogrula(GECERLI) == []


def test_bilinmeyen_tur_reddedilir():
    assert "izin verilmeyen" in uygula.dogrula({"tur": "reklam_butcesi_artir"})[0]


@pytest.mark.parametrize("alan,deger", [
    ("marka", "bilinmeyen"), ("platformlar", ["tiktok"]), ("metin", ""),
    ("metin", "x" * 2201), ("foto_url", "http://guvensiz.ro/a.jpg"), ("metin", "#a " * 31),
])
def test_kural_disi_alanlar(alan, deger):
    e = dict(GECERLI, **{alan: deger})
    assert uygula.dogrula(e), (alan, deger)


def test_bilgi_eylemi_disariya_dokunmaz():
    assert "Kayıt" in uygula.uygula({"tur": "bilgi"})
    assert "Kayıt" in uygula.uygula(None)


def test_kurala_uymayan_eylem_uygulanmaz():
    with pytest.raises(ValueError):
        uygula.uygula(dict(GECERLI, foto_url="javascript:alert(1)"))


def test_onaylanan_metin_degistirilmeden_gider(monkeypatch):
    gelen = {}

    def sahte_paylas(marka, platformlar, metin, foto_url):
        gelen.update(marka=marka, metin=metin, foto=foto_url)
        return ["Facebook ✓"]

    monkeypatch.setattr(meta, "paylas", sahte_paylas)
    monkeypatch.setenv("META_HESAPLAR", '{"ambalajshop": {}}')
    uygula.uygula(GECERLI)
    assert gelen["metin"] == GECERLI["metin"] and gelen["foto"] == GECERLI["foto_url"]


def test_meta_hesap_yoksa_anlasilir_hata(monkeypatch):
    monkeypatch.delenv("META_HESAPLAR", raising=False)
    with pytest.raises(meta.MetaHatasi, match="META_HESAPLAR"):
        meta.paylas("ambalajshop", ["facebook"], "x", "https://a.ro/a.jpg")


def test_meta_yoksa_egitim_modu(monkeypatch):
    monkeypatch.delenv("META_HESAPLAR", raising=False)
    assert "Eğitim modu" in uygula.uygula(GECERLI)
