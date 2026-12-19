"""Romence kalite kapısı (patron 19.12.2026: "sakın yanlış birşey paylaşma").

1) duzelt(): çengelli ş ţ Ş Ţ → doğru virgüllü ș ț Ș Ț (Romence standardı; güvenli, anlamı değiştirmez).
2) supheli(): diakritiği unutulmuş sık kelimeler (si→și, in→în, hartie→hârtie ...) — sadece RAPOR, otomatik değiştirmez.
3) languagetool(): LanguageTool'un ücretsiz genel servisi (api.languagetool.org, ro-RO) ile yazım/dilbilgisi — RAPOR.
   Ağ yoksa veya sınır aşılırsa boş döner, akışı durdurmaz. Canlı sitelerimize hiçbir istek atılmaz.

Kullanım: python3 araclar/ro_kalite.py --dosya metin.txt [--lt] [--duzelt]   (çıktı JSON)
          echo "text" | python3 araclar/ro_kalite.py --lt
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request

CENGEL = str.maketrans({"ş": "ș", "Ş": "Ș", "ţ": "ț", "Ţ": "Ț"})

# Diakritiksiz yazıldığında neredeyse her zaman yanlış olan sık kelimeler (küçük harf) → doğru yazım
SUPHELI = {
    "si": "și", "sa": "să", "in": "în", "intr": "într", "inca": "încă", "dupa": "după", "fara": "fără",
    "pana": "până", "cand": "când", "cat": "cât", "pret": "preț", "preturi": "prețuri", "hartie": "hârtie",
    "romania": "România", "romanesc": "românesc", "unica": "unică", "folosinta": "folosință",
    "aceeasi": "aceeași", "aceasta": "această", "rezistenta": "rezistență",
    "calitate": None, "livrari": "livrări", "comenzi": None, "marime": "mărime", "marimi": "mărimi",
    "dimensiune": None, "patrata": "pătrată", "rotunda": "rotundă", "biodegradabila": "biodegradabilă",
    "reciclabila": "reciclabilă", "cafenea": None, "cofetarie": "cofetărie", "cofetarii": "cofetării",
    "patiserie": None, "tava": "tavă", "tavite": "tăvițe", "bete": "bețe", "frigarui": "frigărui",
    "cutiute": "cutiuțe", "pungi": None, "plastic": None, "aluminiu": None, "masura": "măsură",
    "solutie": "soluție", "solutii": "soluții", "afacere": None, "afacerea": None, "clientii": "clienții",
    "clienti": "clienți", "gasesti": "găsești", "alegi": None, "alegeti": "alegeți", "puteti": "puteți",
    "comandati": "comandați", "stiu": "știu", "stii": "știi", "siguranta": "siguranță", "atentie": "atenție",
    "informatii": "informații", "intrebari": "întrebări", "raspuns": "răspuns",
}
SUPHELI = {k: v for k, v in SUPHELI.items() if v}

LT_URL = "https://api.languagetool.org/v2/check"


def duzelt(metin: str) -> str:
    """Çengelli harfleri virgüllüye çevirir. Başka hiçbir şeye dokunmaz."""
    return metin.translate(CENGEL) if isinstance(metin, str) else metin


def _duz_metin(metin: str) -> str:
    s = re.sub(r"<[^>]+>", " ", metin)                 # HTML etiketleri
    s = re.sub(r"https?://\S+|www\.\S+|\S+@\S+", " ", s)  # adresler, e-postalar
    return s


def supheli(metin: str) -> list[dict]:
    """Diakritiği unutulmuş olabilecek kelimeler: [{kelime, oneri, adet}]."""
    sayac: dict[str, int] = {}
    for w in re.findall(r"[A-Za-zĂÂÎȘȚăâîșț]+", _duz_metin(metin)):
        lw = w.lower()
        if lw in SUPHELI:
            sayac[lw] = sayac.get(lw, 0) + 1
    return [{"kelime": k, "oneri": SUPHELI[k], "adet": n} for k, n in sorted(sayac.items(), key=lambda x: -x[1])]


def languagetool(metin: str, zaman_asimi: int = 25) -> list[dict] | None:
    """LanguageTool ro-RO kontrolü. None = servise ulaşılamadı (akış durmaz)."""
    duz = _duz_metin(metin).strip()
    if not duz:
        return []
    duz = duz[:18000]  # ücretsiz servis istek başına ~20 KB
    veri = urllib.parse.urlencode({"language": "ro-RO", "text": duz}).encode()
    try:
        istek = urllib.request.Request(LT_URL, data=veri, headers={"User-Agent": "AgentMerkezi/1.0"})
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as r:
            d = json.loads(r.read().decode("utf-8"))
    except Exception:
        return None
    sonuc = []
    for m in d.get("matches", []):
        bas, uz = m.get("offset", 0), m.get("length", 0)
        sonuc.append({
            "parca": duz[bas:bas + uz],
            "mesaj": m.get("message", ""),
            "oneri": [r.get("value") for r in (m.get("replacements") or [])[:3]],
            "kural": (m.get("rule") or {}).get("id", ""),
            "tur": ((m.get("rule") or {}).get("category") or {}).get("id", ""),
        })
    return sonuc


def rapor(metin: str, lt: bool = False) -> dict:
    r = {"cengelli_harf": sum(metin.count(c) for c in "şŞţŢ"), "supheli": supheli(duzelt(metin))}
    if lt:
        r["languagetool"] = languagetool(duzelt(metin))
    r["temiz"] = not r["cengelli_harf"] and not r["supheli"] and not (r.get("languagetool") or [])
    return r


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dosya")
    ap.add_argument("--lt", action="store_true", help="LanguageTool ile de denetle (ağ gerekir)")
    ap.add_argument("--duzelt", action="store_true", help="dosyadaki çengelli harfleri yerinde düzelt")
    a = ap.parse_args()
    metin = open(a.dosya, encoding="utf-8").read() if a.dosya else sys.stdin.read()
    if a.duzelt and a.dosya:
        yeni = duzelt(metin)
        if yeni != metin:
            open(a.dosya, "w", encoding="utf-8").write(yeni)
    print(json.dumps(rapor(metin, lt=a.lt), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
