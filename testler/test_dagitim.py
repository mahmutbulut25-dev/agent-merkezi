"""Çok kanallı dağıtım: kurallar, sınırlar, yayıncılar (ağ çağrıları sahte)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))
import dagitim  # noqa: E402
import uygula  # noqa: E402
import yayincilar  # noqa: E402

HESAP = {"ambalajshop": {"bluesky": {"handle": "a.bsky.social", "app_sifre": "x"},
                         "blogger": {"blog_id": "1", "client_id": "c", "client_secret": "s", "yenileme": "r"},
                         "telegram_kanal": {"kanal": "@ambalajshop_ro"}}}
UZUN = "<h2>Ce dimensiune</h2>" + "<p>" + " ".join(["cuvant"] * 520) + "</p>"


@pytest.fixture(autouse=True)
def ortam(monkeypatch, tmp_path):
    monkeypatch.setenv("KANAL_HESAPLAR", json.dumps(HESAP))
    monkeypatch.setattr(dagitim, "SAYAC", tmp_path / "sayac.json")
    monkeypatch.setattr(dagitim, "YAYINLAR", tmp_path / "yayinlar.jsonl")


def e(**k):
    return {"tur": "kanal_paylas", "marka": "ambalajshop", **k}


def test_bagli_olmayan_kanal_reddedilir():
    assert "bağlı değil" in dagitim.dogrula(e(kanal="threads", metin="salut"))[0]
    assert dagitim.bagli_kanallar("emmar") == []


def test_blogda_magaza_linki_ve_kisa_yazi_reddedilir():
    h = dagitim.dogrula(e(kanal="blogger", baslik="Ghid cutii pizza", metin="<p>vezi https://ambalajshop.ro/x</p>"))
    assert any("doğrudan link" in x for x in h) and any("çok kısa" in x for x in h)
    assert dagitim.dogrula(e(kanal="blogger", baslik="Ghid cutii pizza", metin=UZUN)) == []


def test_fiyat_urun_linki_olmadan_olmaz_ve_script_yasak():
    h = dagitim.dogrula(e(kanal="bluesky", metin="Cutii de la 12,50 lei"))
    assert any("fiyat" in x for x in h)
    assert any("HTML" in x for x in dagitim.dogrula(e(kanal="telegram_kanal", metin="<script>x</script>")))


def test_sosyalde_yabanci_link_ve_uzunluk():
    h = dagitim.dogrula(e(kanal="bluesky", metin="x" * 301 + " https://rakip.ro/a"))
    assert any("300" in x for x in h) and any("kendi sitesine" in x for x in h)
    assert dagitim.dogrula(e(kanal="bluesky", metin="Sfat util https://ambalajshop.ro/urun/a")) == []


def test_gunluk_sinir(monkeypatch):
    for _ in range(dagitim.KANALLAR["blogger"]["gunluk"]):
        dagitim.say("ambalajshop", "blogger")
    assert any("sınırı" in x for x in dagitim.dogrula(e(kanal="blogger", baslik="Ghid cutii pizza", metin=UZUN)))


def test_uygula_kanal_paylas_yayinlar_ve_kaydeder(monkeypatch):
    cagri = []
    monkeypatch.setitem(yayincilar.YAYINCILAR, "bluesky", lambda h, x: cagri.append((h, x)) or "https://bsky.app/p/1")
    sonuc = uygula.uygula(e(kanal="bluesky", metin="Sfat util pentru pizzerii"))
    assert "yayınlandı" in sonuc and cagri[0][0]["handle"] == "a.bsky.social"
    assert dagitim.bugun_sayisi("ambalajshop", "bluesky") == 1
    assert "bsky.app" in dagitim.YAYINLAR.read_text()


class Cevap:
    def __init__(self, v, ok=True):
        self.v, self.ok, self.status_code, self.text = v, ok, 200 if ok else 400, json.dumps(v)
        self.content, self.headers = b"img", {"Content-Type": "image/jpeg"}

    def json(self):
        return self.v


def test_bluesky_link_facet_ve_kayit(monkeypatch):
    istekler = []

    def post(url, **k):
        istekler.append((url, k))
        if "createSession" in url:
            return Cevap({"accessJwt": "j", "did": "did:plc:1"})
        return Cevap({"uri": "at://did:plc:1/app.bsky.feed.post/abc"})
    monkeypatch.setattr(yayincilar.requests, "post", post)
    url = yayincilar.bluesky({"handle": "a.bsky.social", "app_sifre": "x"}, {"metin": "Vezi ș https://ambalajshop.ro/a"})
    kayit = istekler[-1][1]["json"]["record"]
    f = kayit["facets"][0]["index"]
    assert kayit["text"].encode()[f["byteStart"]:f["byteEnd"]].decode() == "https://ambalajshop.ro/a"
    assert url.endswith("/post/abc")


def test_blogger_once_jeton_sonra_yazi(monkeypatch):
    istekler = []

    def post(url, **k):
        istekler.append(url)
        return Cevap({"access_token": "t"} if "oauth2" in url else {"url": "https://x.blogspot.com/p.html"})
    monkeypatch.setattr(yayincilar.requests, "post", post)
    assert yayincilar.blogger(HESAP["ambalajshop"]["blogger"], {"baslik": "T", "metin": "<p>a</p>"}).endswith(".html")
    assert "oauth2" in istekler[0] and "blogger/v3/blogs/1/posts" in istekler[1]


def test_hata_mesaji_anlasilir(monkeypatch):
    monkeypatch.setattr(yayincilar.requests, "post", lambda *a, **k: Cevap({"error": {"message": "invalid"}}, ok=False))
    with pytest.raises(yayincilar.YayinHatasi, match="invalid"):
        yayincilar.wordpress({"site": "s", "token": "t"}, {"baslik": "T", "metin": "m"})


def test_tumblr_npf_basliklar_ve_listeler():
    b = yayincilar._npf("Baslik", "<h2>Unu</h2><p>Text</p><ul><li>a</li></ul>", None)
    assert [x.get("subtype") for x in b] == ["heading1", "heading2", None, "unordered-list-item"]
