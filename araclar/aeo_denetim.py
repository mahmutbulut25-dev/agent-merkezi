"""Hazırlık: yapay zekâ REHBER sitelerimizin (rehber/<marka>/, Cloudflare Pages) yapay zekâ okunabilirlik denetimi.

Araç: addyosmani/agentic-seo (npx agentic-seo, MIT). Depodaki YEREL klasörü denetler — hiçbir siteye istek atmaz,
canlı sitelerimize (ambalajshop.ro, emmar.ro, ferroshop.ro) hiç dokunmaz.
Bizim için anlamlı denetimler (kod örneği, skill.md, "Copy for AI" gibi yazılım belgelerine özgü olanlar çıkarıldı):
robots-txt, llms-txt, content-structure, markdown-availability, token-budget, meta-tags.
Çıktı: calisma/veri/aeo-denetim.json  (SEO Uzmanı okur; düzeltme rehber_site.py'de yapılır)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
ILGILI = ["robots-txt", "llms-txt", "content-structure", "markdown-availability", "token-budget", "meta-tags"]
MARKALAR = ["ambalajshop", "emmar", "ferroshop"]


def denetle(klasor: Path) -> dict:
    r = subprocess.run(["npx", "-y", "agentic-seo@latest", str(klasor), "--json", "--checks", ",".join(ILGILI)],
                       capture_output=True, text=True, timeout=300)
    d = json.loads(r.stdout[r.stdout.find("{"):])
    puan = sum(x["score"] for c in d["categories"].values() for x in c["results"])
    tavan = sum(x["maxScore"] for c in d["categories"].values() for x in c["results"])
    bulgular = [{"denetim": x["id"], "puan": f"{x['score']}/{x['maxScore']}", "seviye": f["severity"],
                 "mesaj": f["message"][:200], "duzeltme": (f.get("fix") or "")[:200]}
                for c in d["categories"].values() for x in c["results"]
                for f in x.get("findings", []) if f.get("severity") in ("error", "warning")]
    return {"puan": puan, "tavan": tavan, "yuzde": round(100 * puan / tavan) if tavan else 0, "bulgular": bulgular}


def main() -> int:
    sonuc = {}
    for m in MARKALAR:
        k = KOK / "rehber" / m
        if not (k / "index.html").exists():
            sonuc[m] = {"hata": "rehber klasörü yok"}
            continue
        try:
            sonuc[m] = denetle(k)
        except Exception as e:  # npx yoksa / ağ yoksa akış durmaz
            sonuc[m] = {"hata": f"denetlenemedi: {e.__class__.__name__}: {str(e)[:150]}"}
    cikti = KOK / "calisma" / "veri" / "aeo-denetim.json"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    for m, s in sonuc.items():
        print(f"{m}: " + (f"%{s['yuzde']} ({len(s['bulgular'])} bulgu)" if "yuzde" in s else s["hata"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
