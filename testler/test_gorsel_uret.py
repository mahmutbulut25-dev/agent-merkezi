"""Görsel Üretici: OpenAI ve Claude sahte; akış, deneme sayısı ve günlük sınır test edilir (gerçek harcama yok)."""
import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

import gorsel_uret as gu  # noqa: E402


def _png():
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (20, 30), (200, 10, 10)).save(b, "PNG")
    return b.getvalue()


class SahteKapi:
    def __init__(self):
        self.yuklenen = []

    def gorsel_yukle(self, jpeg):
        assert jpeg[:2] == b"\xff\xd8"
        self.yuklenen.append(jpeg)
        return "https://kapi.dev/gorsel/" + "a" * 32 + ".jpg"


@pytest.fixture
def ortam(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setattr(gu, "SAYAC", tmp_path / "sayac.json")
    monkeypatch.setattr(gu.o, "CALISMA", tmp_path)
    monkeypatch.setattr(gu, "foto_indir", lambda url: _png())
    monkeypatch.setitem(sys.modules, "rembg", None)  # testte model indirilmesin
    return tmp_path


TASLAK = {"gorsel_istemi": "Create a post in the style of image 1 with the product of image 2."}
EYLEM = {"tur": "meta_paylas", "foto_url": "https://ambalajshop.ro/storage/a.webp", "gorsel_yazilari": ["Comandă Acum"]}


def test_hesap_bagli_degil_ve_anahtar_yoksa_uretim_yok(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    class K(SahteKapi):
        def codex_auth_getir(self):
            return ""
    s = gu.hazirla(TASLAK, dict(EYLEM), K())
    assert "chatgpt_bagla" in s["atlandi"]


def test_hesap_bagliysa_ucretli_api_degil_hesap_kullanilir(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    class K(SahteKapi):
        def codex_auth_getir(self):
            return "sifreli"
    isim, _ = gu.yol_sec(K())
    assert isim == "chatgpt-hesabi"


def test_ilk_denemede_gecer(ortam):
    k = SahteKapi()
    s = gu.hazirla(TASLAK, dict(EYLEM), k, uret=lambda istem, g: _png(),
                   denetci=lambda *a: {"gecti": True, "sorunlar": [], "duzeltme_istemi": ""})
    assert s["gecti"] and s["deneme"] == 1 and s["url"].endswith(".jpg") and len(k.yuklenen) == 1


def test_denetimden_gecmezse_duzeltmeyle_bir_kez_daha(ortam):
    istemler = []
    sonuclar = iter([{"gecti": False, "sorunlar": ["600 rakamı bozuk"], "duzeltme_istemi": "Fix the price digits."},
                     {"gecti": True, "sorunlar": [], "duzeltme_istemi": ""}])
    s = gu.hazirla(TASLAK, dict(EYLEM), SahteKapi(), uret=lambda istem, g: istemler.append(istem) or _png(),
                   denetci=lambda *a: next(sonuclar))
    assert s["gecti"] and s["deneme"] == 2 and "Fix the price digits." in istemler[1]


def test_iki_denemede_de_gecmezse_uyariyla_gelir(ortam):
    s = gu.hazirla(TASLAK, dict(EYLEM), SahteKapi(), uret=lambda istem, g: _png(),
                   denetci=lambda *a: {"gecti": False, "sorunlar": ["baskı değişmiş"], "duzeltme_istemi": "x"})
    assert not s["gecti"] and s["deneme"] == gu.MAKS_DENEME and s["sorunlar"] == ["baskı değişmiş"] and s["url"]


def test_gunluk_sinir(ortam, monkeypatch):
    monkeypatch.setenv("OPENAI_GORSEL_GUNLUK", "1")
    cagri = []
    s = gu.hazirla(TASLAK, dict(EYLEM), SahteKapi(), uret=lambda istem, g: cagri.append(1) or _png(),
                   denetci=lambda *a: {"gecti": False, "sorunlar": ["x"], "duzeltme_istemi": ""})
    assert len(cagri) == 1 and any("sınırı" in x for x in s["sorunlar"])
    s2 = gu.hazirla(TASLAK, dict(EYLEM), SahteKapi(), uret=lambda *a: pytest.fail("sınır aşıldı"))
    assert "sınırı" in s2["atlandi"]


def test_anahtar_claudea_verilmez(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-gizli")
    assert "OPENAI_API_KEY" not in gu.o.claude_ortami()
