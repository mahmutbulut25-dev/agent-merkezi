"""Dış blog ağı teşhisi: yapay zekâ ve arama botları bloglarımızı okuyabiliyor mu?

Her blog için (config/blog-agi.json):
- robots.txt: arama ve yapay zekâ botlarından biri engelleniyor mu, site haritası yazıyor mu
- ana sayfa: bot kimliğiyle açılıyor mu (HTTP durum), "noindex" var mı
- site haritası: açılıyor mu, kaç adres var
Sonuç: calisma/veri/blog-tani.json (SEO Uzmanı okur) ve ekrana kısa özet.
Sadece okuma yapar, her adrese tek istek atar.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
BOTLAR = {
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Bingbot": "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
    "OAI-SearchBot": "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)",
    "GPTBot": "Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)",
    "PerplexityBot": "Mozilla/5.0 (compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "ClaudeBot": "Mozilla/5.0 (compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
}
ROBOTS_ADLARI = ["googlebot", "bingbot", "oai-searchbot", "gptbot", "chatgpt-user", "perplexitybot",
                 "claudebot", "claude-searchbot", "google-extended", "ccbot", "applebot-extended"]


def getir(url: str, ua: str, sinir: int = 400_000) -> tuple[int, str]:
    istek = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(istek, timeout=20) as r:
            return r.status, r.read(sinir).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001
        return 0, str(e)[:200]


def robots_coz(metin: str) -> dict:
    """Her bot için tüm siteyi engelleyen bir 'Disallow: /' var mı; site haritaları."""
    gruplar: list[tuple[list[str], list[str]]] = []
    ajanlar: list[str] = []
    kurallar: list[str] = []
    for ham in metin.splitlines():
        satir = ham.split("#", 1)[0].strip()
        if not satir or ":" not in satir:
            continue
        anahtar, deger = [x.strip() for x in satir.split(":", 1)]
        anahtar = anahtar.lower()
        if anahtar == "user-agent":
            if kurallar:
                gruplar.append((ajanlar, kurallar))
                ajanlar, kurallar = [], []
            ajanlar.append(deger.lower())
        elif anahtar in ("disallow", "allow"):
            kurallar.append(f"{anahtar}:{deger}")
    if ajanlar:
        gruplar.append((ajanlar, kurallar))

    def tamamen_engelli(bot: str) -> bool:
        ozel = [k for a, k in gruplar if bot in a]
        hedef = ozel[0] if ozel else next((k for a, k in gruplar if "*" in a), [])
        return "disallow:/" in [k.replace(" ", "") for k in hedef] and "allow:/" not in [k.replace(" ", "") for k in hedef]

    return {
        "engellenen_botlar": [b for b in ROBOTS_ADLARI if tamamen_engelli(b)],
        "site_haritalari": re.findall(r"(?im)^\s*sitemap:\s*(\S+)", metin),
    }


def blog_incele(adres: str) -> dict:
    taban = adres if adres.startswith("http") else f"https://{adres}"
    taban = taban.rstrip("/")
    sonuc: dict = {"adres": taban}
    durum, robots = getir(f"{taban}/robots.txt", BOTLAR["Googlebot"])
    sonuc["robots_durum"] = durum
    sonuc.update(robots_coz(robots) if durum == 200 else {"engellenen_botlar": [], "site_haritalari": []})
    sonuc["ana_sayfa"] = {}
    for ad, ua in BOTLAR.items():
        d, govde = getir(taban + "/", ua)
        sonuc["ana_sayfa"][ad] = d
        if ad == "Googlebot":
            sonuc["noindex"] = bool(re.search(r"<meta[^>]+name=[\"']robots[\"'][^>]+noindex", govde, re.I))
    harita = (sonuc["site_haritalari"] or [f"{taban}/sitemap.xml"])[0]
    d, xml = getir(harita, BOTLAR["Googlebot"], 2_000_000)
    sonuc["site_haritasi"] = {"adres": harita, "durum": d, "adres_sayisi": len(re.findall(r"<loc>", xml))}
    sorun = []
    if sonuc["engellenen_botlar"]:
        sorun.append("robots.txt engelliyor: " + ", ".join(sonuc["engellenen_botlar"]))
    if sonuc.get("noindex"):
        sorun.append("ana sayfada noindex var")
    kapali = [b for b, d in sonuc["ana_sayfa"].items() if d != 200]
    if kapali:
        sorun.append("açılmıyor: " + ", ".join(f"{b}={sonuc['ana_sayfa'][b]}" for b in kapali))
    if sonuc["site_haritasi"]["durum"] != 200:
        sorun.append(f"site haritası açılmıyor ({sonuc['site_haritasi']['durum']})")
    sonuc["sorunlar"] = sorun
    return sonuc


def main() -> int:
    agi = json.loads((KOK / "config" / "blog-agi.json").read_text(encoding="utf-8"))
    rapor = []
    for marka, bloglar in agi.items():
        if not isinstance(bloglar, dict) or marka.startswith("_"):
            continue
        for kanal, b in bloglar.items():
            if not isinstance(b, dict) or not b.get("adres"):
                continue
            s = blog_incele(b["adres"])
            s.update({"marka": marka, "kanal": kanal})
            rapor.append(s)
            print(f"{'⚠️' if s['sorunlar'] else '✅'} {marka}/{kanal} {s['adres']}: "
                  f"{'; '.join(s['sorunlar']) or 'botlara açık'} | site haritası {s['site_haritasi']['adres_sayisi']} adres")
    cikti = KOK / "calisma" / "veri" / "blog-tani.json"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
