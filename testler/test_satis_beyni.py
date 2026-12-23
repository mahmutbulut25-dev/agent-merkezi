import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))
import hesaplayici as hs  # noqa: E402
import satis_beyni as sb  # noqa: E402
import sosyal_olcum as so  # noqa: E402

AYAR = {"tipuri": [{"cod": "pizzerie", "ad": "Pizzerie", "comenzi": 10, "randuri": [
    {"cod": "cutie", "ad": "Cutie pizza", "per": 1, "activ": True, "variante": [
        {"id": "1", "ad": "32 cm", "buc": 100}, {"id": "2", "ad": "40 cm", "buc": 100}, {"id": "9", "ad": "yok", "buc": 100}]}]}]}


def test_hesaplayici_dogrulanamayan_adedi_gizler():
    u = [{"link": "https://ambalajshop.ro/urun/c?v=1", "baslik": "Cutie 32 cm 100 Buc", "fiyat": "99,23 RON"},
         {"link": "https://ambalajshop.ro/urun/c?v=2", "baslik": "Cutie 40 cm 50 Buc", "fiyat": "78.06 RON"}]
    t, eksik = hs.veri(u, AYAR)
    assert [(v["id"], v["pret"]) for v in t[0]["randuri"][0]["variante"]] == [("1", 99.23)] and len(eksik) == 2
    assert hs.veri([], AYAR)[0] == []


def test_talep_sirasi_ve_haric():
    u = {"a": "Cutii pizza natur", "b": "Dispenser hartie", "c": "Pungă din hârtie kraft"}
    r = sb.sirala(u, [("cutie pizza", 320), ("pungi hartie", 1600)], ["dispenser"], {})
    assert [x["link"] for x in r] == ["c", "a"]


def test_puan_genc_gonderiyi_atlar_ve_grup_icinde_karsilastirir():
    s = datetime.now(timezone.utc)
    def k(i, b, saat): return {"marka": "x", "platform": "facebook", "tur": "video", "id": str(i), "begeni": b, "yorum": 0,
                               "ozel": 0, "izlenme": b * 10, "zaman": (s - timedelta(hours=saat)).isoformat()}
    g = [k(i, i, 48) for i in range(6)] + [k(9, 99, 1)]
    so.puanla(g, s)
    assert g[-1]["puan"] is None and g[5]["puan"] > g[0]["puan"]


def test_urun_linki_utm_siz():
    assert so.urun_linki("Detalii: https://ambalajshop.ro/urun/a-b?utm_source=x.") == "https://ambalajshop.ro/urun/a-b"
