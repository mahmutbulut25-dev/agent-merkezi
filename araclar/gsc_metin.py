"""Search Console verisini anahtar olmadan alma: Mac görevi Chrome'da GSC rapor sayfalarının METNİNİ kaydeder,
bu betik onu SEO Uzmanı'nın okuduğu biçime (gsc.py ile aynı alanlar) çevirir.

Kullanım:
  python3 araclar/gsc_metin.py --marka ambalajshop --mulk https://ambalajshop.ro/ \
      --sorgu sorgu.txt --sayfa sayfa.txt [--dizin dizin.txt] --bas 2026-11-17 --bit 2026-12-14

Çıktı: hafiza/seo-analist/gsc/<marka>.json (öncekini <marka>-onceki.json yapar; sıra değişimi hesaplanır).
gsc.py, GSC_HESAP_JSON yoksa bu dosyayı calisma/veri/gsc-<marka>.json olarak kullanır.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
HEDEF = KOK / "hafiza" / "seo-analist" / "gsc"

SATIR = re.compile(r"^(?P<ad>.+?)\s+(?P<t>[\d.,]+)\s+(?P<g>[\d.,]+)\s+(?P<to>[\d.,]+)%\s+(?P<s>[\d.,]+)$")
SAYFA = re.compile(r"^(?P<ad>https?://\S+)\s+(?P<t>[\d,]+)\s+(?P<g>[\d,]+)(?:\s+(?P<to>[\d.]+)%\s+(?P<s>[\d.]+))?$")


def _sayi(x: str) -> float:
    return float(x.replace(",", ""))


def _tabloyu_al(metin: str) -> list[str]:
    """Tablo bazen satır satır kırılır ("ambalaje fast food\\n0\\n220\\n0%\\n51.9"); birleştir."""
    satirlar = [s.strip() for s in metin.splitlines() if s.strip()]
    out, i = [], 0
    while i < len(satirlar):
        s = satirlar[i]
        if i + 4 < len(satirlar) and re.fullmatch(r"[\d,]+", satirlar[i + 1]) and re.fullmatch(r"[\d,]+", satirlar[i + 2]) \
                and re.fullmatch(r"[\d.,]+%", satirlar[i + 3]) and re.fullmatch(r"[\d.,]+", satirlar[i + 4]):
            out.append(" ".join(satirlar[i:i + 5]))
            i += 5
            continue
        out.append(s)
        i += 1
    return out


def sorgular(metin: str) -> list[dict]:
    out = []
    for s in _tabloyu_al(metin):
        m = SATIR.match(s)
        if m and not s.startswith("http"):
            out.append({"query": m["ad"], "tiklama": int(_sayi(m["t"])), "gosterim": int(_sayi(m["g"])),
                        "to": _sayi(m["to"]), "sira": _sayi(m["s"])})
    return out


def sayfalar(metin: str) -> list[dict]:
    out = []
    for s in _tabloyu_al(metin):
        m = SAYFA.match(s)
        if m:
            d = {"page": m["ad"], "tiklama": int(_sayi(m["t"])), "gosterim": int(_sayi(m["g"]))}
            if m["s"]:
                d.update(to=_sayi(m["to"]), sira=_sayi(m["s"]))
            out.append(d)
    return out


def dizin_ozeti(metin: str) -> dict:
    s = " ".join(metin.split())
    ozet = {}
    for ad, desen in {"dizinde": r"Indexed\s+([\d.,]+K?)", "dizinde_degil": r"Not indexed\s+([\d.,]+K?)"}.items():
        m = re.search(desen, s)
        if m:
            ozet[ad] = m.group(1)
    nedenler = {}
    for m in re.finditer(r"([A-Z][A-Za-z‘’'()\d\s,-]+?)\s+(?:Website|Google systems)\s+(?:Not Started|Started|Passed|Failed|N/A)\s+([\d,]+)", s):
        nedenler[re.sub(r"^(?:K|reasons|\d+ reasons)\s+", "", m.group(1).strip())] = int(_sayi(m.group(2)))
    if nedenler:
        ozet["nedenler"] = nedenler
    return ozet


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--marka", required=True)
    ap.add_argument("--mulk", required=True)
    ap.add_argument("--sorgu", required=True)
    ap.add_argument("--sayfa")
    ap.add_argument("--dizin")
    ap.add_argument("--bas", required=True)
    ap.add_argument("--bit", required=True)
    a = ap.parse_args()

    sq = sorgular(Path(a.sorgu).read_text(encoding="utf-8"))
    if len(sq) < 5:
        print("HATA: sorgu tablosu okunamadı (5'ten az satır)", file=sys.stderr)
        return 1
    HEDEF.mkdir(parents=True, exist_ok=True)
    dosya = HEDEF / f"{a.marka}.json"
    onceki = {}
    if dosya.exists():
        eski = json.loads(dosya.read_text(encoding="utf-8"))
        if eski.get("donem") != [a.bas, a.bit]:
            shutil.copy(dosya, HEDEF / f"{a.marka}-onceki.json")
            onceki = {s["query"]: s for s in eski.get("sorgular", [])}
    elif (HEDEF / f"{a.marka}-onceki.json").exists():
        onceki = {s["query"]: s for s in json.loads((HEDEF / f"{a.marka}-onceki.json").read_text()).get("sorgular", [])}
    for s in sq:
        e = onceki.get(s["query"])
        s["onceki_sira"] = e["sira"] if e else None
        s["sira_degisim"] = round(e["sira"] - s["sira"], 1) if e else None  # + = yükseldi
    marka_kelimeler = {"ambalajshop": ["ambalajshop", "ambalaj shop", "novapak"], "emmar": ["emmar"],
                       "ferroshop": ["ferroshop", "ferro shop"]}.get(a.marka, [a.marka])
    veri = {
        "marka": a.marka, "mulk": a.mulk, "donem": [a.bas, a.bit], "kaynak": "GSC arayüzü (Chrome, Mac görevi)",
        "alindi": date.today().isoformat(),
        "sorgular": sq[:500],
        "sayfalar": sayfalar(Path(a.sayfa).read_text(encoding="utf-8")) if a.sayfa else [],
        "firsatlar_sira_4_20": sorted([s for s in sq if 4 <= s["sira"] <= 20 and s["gosterim"] >= 30],
                                      key=lambda s: -s["gosterim"])[:50],
        "marka_disi_tiklama": sum(s["tiklama"] for s in sq if not any(k in s["query"] for k in marka_kelimeler)),
        "toplam_tiklama_tabloda": sum(s["tiklama"] for s in sq),
    }
    if a.dizin:
        veri["dizin"] = dizin_ozeti(Path(a.dizin).read_text(encoding="utf-8"))
    dosya.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dosya}: {len(sq)} sorgu, {len(veri['sayfalar'])} sayfa, fırsat {len(veri['firsatlar_sira_4_20'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
