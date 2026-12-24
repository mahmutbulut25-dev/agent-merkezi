import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))
import ro_kalite as r


def test_cengel_duzeltilir():
    assert r.duzelt("Ştii că ţara") == "Știi că țara"


def test_dogru_metne_dokunmaz():
    s = "Cutii pentru pizza, livrare în toată România."
    assert r.duzelt(s) == s
    assert r.supheli(s) == []


def test_supheli_bulur_url_haric():
    s = 'Cutii si pungi din hartie <a href="https://x.ro/si-in">link</a> www.romania.ro'
    k = {x["kelime"]: x["oneri"] for x in r.supheli(s)}
    assert k == {"si": "și", "hartie": "hârtie"}


def test_rapor_agsiz():
    rp = r.rapor("Ştim si noi.")
    assert rp["cengelli_harf"] == 1 and rp["supheli"][0]["kelime"] == "si" and not rp["temiz"]


def test_trends_mevsim():
    from datetime import date, timedelta
    import trends_takvim as tt
    bas = date(2022, 1, 3)
    seri = [(bas + timedelta(weeks=i), 100 if (bas + timedelta(weeks=i)).month == 12 else 20) for i in range(156)]
    m = tt.mevsim(seri)
    assert m["zirve_aylar"][0] == "Aralık" and m["ay_endeksi"][11] == 100
    assert tt.mevsim([(bas, 0)]) is None


def test_rakip_sitemap_robots(monkeypatch):
    import rakip_takip as rt

    class R:
        def __init__(self, t): self.text = t; self.content = t.encode()

    sayfalar = {
        "https://x.ro/robots.txt": "User-agent: *\nSitemap : https://www.x.ro/1_index_sitemap.xml\n",
        "https://www.x.ro/1_index_sitemap.xml": '<sitemapindex><sitemap><loc>https://www.x.ro/p.xml</loc></sitemap></sitemapindex>',
        "https://www.x.ro/p.xml": '<urlset><url><loc>https://www.x.ro/a</loc></url><url><loc>https://www.x.ro/b</loc></url></urlset>',
    }
    monkeypatch.setattr(rt.requests, "get", lambda u, **k: R(sayfalar.get(u, "yok")))
    assert rt.sitemap_urlleri("https://x.ro") == ["https://www.x.ro/a", "https://www.x.ro/b"]


def test_bluesky_ayri_secret(monkeypatch):
    import dagitim
    monkeypatch.delenv("KANAL_HESAPLAR", raising=False)
    monkeypatch.setenv("BLUESKY_SIFRE_AMBALAJSHOP", "abcd-efgh-ijkl-mnop")
    h = dagitim.hesaplar()
    assert h["ambalajshop"]["bluesky"] == {"handle": "ambalajshop.bsky.social", "app_sifre": "abcd-efgh-ijkl-mnop"}
    monkeypatch.delenv("BLUESKY_SIFRE_AMBALAJSHOP")
    assert "ambalajshop" not in dagitim.hesaplar()


def test_ferroshop_sezon_disi():
    import json
    from pathlib import Path
    import urun_listesi as ul
    k = json.loads((Path(__file__).resolve().parent.parent / "config" / "markalar.json").read_text())["markalar"]["ferroshop"]["sezon_disi_kelimeler"]
    x = lambda b, c="": ul.sezon_disi({"baslik": b, "kategori": c}, k)
    assert x("Glob de Crăciun roșu 8 cm") and x("Figurină Moș Crăciun") and x("Ren decorativ") and x("Beteală aurie 2 m")
    assert x("Instalație luminoasă LED 10 m") and x("Set", "Brazi artificiali și accesorii")
    assert not x("Balon folie cifra 5 auriu") and not x("Lumânări tort Happy Birthday") and not x("Vază frumoasă")
    assert not x("Coif petrecere") and not x("Pungă cadou trenuleț")


def test_hikaye_video_plan_ve_dizi_karti(tmp_path):
    import hikaye_video as hv
    import pytest
    hv.plan_kontrol([[0, 3, "a"], [3, 8, "b"], [8, 16, "c"]], 16.0)
    with pytest.raises(SystemExit):
        hv.plan_kontrol([[0, 3, "a"], [4, 16, "b"]], 16.0)
    with pytest.raises(SystemExit):
        hv.plan_kontrol([[0, 3, "a"], [3, 10, "b"]], 16.0)
    yol = hv.dizi_karti("NEA URSUZ", "Episodul următor:|Liftul", str(tmp_path / "k.png"))
    from PIL import Image
    assert Image.open(yol).size == (hv.sv.W, hv.sv.H)
