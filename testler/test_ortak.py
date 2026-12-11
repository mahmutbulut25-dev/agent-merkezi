import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

import ortak as o  # noqa: E402


def test_gercek_ayar_dosyasi_gecerli():
    assert o.agents_dogrula(o.agents_yukle()) == []


def test_hatali_saat_ve_seviye_yakalanir():
    k = copy.deepcopy(o.agents_yukle())
    a = k["agents"]["site-sagligi"]
    a["seviye"] = 5
    a["takvim"][0]["saat"] = "07:20"
    a["takvim"][0]["gunler"] = "pazartesi"
    hatalar = " ".join(o.agents_dogrula(k))
    assert "seviye" in hatalar and "15 dakikanın" in hatalar and "günleri" in hatalar


def test_hazirlik_komutu_kisitli():
    k = copy.deepcopy(o.agents_yukle())
    k["agents"]["site-sagligi"]["hazirlik"] = ["curl http://kotu.site"]
    assert any("hazırlık" in h for h in o.agents_dogrula(k))


def test_fark_yetki_yukseltmesini_tanir():
    eski = o.agents_yukle()
    yeni = copy.deepcopy(eski)
    yeni["agents"]["site-sagligi"]["seviye"] = 2
    satirlar, yukseltme = o.agents_farki(eski, yeni)
    assert yukseltme and any("0 → 2" in s for s in satirlar)


def test_fark_takvim_degisikligi_yukseltme_degil():
    eski = o.agents_yukle()
    yeni = copy.deepcopy(eski)
    yeni["agents"]["site-sagligi"]["takvim"][0]["saat"] = "08:00"
    satirlar, yukseltme = o.agents_farki(eski, yeni)
    assert not yukseltme and any("takvim" in s for s in satirlar)


def test_fark_pasif_yapmak_yukseltme_degil():
    eski = o.agents_yukle()
    yeni = copy.deepcopy(eski)
    yeni["agents"]["site-sagligi"]["aktif"] = False
    _, yukseltme = o.agents_farki(eski, yeni)
    assert not yukseltme


def test_parcala_uzun_mesaj():
    metin = "\n".join(f"satır {i} " + "x" * 50 for i in range(300))
    parcalar = o.parcala(metin)
    assert len(parcalar) > 1 and all(len(p) <= 3900 for p in parcalar)


def test_claude_ortaminda_gizli_yok(monkeypatch):
    monkeypatch.setenv("KAPI_SECRET", "gizli")
    monkeypatch.setenv("META_HESAPLAR", "{}")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "jeton")
    ortam = o.claude_ortami()
    assert "KAPI_SECRET" not in ortam and "META_HESAPLAR" not in ortam
    assert ortam["CLAUDE_CODE_OAUTH_TOKEN"] == "jeton"


def test_bolunmus_jeton_temizlenir():
    ortam = {"CLAUDE_CODE_OAUTH_TOKEN": "sk-ant-oat01-abc\ndef \r\n", "KAPI_URL": " https://k.dev\n", "BASKA": "a b"}
    o.jetonlari_temizle(ortam)
    assert ortam["CLAUDE_CODE_OAUTH_TOKEN"] == "sk-ant-oat01-abcdef"
    assert ortam["KAPI_URL"] == "https://k.dev"
    assert ortam["BASKA"] == "a b"


def test_tum_egitim_dosyalari_var():
    for ad, a in o.agents_yukle()["agents"].items():
        assert (o.KOK / a["egitim"]).is_file(), ad


def test_cloudflare_dogrulama_sayfasi_ariza_sayilmaz():
    import site_kontrol as sk
    assert sk.cloudflare_korumasi_mi(403, {"server": "cloudflare"}, "Just a moment...")
    assert sk.cloudflare_korumasi_mi(403, {"cf-mitigated": "challenge"}, None)
    assert not sk.cloudflare_korumasi_mi(200, {"server": "cloudflare"}, "Just a moment...")
    assert not sk.cloudflare_korumasi_mi(503, {"server": "nginx"}, "Service Unavailable")
    assert not sk.cloudflare_korumasi_mi(500, {"server": "cloudflare"}, "Internal error")


def test_otomatik_blog_yayini_yetki_yukseltmesidir():
    eski = {"agents": {"blog-yazari": {"seviye": 1, "aktif": True}}}
    yeni = {"agents": {"blog-yazari": {"seviye": 1, "aktif": True, "otomatik_blog_yayini": True}}}
    satirlar, yukseltme = o.agents_farki(eski, yeni)
    assert yukseltme and any("otomatik blog yayını açıldı" in s for s in satirlar)


def test_otomatik_sosyal_yayin_yetki_yukseltmesidir():
    eski = {"agents": {"sosyal-medya": {"seviye": 1, "aktif": True}}}
    yeni = {"agents": {"sosyal-medya": {"seviye": 1, "aktif": True, "otomatik_sosyal_yayin": True}}}
    fark, yukseltme = o.agents_farki(eski, yeni)
    assert yukseltme and any("otomatik sosyal" in f for f in fark)
