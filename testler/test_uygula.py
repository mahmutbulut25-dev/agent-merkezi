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
    ("metin", "x" * 2201), ("foto_url", "http://guvensiz.ro/a.jpg"), ("metin", "#a " * 6),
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
    monkeypatch.delenv("META_TOKEN", raising=False)
    with pytest.raises(meta.MetaHatasi, match="META_TOKEN"):
        meta.paylas("ambalajshop", ["facebook"], "x", "https://a.ro/a.jpg")


def test_meta_yoksa_egitim_modu(monkeypatch):
    monkeypatch.delenv("META_HESAPLAR", raising=False)
    assert "Eğitim modu" in uygula.uygula(GECERLI)


def test_meta_sayfa_kesfi(monkeypatch):
    import meta

    class C:
        def json(self):
            return {"data": [
                {"id": "1", "name": "Ambalaj Shop", "username": "ambalajshop.ro", "access_token": "p1",
                 "instagram_business_account": {"id": "ig1", "username": "ambalajshop.ro"}},
                {"id": "2", "name": "FerroShop.ro", "access_token": "p2"},
                {"id": "3", "name": "Başka sayfa", "access_token": "p3"}]}
        status_code = 200
    monkeypatch.setattr(meta.requests, "get", lambda *a, **k: C())
    h = meta.kesfet("t", ["ambalajshop", "emmar", "ferroshop"])
    assert h["ambalajshop"] == {"token": "p1", "fb_sayfa_id": "1", "ig_hesap_id": "ig1", "sayfa_adi": "Ambalaj Shop"}
    assert h["ferroshop"]["fb_sayfa_id"] == "2" and h["ferroshop"]["ig_hesap_id"] == ""
    assert "emmar" not in h
