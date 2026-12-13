"""Yapay zekâ ve arama botları ANA SİTELERİMİZİ okuyabiliyor mu? (salt okuma teşhisi)

Her marka sitesi için (config/markalar.json):
- robots.txt: hangi arama / yapay zekâ botu engelli, Cloudflare'in yönettiği AI engel bloğu var mı, site haritaları
- llms.txt var mı (Google kullanmıyor; ChatGPT/Claude/Perplexity gibi diğer servisler için zararsız)
- ana sayfa + 1 ürün sayfası: bot kimlikleriyle HTTP durumu, noindex, canonical, başlık, sunucu (Cloudflare mı)
- yapılandırılmış veri (JSON-LD) türleri: Product, Offer, Organization, MerchantReturnPolicy, ShippingService,
  BreadcrumbList, FAQPage ...
- site haritası açılıyor mu, kaç adres

UYARI: Bot kimliği testinde 403 çıkması "gerçek bot da engelli" demek DEĞİLDİR; Cloudflare gerçek botu IP'sinden
tanır, GitHub'dan gelen sahte kimliği engelleyebilir. Kesin bilgi robots.txt ve Cloudflare AI ayarındadır.
Her adrese tek istek atar. Çıktı: calisma/veri/ai-erisim.json + ekrana özet.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Resmî kimlikler (kaynaklar: developers.openai.com/api/docs/bots, support.claude.com 8896518,
# docs.perplexity.ai perplexitybot, Google ve Bing belgeleri) — 13.12.2026
BOTLAR = {
    "Tarayıcı": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36",
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Bingbot": "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
    "OAI-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.3; "
                     "+https://openai.com/searchbot",
    "ChatGPT-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; "
                    "+https://openai.com/bot",
    "GPTBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.3; +https://openai.com/gptbot",
    "Claude-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-SearchBot/1.0; "
                        "+Claude-SearchBot@anthropic.com)",
    "ClaudeBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; "
                     "+https://perplexity.ai/perplexitybot)",
}
# robots.txt'te bakılan adlar: arama/cevap için önemli olanlar önce
ROBOTS_ADLARI = ["googlebot", "bingbot", "oai-searchbot", "chatgpt-user", "claude-searchbot", "claude-user",
                 "perplexitybot", "perplexity-user", "applebot", "gptbot", "claudebot", "google-extended",
                 "applebot-extended", "ccbot", "meta-externalagent"]
ARAMA_ICIN_ONEMLI = {"googlebot", "bingbot", "oai-searchbot", "chatgpt-user", "claude-searchbot", "claude-user",
                     "perplexitybot", "perplexity-user", "applebot"}
JSONLD_TURLER = ["Product", "Offer", "AggregateOffer", "Organization", "OnlineStore", "WebSite", "SearchAction",
                 "MerchantReturnPolicy", "ShippingService", "OfferShippingDetails", "BreadcrumbList", "FAQPage",
                 "ItemList", "LocalBusiness"]


def getir(url: str, ua: str, sinir: int = 600_000) -> tuple[int, str, dict]:
    istek = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*", "Accept-Language": "ro-RO,ro;q=0.9"})
    try:
        with urllib.request.urlopen(istek, timeout=25) as r:
            return r.status, r.read(sinir).decode("utf-8", "replace"), {k.lower(): v for k, v in r.headers.items()}
    except urllib.error.HTTPError as e:
        return e.code, "", {k.lower(): v for k, v in (e.headers or {}).items()}
    except Exception as e:  # noqa: BLE001
        return 0, str(e)[:200], {}


def robots_coz(metin: str) -> dict:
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
            kurallar.append(f"{anahtar}:{deger.replace(' ', '')}")
    if ajanlar:
        gruplar.append((ajanlar, kurallar))

    def grup(bot: str) -> list[str]:
        ozel = [k for a, k in gruplar if bot in a]
        return ozel[0] if ozel else next((k for a, k in gruplar if "*" in a), [])

    def tamamen_engelli(bot: str) -> bool:
        k = grup(bot)
        return "disallow:/" in k and "allow:/" not in k

    return {
        "engellenen_botlar": [b for b in ROBOTS_ADLARI if tamamen_engelli(b)],
        "ozel_kurali_olan_botlar": sorted({a for ajn, _ in gruplar for a in ajn if a != "*"}),
        "site_haritalari": re.findall(r"(?im)^\s*sitemap:\s*(\S+)", metin),
        "cloudflare_yonetimli": "cloudflare managed" in metin.lower() or "content-signal" in metin.lower(),
        "content_signal": re.findall(r"(?im)^\s*content-signal:\s*(.+)$", metin),
    }


def jsonld_turleri(html: str) -> list[str]:
    bloklar = re.findall(r"<script[^>]+application/ld\+json[^>]*>(.*?)</script>", html, re.S | re.I)
    bulunan = set()
    for b in bloklar:
        for t in JSONLD_TURLER:
            if re.search(rf'"@type"\s*:\s*(\[[^\]]*)?"(https?://schema\.org/)?{t}"', b):
                bulunan.add(t)
    return sorted(bulunan)


def sayfa_incele(url: str) -> dict:
    s: dict = {"adres": url, "botlar": {}}
    for ad, ua in BOTLAR.items():
        d, govde, bas = getir(url, ua)
        s["botlar"][ad] = d
        if ad == "Googlebot":
            s["sunucu"] = bas.get("server", "")
            s["cloudflare"] = "cloudflare" in bas.get("server", "").lower() or "cf-ray" in bas
            s["x_robots_tag"] = bas.get("x-robots-tag", "")
            s["noindex"] = bool(re.search(r"<meta[^>]+name=[\"']robots[\"'][^>]+noindex", govde, re.I))
            m = re.search(r"<title[^>]*>(.*?)</title>", govde, re.S | re.I)
            s["title"] = re.sub(r"\s+", " ", m.group(1)).strip()[:160] if m else ""
            m = re.search(r"<link[^>]+rel=[\"']canonical[\"'][^>]+href=[\"']([^\"']+)", govde, re.I)
            s["canonical"] = m.group(1) if m else ""
            m = re.search(r"<meta[^>]+name=[\"']description[\"'][^>]+content=[\"']([^\"']*)", govde, re.I)
            s["meta_description"] = (m.group(1)[:200] if m else "")
            s["h1_sayisi"] = len(re.findall(r"<h1[\s>]", govde, re.I))
            s["jsonld"] = jsonld_turleri(govde)
            metin = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", govde, flags=re.S | re.I)
            s["gorunen_kelime"] = len(re.findall(r"\w{3,}", metin))
            s["hreflang"] = re.findall(r"hreflang=[\"']([^\"']+)", govde, re.I)[:5]
    return s


def ilk_urun(site: str, feed: str) -> str:
    if not feed:
        return ""
    d, xml, _ = getir(feed, BOTLAR["Tarayıcı"], 3_000_000)
    if d != 200:
        return ""
    for item in re.findall(r"<(?:item|entry)>(.*?)</(?:item|entry)>", xml, re.S)[:1]:
        m = re.search(r"<(?:g:)?link>\s*(?:<!\[CDATA\[)?\s*(https?://[^<\]\s]+)", item)
        if m and m.group(1).rstrip("/") != site.rstrip("/"):
            return m.group(1).strip()
    return ""


def site_incele(marka: str, ayar: dict) -> dict:
    taban = ayar["site"].rstrip("/")
    s: dict = {"marka": marka, "site": taban}
    d, robots, _ = getir(f"{taban}/robots.txt", BOTLAR["Googlebot"])
    s["robots_durum"] = d
    if d != 200:
        s.setdefault("notlar", []).append(f"robots.txt açılmadı ({d})")
    s["robots_metni"] = robots[:4000] if d == 200 else ""
    s.update(robots_coz(robots) if d == 200 else {"engellenen_botlar": [], "ozel_kurali_olan_botlar": [],
                                                  "site_haritalari": [], "cloudflare_yonetimli": False,
                                                  "content_signal": []})
    d, llms, bas = getir(f"{taban}/llms.txt", BOTLAR["Tarayıcı"], 20_000)
    s["llms_txt"] = d == 200 and "text/html" not in bas.get("content-type", "") and len(llms.strip()) > 20
    s["ana_sayfa"] = sayfa_incele(taban + "/")
    urun = ilk_urun(taban, ayar.get("urun_feed", ""))
    s["urun_sayfasi"] = sayfa_incele(urun) if urun else {}
    if not urun:
        s.setdefault("notlar", []).append("ürün feed'i okunamadı; ürün sayfası test edilmedi")
    haritalar = s["site_haritalari"] or [f"{taban}/sitemap.xml"]
    s["site_haritasi"] = []
    for h in haritalar[:3]:
        d, xml, _ = getir(h, BOTLAR["Googlebot"], 5_000_000)
        s["site_haritasi"].append({"adres": h, "durum": d, "adres_sayisi": len(re.findall(r"<loc>", xml)),
                                   "alt_harita": "<sitemapindex" in xml})

    sorun, uyari = [], []
    onemli_engel = [b for b in s["engellenen_botlar"] if b in ARAMA_ICIN_ONEMLI]
    if onemli_engel:
        sorun.append("robots.txt arama/cevap botlarını engelliyor: " + ", ".join(onemli_engel))
    egitim_engel = [b for b in s["engellenen_botlar"] if b not in ARAMA_ICIN_ONEMLI]
    if egitim_engel:
        uyari.append("robots.txt eğitim botlarını engelliyor (aramaya etkisi az): " + ", ".join(egitim_engel))
    if s["cloudflare_yonetimli"]:
        uyari.append("robots.txt'te Cloudflare'in yönettiği AI bloğu var (Cloudflare panelinden yönetiliyor)")
    veri_alcak = {}
    for ad, sy in (("ana sayfa", s["ana_sayfa"]), ("ürün sayfası", s["urun_sayfasi"])):
        if not sy:
            continue
        veri_alcak[ad] = sy["botlar"].get("Googlebot") == 200
        if sy.get("noindex") or "noindex" in sy.get("x_robots_tag", "").lower():
            sorun.append(f"{ad}: noindex")
        kapali = {b: k for b, k in sy["botlar"].items() if k != 200}
        if kapali and kapali.get("Tarayıcı"):
            # Normal tarayıcı da engelli → site, GitHub (bulut/veri merkezi) adreslerini engelliyor. OpenAI ve
            # diğer AI botları da bulut adreslerinden gelir; Cloudflare onları "doğrulanmış bot" olarak geçiriyor mu,
            # ancak Cloudflare panelinden (Security Events / AI Crawl Control) kesin görülür.
            uyari.append(f"{ad}: bulut sunucularından gelen istekler engelli (normal tarayıcı dahil: "
                         + ", ".join(f"{b}={k}" for b, k in kapali.items())
                         + ") — gerçek AI botlarının durumu Cloudflare panelinden doğrulanmalı")
        elif kapali:
            sorun.append(f"{ad} sadece bot kimliğiyle engelleniyor: " + ", ".join(f"{b}={k}" for b, k in kapali.items()))
    up = s["urun_sayfasi"]
    if up and not veri_alcak.get("ürün sayfası"):
        uyari.append("ürün sayfası okunamadığı için yapılandırılmış veri test EDİLEMEDİ")
    elif up and "Product" not in up.get("jsonld", []):
        sorun.append("ürün sayfasında Product yapılandırılmış verisi yok")
    if up and veri_alcak.get("ürün sayfası") and "Offer" not in up.get("jsonld", []) \
            and "AggregateOffer" not in up.get("jsonld", []):
        uyari.append("ürün sayfasında Offer (fiyat/stok) verisi yok")
    tum = set(s["ana_sayfa"].get("jsonld", [])) | set(up.get("jsonld", []) if up else [])
    if not any(veri_alcak.values()):
        pass  # sayfalar okunamadı; şema kontrolleri atlandı
    elif not tum & {"Organization", "OnlineStore", "LocalBusiness"}:
        uyari.append("Organization/OnlineStore verisi yok (marka kimliği)")
    if any(veri_alcak.values()) and not tum & {"MerchantReturnPolicy", "ShippingService", "OfferShippingDetails"}:
        uyari.append("kargo/iade politikası yapılandırılmış verisi yok")
    if not s["llms_txt"] and s["robots_durum"] == 200:
        uyari.append("llms.txt yok (Google kullanmıyor; diğer AI servisleri için zararsız ek)")
    if not any(h["durum"] == 200 and h["adres_sayisi"] for h in s["site_haritasi"]):
        (uyari if all(h["durum"] == 403 for h in s["site_haritasi"]) else sorun).append(
            "site haritası bulut adresinden açılmadı" if all(h["durum"] == 403 for h in s["site_haritasi"])
            else "site haritası açılmıyor veya boş")
    if not s["site_haritalari"] and s["robots_durum"] == 200:
        uyari.append("robots.txt'te Sitemap satırı yok")
    s["sorunlar"], s["uyarilar"] = sorun, uyari
    return s


def main() -> int:
    import ortak as o
    rapor = []
    for marka, ayar in o.markalar_yukle().items():
        if not ayar.get("site"):
            continue
        s = site_incele(marka, ayar)
        rapor.append(s)
        print(f"\n{'⚠️' if s['sorunlar'] else '✅'} {marka} {s['site']}")
        for x in s["sorunlar"]:
            print("  SORUN:", x)
        for x in s["uyarilar"]:
            print("  uyarı:", x)
        print("  engellenen:", s["engellenen_botlar"], "| özel kural:", s["ozel_kurali_olan_botlar"],
              "| cloudflare:", s["ana_sayfa"].get("cloudflare"), "| llms.txt:", s["llms_txt"])
        print("  ana sayfa botlar:", s["ana_sayfa"]["botlar"], "| jsonld:", s["ana_sayfa"].get("jsonld"))
        if s["urun_sayfasi"]:
            print("  ürün:", s["urun_sayfasi"]["adres"], s["urun_sayfasi"]["botlar"], "| jsonld:",
                  s["urun_sayfasi"].get("jsonld"), "| title:", s["urun_sayfasi"].get("title"))
        print("  site haritası:", s["site_haritasi"])
        print("  robots.txt:\n    " + "\n    ".join(s["robots_metni"].splitlines()[:40]))
    cikti = KOK / "calisma" / "veri" / "ai-erisim.json"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
