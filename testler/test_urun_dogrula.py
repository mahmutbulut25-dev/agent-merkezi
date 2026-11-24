"""Ürün Bilgi Bekçisi: gerçek ürün verisiyle (AmbalajShop patates kutusu, 23.11.2026) testler."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

import urun_dogrula as ud  # noqa: E402

LINK = "https://ambalajshop.ro/urun/cutii-cartofi-prajiti-3vLJD"
KATALOG = {LINK: {
    "link": LINK, "baslik": "Cutii Cartofi Prajiti Street Food — set / portie medie -100 buc/set",
    "aciklama": "Cutii pentru servirea cartofilor prăjiți, albe, cu imprimeu street food negru. Porție medie sau mare, "
                "la set de 100, bax de 1000 sau palet de 20000 buc.",
    "foto": "https://ambalajshop.ro/storage/products/eTkpZJBw4CyQ91zs24tY.webp",
    "varyantlar": [
        {"baslik": "Cutii Cartofi Prajiti Street Food — set / portie medie -100 buc/set", "fiyat": "38.12 RON", "stokta": True},
        {"baslik": "Cutii Cartofi Prajiti Street Food — bax / portie medie -1000 buc/box", "fiyat": "351.12 RON", "stokta": True},
        {"baslik": "Cutii Cartofi Prajiti Street Food — set / portie mare -100 buc/set", "fiyat": "45.05 RON", "stokta": True},
        {"baslik": "Cutii Cartofi Prajiti Street Food — palet / portie medie -20000 buc/palet", "fiyat": "6576.57 RON", "stokta": True},
    ]}}

DOGRU_METIN = """🍟 Cutii pentru cartofi prăjiți, albe, cu imprimeu street food negru.
✅ Porție medie sau mare
✅ Set de 100 buc. sau bax de 1000 buc.
✅ Palet de 20.000 buc. pentru comenzi mari
💰 De la 38,12 RON (TVA inclus) — set 100 buc., porție medie.
📦 Comenzile primite până la ora 10:00 (luni–vineri) pleacă în aceeași zi.
🛒 Comandă pe AmbalajShop.ro — link în bio.
#cutiicartofi #streetfood #fastfood #ambalajeHoReCa #AmbalajShop"""


def eylem(**k):
    e = {"tur": "meta_paylas", "marka": "ambalajshop", "platformlar": ["instagram"], "metin": DOGRU_METIN,
         "foto_url": KATALOG[LINK]["foto"], "urun_link": LINK,
         "gorsel_yazilari": ["Cutii Cartofi Prăjiți", "Street Food", "De la", "38,12", "RON", "set 100 buc.",
                             "TVA inclus", "Porție medie sau mare", "Bax 1000 buc.", "Comandă Acum"]}
    e.update(k)
    return e


def test_dogru_taslak_gecer():
    assert ud.kontrol(eylem(), KATALOG) == []


def test_sayi_normallestirme():
    assert ud.sayi_normal("6.576,57") == "6576.57"
    assert ud.sayi_normal("20.000") == "20000"
    assert ud.sayi_normal("600,00") == "600"
    assert ud.sayi_normal("38,12") == "38.12"


def test_yanlis_fiyat_durdurulur():
    h = ud.kontrol(eylem(metin=DOGRU_METIN.replace("38,12", "36,12")), KATALOG)
    assert any("36.12" in x for x in h)


def test_de_la_en_dusuk_fiyat_olmali():
    h = ud.kontrol(eylem(metin=DOGRU_METIN.replace("De la 38,12", "De la 45,05")), KATALOG)
    assert any("De la 45.05" in x for x in h)


def test_uydurma_olcu_ve_adet_durdurulur():
    h = ud.kontrol(eylem(metin=DOGRU_METIN + "\nDimensiune 12 x 8 cm, set 500 buc."), KATALOG)
    assert any("'12'" in x for x in h) and any("'500'" in x for x in h)


def test_gorseldeki_uydurma_sayi_durdurulur():
    e = eylem()
    e["gorsel_yazilari"] = e["gorsel_yazilari"] + ["Set 50 buc."]
    assert any("görsel: '50'" in x for x in ud.kontrol(e, KATALOG))


def test_yasak_ifadeler():
    h = ud.kontrol(eylem(metin=DOGRU_METIN + "\nCele mai ieftine din România! www.ambalajshop.ro"), KATALOG)
    assert any("cele mai ieftine" in x for x in h) and any("www." in x for x in h)


def test_uydurma_kampanya_durdurulur():
    h = ud.kontrol(eylem(metin=DOGRU_METIN + "\nTransport gratuit!"), KATALOG)
    assert any("gratuit" in x for x in h)


def test_fiyat_var_tva_yok():
    h = ud.kontrol(eylem(metin="Cutii cartofi street food. De la 38,12 RON."), KATALOG)
    assert any("TVA" in x for x in h)


def test_bilinmeyen_urun_ve_yabanci_foto():
    h = ud.kontrol(eylem(urun_link="https://ambalajshop.ro/urun/yok", foto_url="https://pinterest.com/a.jpg"), KATALOG)
    assert any("bulunamadı" in x for x in h) and any("foto_url" in x for x in h)


def test_gorsel_yazilari_zorunlu():
    e = eylem()
    del e["gorsel_yazilari"]
    assert any("gorsel_yazilari" in x for x in ud.kontrol(e, KATALOG))


def test_stokta_olmayan_urun():
    k = {LINK: {**KATALOG[LINK], "varyantlar": [{**v, "stokta": False} for v in KATALOG[LINK]["varyantlar"]]}}
    assert any("stokta değil" in x for x in ud.kontrol(eylem(), k))


def test_aksanli_fiyat_birimi_lei():
    h = ud.kontrol(eylem(metin=DOGRU_METIN.replace("38,12 RON", "39 lei")), KATALOG)
    assert any("39 RON gerçek bir varyant fiyatı değil" in x for x in h)


def test_gorselde_uydurma_slogan_durdurulur():
    e = eylem()
    e["gorsel_yazilari"] = e["gorsel_yazilari"] + ["Sigur pentru Alimente", "Logo-ul Tău la Fiecare Livrare"]
    h = ud.kontrol(e, KATALOG)
    assert any("'sigur'" in x for x in h) and any("'tau'" in x for x in h)


def test_metinde_uydurma_ozellik_durdurulur():
    h = ud.kontrol(eylem(metin=DOGRU_METIN + "\nRezistente la grăsime și reciclabile."), KATALOG)
    assert any("rezistent" in x for x in h) and any("reciclabil" in x for x in h)


def test_kapida_uretilmis_gorsel_kabul_edilir(monkeypatch):
    monkeypatch.setenv("KAPI_URL", "https://kapi.dev")
    e = eylem(foto_url="https://kapi.dev/gorsel/" + "a" * 32 + ".jpg", urun_foto=KATALOG[LINK]["foto"])
    assert ud.kontrol(e, KATALOG) == []
    e2 = eylem(foto_url="https://kapi.dev/gorsel/" + "a" * 32 + ".jpg", urun_foto="https://baska.com/x.jpg")
    assert any("urun_foto" in x for x in ud.kontrol(e2, KATALOG))


def test_indirim_sadece_gercekse():
    h = ud.kontrol(eylem(gorsel_yazilari=["Doar", "38,12", "RON", "în loc de 45,00 RON", "TVA inclus"]), KATALOG)
    assert any("45" in x for x in h), "feed'de olmayan eski fiyat uydurulamaz"
    k = {LINK: {**KATALOG[LINK], "varyantlar": [{**KATALOG[LINK]["varyantlar"][0], "eski_fiyat": "45.00 RON"}]
                + KATALOG[LINK]["varyantlar"][1:]}}
    assert ud.kontrol(eylem(gorsel_yazilari=["Doar", "38,12", "RON", "în loc de 45,00 RON", "TVA inclus"]), k) == []


def test_kategori_ve_romence_cogul_gorselde_kabul():
    """24.11.2026: 'Tacâmuri' / 'Crăciun' / 'Brazi artificiali' ürünün kategorisinde olduğu hâlde reddedilmişti."""
    k = {LINK: dict(KATALOG[LINK], kategori="Ambalaje > Tacâmuri > Crăciun")}
    assert ud.kontrol(eylem(gorsel_yazilari=["Tacâmuri", "Crăciun", "Cutie cartofi"]), k) == []
    h = ud.kontrol(eylem(gorsel_yazilari=["Super ofertă de iarnă"]), k)
    assert any("super" in x or "iarna" in x for x in h)
    assert ud.ayni_kok("tacam", "tacamuri") and ud.ayni_kok("lumanare", "lumanari")
    assert not ud.ayni_kok("carton", "cartofi")
