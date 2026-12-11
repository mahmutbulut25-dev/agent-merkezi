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
UZUN = "<h2>Ce dimensiune</h2>" + "<p>" + " ".join(["cuvant"] * 920) + "</p><p>Le găsești pe AmbalajShop.ro.</p>"


@pytest.fixture(autouse=True)
def ortam(monkeypatch, tmp_path):
    monkeypatch.setenv("KANAL_HESAPLAR", json.dumps(HESAP))
    monkeypatch.setattr(dagitim, "SAYAC", tmp_path / "sayac.json")
    monkeypatch.setattr(dagitim, "YAYINLAR", tmp_path / "yayinlar.jsonl")
    monkeypatch.setattr(dagitim, "_kapi_liste", None)
    monkeypatch.delenv("KAPI_URL", raising=False)


def e(**k):
    return {"tur": "kanal_paylas", "marka": "ambalajshop", **k}


def test_bagli_olmayan_kanal_reddedilir():
    assert "bağlı değil" in dagitim.dogrula(e(kanal="threads", metin="salut"))[0]
    assert dagitim.bagli_kanallar("emmar") in ([], ["telegram_kanal"])  # telegram config'den gelir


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


def test_kapida_bagli_blog_kisa_omurlu_anahtarla_yayinlanir(monkeypatch):
    """Blogger/WordPress/Tumblr anahtarları kapıda; yayın anında kısa ömürlü anahtar istenir.
    11.12.2026 takası: hediye/parti blogları artık FerroShop'un; anahtarları kapıda eski adla ("emmar") duruyor."""
    istenen = []

    class SahteKapi:
        def kanal_liste(self):
            return {"emmar": ["wordpress"]}

        def kanal_jeton(self, marka, kanal):
            istenen.append((marka, kanal))
            return {"erisim": "KISA", "ek": {"site": "petreceresidecor.wordpress.com"}}
    monkeypatch.setenv("KAPI_URL", "https://k.dev")
    monkeypatch.setenv("KAPI_SECRET", "sir")
    monkeypatch.setattr(dagitim.o, "Kapi", SahteKapi)
    assert "wordpress" in dagitim.bagli_kanallar("ferroshop")
    assert "wordpress" not in dagitim.bagli_kanallar("emmar")  # emmar'ın yeni (tesisat) blogunun anahtarı "ferroshop" adıyla
    gelen = {}
    monkeypatch.setitem(yayincilar.YAYINCILAR, "wordpress", lambda h, x: gelen.update(h) or "https://p.wordpress.com/x")
    metin = "<h2>Decor</h2><p>" + " ".join(["idee"] * 920) + "</p><p>Idei găsești pe Ferroshop.ro.</p>"
    sonuc = uygula.uygula({"tur": "kanal_paylas", "marka": "ferroshop", "kanal": "wordpress", "baslik": "Idei de decor pentru masa", "metin": metin})
    assert "yayınlandı" in sonuc
    assert gelen == {"site": "petreceresidecor.wordpress.com", "token": "KISA"}
    assert istenen == [("emmar", "wordpress")]


def test_kapi_ulasilamazsa_kanal_bagli_sayilmaz(monkeypatch):
    class BozukKapi:
        def kanal_liste(self):
            raise RuntimeError("ağ yok")
    monkeypatch.setenv("KAPI_URL", "https://k.dev")
    monkeypatch.setenv("KAPI_SECRET", "sir")
    monkeypatch.setattr(dagitim.o, "Kapi", BozukKapi)
    assert "blogger" not in dagitim.bagli_kanallar("emmar")


def test_blogda_fiyat_ve_site_adsiz_yazi_reddedilir():
    fiyatli = UZUN.replace("</p>", " Costă 99,23 RON.</p>", 1)
    assert any("fiyat olmaz" in x for x in dagitim.dogrula(e(kanal="blogger", baslik="Ghid cutii pizza", metin=fiyatli)))
    # urun_link verilse bile blogda fiyat olmaz
    assert any("fiyat olmaz" in x for x in dagitim.dogrula(
        e(kanal="blogger", baslik="Ghid cutii pizza", metin=fiyatli, urun_link="https://ambalajshop.ro/urun/x")))
    sitesiz = UZUN.replace("AmbalajShop.ro", "magazine")
    assert any("site adı" in x for x in dagitim.dogrula(e(kanal="blogger", baslik="Ghid cutii pizza", metin=sitesiz)))
    assert dagitim.KANALLAR["tumblr"]["min_kelime"] >= 300 and dagitim.KANALLAR["blogger"]["min_kelime"] >= 900


def test_blogda_genel_bilgi_sayilari_urun_bekcisine_takilmaz():
    metin = UZUN.replace("</p>", " Un pahar de 8 oz are 237 ml; vezi Regulamentul (CE) nr. 1935/2004.</p>", 1)
    assert dagitim.dogrula(e(kanal="blogger", baslik="Ghid pahare carton", metin=metin,
                             urun_link="https://ambalajshop.ro/urun/x")) == []


def test_ayni_konu_ikinci_kez_yayinlanmaz(tmp_path, monkeypatch):
    y = tmp_path / "yayinlar.jsonl"
    y.write_text(json.dumps({"marka": "ferroshop", "kanal": "tumblr", "url": "https://x/1",
                             "baslik": "Robinet sferic cu mâner fluture: ce trebuie să știi"}) + "\n")
    monkeypatch.setattr(dagitim, "YAYINLAR", y)
    assert dagitim.benzer_yayin("ferroshop", "Robinet sferic cu mâner fluture: cum funcționează") == "https://x/1"
    assert dagitim.benzer_yayin("ferroshop", "Robinet de colț: cum alegi și montezi corect") == ""
    assert dagitim.benzer_yayin("emmar", "Robinet sferic cu mâner fluture") == ""


def test_telegram_kanali_configden_baglanir(monkeypatch):
    monkeypatch.setattr(dagitim.o, "markalar_yukle", lambda: {"emmar": {"site": "https://emmar.ro", "telegram_kanal": "@emmar_ro"}})
    assert "telegram_kanal" in dagitim.bagli_kanallar("emmar")
    assert dagitim.hesap_getir("emmar", "telegram_kanal") == {"kanal": "@emmar_ro"}


def test_blog_yayinlaninca_telegrama_duyurulur(monkeypatch):
    gonderilen = {}
    monkeypatch.setattr(yayincilar, "blogger", lambda h, x: "https://ghidulambalajelor.blogspot.com/2026/12/x.html")
    monkeypatch.setitem(yayincilar.YAYINCILAR, "blogger", yayincilar.blogger)
    monkeypatch.setattr(yayincilar, "telegram_kanal", lambda h, x: gonderilen.update(x) or "https://t.me/ambalajshop_ro/5")
    r = dagitim.uygula(e(kanal="blogger", baslik="Ghid cutii pizza", metin=UZUN))
    assert "Telegram'a duyuruldu" in r
    assert "ghidulambalajelor.blogspot.com/2026/12/x.html" in gonderilen["metin"]
    assert gonderilen["metin"].startswith("📘 Ghid cutii pizza")
    assert dagitim.bugun_sayisi("ambalajshop", "telegram_kanal") == 1


def test_telegram_duyuru_hatasi_blogu_bozmaz(monkeypatch):
    monkeypatch.setattr(yayincilar, "blogger", lambda h, x: "https://ghidulambalajelor.blogspot.com/2026/12/y.html")
    monkeypatch.setitem(yayincilar.YAYINCILAR, "blogger", yayincilar.blogger)

    def bozuk(h, x):
        raise yayincilar.YayinHatasi("HTTP 403")
    monkeypatch.setattr(yayincilar, "telegram_kanal", bozuk)
    r = dagitim.uygula(e(kanal="blogger", baslik="Ghid cutii pizza", metin=UZUN))
    assert "yayınlandı" in r and "gitmedi" in r


def test_sosyalde_kendi_blog_linki_serbest():
    h = dagitim.dogrula(e(kanal="telegram_kanal", metin="Ghid nou: https://ghidulambalajelor.blogspot.com/2026/12/x.html"))
    assert not any("link" in x for x in h)
    h = dagitim.dogrula(e(kanal="telegram_kanal", metin="vezi https://rakip.ro/x"))
    assert any("link" in x for x in h)


def test_telegram_gecmis_eskiden_baslar_tekrar_etmez(monkeypatch):
    gonderilen = []
    monkeypatch.setattr(dagitim.o, "markalar_yukle", lambda: {"ambalajshop": {"site": "https://ambalajshop.ro"}})
    monkeypatch.setattr(yayincilar, "telegram_kanal", lambda h, x: gonderilen.append(x["metin"]) or "https://t.me/a/1")
    satirlar = [{"marka": "ambalajshop", "kanal": "blogger", "baslik": f"Ghid {i}", "url": f"https://b.blogspot.com/{i}.html",
                 "ozet": f"Ghid {i} Text despre ambalaje {i}"} for i in range(3)]
    dagitim.YAYINLAR.write_text("\n".join(json.dumps(r) for r in satirlar) + "\n", encoding="utf-8")
    r1 = dagitim.telegram_gecmis(1)
    assert "b.blogspot.com/0.html" in gonderilen[0] and gonderilen[0].startswith("📘 Ghid 0\n\nText despre")
    assert any("kalan 2" in x for x in r1)
    dagitim.telegram_gecmis(1)
    assert "b.blogspot.com/1.html" in gonderilen[1]
    dagitim.telegram_gecmis(5)  # günlük sınır 3 → üçüncüsü de gider, sonra durur
    assert len(gonderilen) == 3
    dagitim.telegram_gecmis(5)
    assert len(gonderilen) == 3


def test_blog_ad_duzelt_sadece_gorunen_site_adini_degistirir():
    import blog_ad_duzelt as b
    t, n = b.degistir("emmar", '<img src="https://ferroshop.ro/a.jpg"> Pe FerroShop.ro. www.ferroshop.ro ferroshop.ro/x')
    assert n == 1 and "Pe Emmar.ro." in t and "https://ferroshop.ro/a.jpg" in t and "ferroshop.ro/x" in t
    t, n = b.degistir("ferroshop", "Emmar.ro, emmar-gmail")
    assert n == 1 and t.startswith("FerroShop.ro") and "emmar-gmail" in t
