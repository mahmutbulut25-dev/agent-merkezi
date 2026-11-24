"""SEO araçları: ağ olmadan (sahte öneri servisi) anahtar kelime ve ürün denetimi."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

import seo_anahtar as sa  # noqa: E402
import seo_denetim as sd  # noqa: E402


def test_niyet_ve_urun_eslesmesi():
    assert "satin_alma" in sa.niyet_bul("cutii pizza pret")
    assert "bilgi" in sa.niyet_bul("cum alegi cutii pizza")
    assert "yerel" in sa.niyet_bul("ambalaje bucuresti")
    basliklar = [set(["cutii", "pizza", "personalizate"]), set(["pahar", "carton"])]
    assert sa.urunumuz_var_mi("cutii pizza 32x32", basliklar)
    assert not sa.urunumuz_var_mi("sacosa iuta", basliklar)


def test_romence_tekil_cogul_eslesmesi():
    """İlk canlı çalışmada bulunan hata: dibluri/diblu, lumanari/lumanare, cifre/cifra eşleşmiyordu."""
    urunler = [
        sa.anlamli_kelimeler("Diblu 6x40 din polipropilena cu surub KRX Dibluri"),
        sa.anlamli_kelimeler("Lumânare cifra 0 tort, 12 buc Lumânări cu cifre"),
        sa.anlamli_kelimeler("Surub autoforant tabla 4,8x20 rosu"),
        sa.anlamli_kelimeler("Pahare din carton 8 oz alb 50 buc"),
    ]
    assert sa.eslesme("pret dibluri 6x40", urunler) == "tam"
    assert sa.eslesme("lumanari cifre pret", urunler) == "tam"
    assert sa.eslesme("pret suruburi autoforante tabla", urunler) == "tam"
    assert sa.eslesme("pahare carton personalizate bucuresti", urunler) == "kismi"
    assert sa.eslesme("dibluri polistiren", urunler) == "kismi"
    assert sa.eslesme("sacose iuta", urunler) == "yok"
    # benzer başlayan ama farklı kelimeler eşleşmez
    assert not sa.ayni_kok("carton", "cartofi")
    assert sa.ayni_kok("pahar", "pahare")


def test_urun_denetimi():
    k = {
        "https://a.ro/1": {"baslik": "CUTII CARTOFI PRAJITI STREET FOOD", "aciklama": "scurt", "marka_adi": "",
                           "ozellikler": {}, "ek_fotolar": []},
        "https://a.ro/2": {"baslik": "Cutii pizza personalizate cu logoul dumneavoastră 32×32 cm",
                           "aciklama": "x" * 200, "marka_adi": "AmbalajShop", "ozellikler": {"gtin": "594"},
                           "ek_fotolar": ["f"]},
    }
    d = sd.urun_denetimi(k)
    assert d["ozet"]["baslik_buyuk_harf"]["adet"] == 1
    assert d["ozet"]["aciklama_yok_veya_kisa"]["adet"] == 1
    assert d["ozet"]["gtin_yok"]["adet"] == 1
    assert d["ozet"]["romence_harf_eksik"]["adet"] == 1


def test_anahtar_kelime_veritabani(monkeypatch, tmp_path):
    monkeypatch.setattr(sa.o, "VERI", tmp_path / "veri")
    monkeypatch.setattr(sa.o, "HAFIZA", tmp_path / "hafiza")
    (tmp_path / "veri").mkdir()
    monkeypatch.setattr(sa.o, "markalar_yukle", lambda: {"ambalajshop": {"aktif": True, "seo_tohumlar": ["cutii pizza"]}})
    monkeypatch.setattr(sa, "oneriler", lambda q, s: [q + " 32", "cutii pizza pret"])
    monkeypatch.setattr(sa.time, "sleep", lambda s: None)
    monkeypatch.setattr(sys, "argv", ["x", "--istek", "3"])
    assert sa.main() == 0
    out = json.loads((tmp_path / "veri" / "seo-anahtar-ambalajshop.json").read_text())
    assert out["yeni_kelime"] >= 2 and out["toplam_veritabani"] >= 2
    db = json.loads((tmp_path / "hafiza" / "seo-analist" / "anahtar-kelimeler" / "ambalajshop.json").read_text())
    assert "cutii pizza pret" in db
    # ikinci gün: aynı kelimeler yeni sayılmaz, görülme artar
    assert sa.main() == 0
    out2 = json.loads((tmp_path / "veri" / "seo-anahtar-ambalajshop.json").read_text())
    assert out2["yeni_kelime"] == 0
