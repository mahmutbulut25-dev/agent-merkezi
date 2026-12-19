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
