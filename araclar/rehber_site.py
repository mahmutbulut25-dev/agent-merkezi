"""Yapay zekâ ve arama motorları için marka REHBER siteleri (Cloudflare Pages, ayrı hesap; canlı sitelere dokunmaz).

Patron (13.12.2026): "canlı web sitelerine dokunmuyoruz, sunucuyu şişirmek istemiyorum", "yapay zeka çok önemli".
Kaynak: markanın Google Merchant feed'i (günde TEK okuma). Canlı siteye başka istek atılmaz.
Çıktı: rehber/<marka>/ klasörü (statik HTML) → GitHub iş akışı 'rehber-<marka>' dalına koyar → Cloudflare Pages yayınlar.

İçerik kuralları (CLAUDE.md): uydurma yok — her bilgi feed'den gelir; FİYAT YAZILMAZ (değişir, bloglarla aynı kural);
başka firmanın logosu/markası yok; Romence. Her ürün satırı mağazadaki ürün sayfasına bağlanır.
Kullanım: python3 araclar/rehber_site.py --marka ambalajshop [--cikti rehber]
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402
import urun_listesi as ul  # noqa: E402

# Pages proje adı → adres https://<proje>.pages.dev
SITELER = {
    "ambalajshop": {"proje": "ghid-ambalaje-horeca", "baslik": "Ghid ambalaje HoReCa",
                    "tema": "ambalaje de unică folosință pentru pizzerii, cofetării, cafenele, restaurante și catering",
                    # Search Console doğrulama kodları (herkese açık meta etiketi; gizli değil) — blog hesabında
                    "google": "kOrBOc-r5oIk5M31OOWbcofFZZQqBWUm1FWMBM5PgZ0"},  # novapakro@gmail.com
    "emmar": {"proje": "ghid-instalatii-scule", "baslik": "Ghid instalații sanitare, feronerie și scule",
              "tema": "instalații sanitare, fitinguri, robineți, feronerie, scule și grădină",
              "google": "PlrUVBOoEDsWrxmbNYOQNDoAJXSwPmZfP4Q2G_2ahV8"},  # kisisel-gmail
    "ferroshop": {"proje": "ghid-cadouri-petreceri", "baslik": "Ghid cadouri, Crăciun și petreceri",
                  "tema": "decorațiuni de Crăciun, cadouri, baloane, articole de petrecere și casă",
                  "google": "wsyaAEnCIz9bCildyZm8hvLcni9o-z3p51UB-7Y5wkY"},  # emmar-gmail
}
DETAY_GIZLE = {"gtin", "mpn", "durum", "google_kategori", "birim"}
ETIKET = {"olcu": "Dimensiune", "renk": "Culoare", "malzeme": "Material", "desen": "Model"}


def produs(n: int) -> str:
    return f"{n} produs" if n == 1 else f"{n} produse"
CSS = """body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:980px;margin:0 auto;padding:16px;
color:#1d2330;line-height:1.55}a{color:#0b5cad}h1{font-size:1.7rem;margin:.4em 0}h2{font-size:1.25rem;margin-top:1.6em}
table{border-collapse:collapse;width:100%;font-size:.95rem}th,td{border-bottom:1px solid #e3e6ea;padding:8px;
text-align:left;vertical-align:top}th{background:#f6f8fa}nav{font-size:.9rem;margin-bottom:8px}footer{margin-top:40px;
font-size:.85rem;color:#5b6472;border-top:1px solid #e3e6ea;padding-top:12px}ul.cat{columns:2;padding-left:18px}
.mic{color:#5b6472;font-size:.88rem}"""


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70] or "categorie"


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def kategori_adi(k: str) -> str:
    parcalar = [p.strip() for p in re.split(r">|/|\|", k or "") if p.strip()]
    return parcalar[-1] if parcalar else "Alte produse"


def sayfa(baslik: str, aciklama: str, govde: str, kanonik: str, jsonld: dict | list, site: dict, ayar: dict,
          md: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(baslik)}</title><meta name="description" content="{e(aciklama)}">
<link rel="canonical" href="{e(kanonik)}"><meta name="robots" content="index,follow,max-snippet:-1">
{f'<meta name="google-site-verification" content="{e(site["google"])}">' if site.get("google") else ""}
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
{f'<link rel="alternate" type="text/markdown" href="{e(md)}">' if md else ""}
<style>{CSS}</style></head><body>
<header><nav><a href="/">{e(site['baslik'])}</a> · <a href="{e(ayar['site'])}" rel="noopener">{e(ayar['ad'])}</a></nav></header>
<main><article>
{govde}
</article></main>
<footer>Ghid realizat de echipa {e(ayar['ad'])}. Informațiile despre produse (denumire, dimensiuni, cantitate pe
set) provin din catalogul {e(ayar['ad'])} și se actualizează zilnic. Prețul și stocul actual se văd pe pagina
fiecărui produs pe <a href="{e(ayar['site'])}">{e(ayar['ad'])}</a>.</footer>
</body></html>"""


def detaylar(u: dict) -> str:
    oz = [(k, v) for k, v in (u.get("ozellikler") or {}).items() if k not in DETAY_GIZLE and v][:4]
    return "; ".join(f"{e(ETIKET.get(k, k))}: {e(v)}" for k, v in oz)


def varyant_metni(u: dict) -> str:
    vs = [v["baslik"] for v in u.get("varyantlar", []) if v.get("stokta", True)]
    if len(vs) <= 1:
        return ""
    return "<br>".join(e(v) for v in vs[:8]) + (f"<br><span class=mic>+{len(vs) - 8} variante</span>" if len(vs) > 8 else "")


def kisa(t: str, n: int = 220) -> str:
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or "")).strip()
    return t if len(t) <= n else t[: t.rfind(" ", 0, n)] + "…"


BLOG_KANALLARI = {"blogger", "wordpress", "tumblr"}
# Rehber siteleri yapay zekâ için var: arama ve yapay zekâ botlarına robots.txt'de AÇIK izin (agentic-seo denetimi, 19.12.2026)
AI_BOTLARI = ["OAI-SearchBot", "ChatGPT-User", "GPTBot", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
              "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "Googlebot", "DuckAssistBot",
              "MistralAI-User", "CCBot"]
INDEXNOW_ANAHTAR = "agentmerkezirehber2026ghid"  # herkese açık IndexNow doğrulama anahtarı (gizli değil; sitede /<anahtar>.txt)


def blog_yazilari(marka: str) -> list[dict]:
    """Markanın dış bloglarında yayınlanmış yazılar (hafiza/dagitim/yayinlar.jsonl) — en yeniler önce, tekrarsız."""
    yol = o.HAFIZA / "dagitim" / "yayinlar.jsonl"
    if not yol.exists():
        return []
    gorulen, out = set(), []
    for satir in reversed(yol.read_text(encoding="utf-8").splitlines()):
        try:
            y = json.loads(satir)
        except ValueError:
            continue
        url = str(y.get("url") or "")
        if y.get("marka") != marka or y.get("kanal") not in BLOG_KANALLARI or not url.startswith("https://") or url in gorulen:
            continue
        gorulen.add(url)
        out.append({"baslik": y.get("baslik", ""), "url": url, "ozet": kisa(y.get("ozet", ""), 200)})
    return out


def _kelimeler(t: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", slug(t).replace("-", " ")) if len(w) > 3}


def ilgili_yazilar(ad: str, liste: list[dict], yazilar: list[dict], n: int = 4) -> list[dict]:
    """Kategori adı + ürün başlıklarıyla en çok kelime paylaşan blog yazıları."""
    kat = _kelimeler(ad)
    urun = set().union(*(_kelimeler(u["baslik"]) for u in liste[:40])) if liste else set()
    puanli = []
    for y in yazilar:
        k = _kelimeler(y["baslik"])
        p = 3 * len(k & kat) + len(k & urun)
        if p >= 3:
            puanli.append((p, y))
    return [y for _, y in sorted(puanli, key=lambda x: -x[0])[:n]]


def yazilar_html(yazilar: list[dict], baslik: str = "Ghiduri utile") -> str:
    if not yazilar:
        return ""
    return (f"<h2>{e(baslik)}</h2><ul>" + "".join(
        f"<li><a href=\"{e(y['url'])}\">{e(y['baslik'])}</a><div class=mic>{e(y['ozet'])}</div></li>" for y in yazilar)
        + "</ul>")


def kategori_md(ad: str, liste: list[dict], ayar: dict) -> str:
    """Kategori sayfasının Markdown sürümü (yapay zekâ ajanları HTML yerine bunu okur)."""
    b = [f"# {ad}", "", f"Produse din categoria „{ad}” pe [{ayar['ad']}]({ayar['site']}) — fără prețuri; prețul și stocul "
         "actual sunt pe pagina fiecărui produs. Livrare în toată România.", ""]
    for u in liste:
        vs = [v["baslik"] for v in u.get("varyantlar", []) if v.get("stokta", True)]
        dt = html.unescape(detaylar(u))
        b.append(f"- [{u['baslik']}]({u['link']}): {kisa(u['aciklama'], 300)}"
                 + (f" Variante: {'; '.join(vs[:10])}." if len(vs) > 1 else "") + (f" Detalii: {dt}." if dt else ""))
    return "\n".join(b) + "\n"


STOK_ESLE = {"in stock": "in_stock", "in_stock": "in_stock", "out of stock": "out_of_stock", "out_of_stock": "out_of_stock",
             "preorder": "pre_order", "pre_order": "pre_order", "backorder": "backorder"}


def chatgpt_feed(urunler: list[dict], ayar: dict) -> list[dict]:
    """OpenAI Product Feed Spec (developers.openai.com/commerce/specs/feed) satırları — Google Merchant feed'inin aynısı,
    sadece alan adları dönüştürülür; hiçbir bilgi uydurulmaz. Fiyat feed'den 'tutar PARA' biçiminde aynen gelir.
    ChatGPT'ye GÖNDERİLMEZ: başvuru (chatgpt.com/merchants) patron kararıdır. Sadece hazır dosya rehber sitesinde durur."""
    gruplar: dict[str, int] = {}
    for u in urunler:
        g = ul.ana_link(u["link"])
        gruplar[g] = gruplar.get(g, 0) + 1
    out = []
    for u in urunler:
        fiyat = (u.get("fiyat") or "").strip()
        if not (u.get("id") and fiyat and re.match(r"^\d+(?:[.,]\d+)?\s+[A-Z]{3}$", fiyat)):
            continue  # zorunlu alan eksik/biçim belirsiz → o ürün atlanır (uydurma yok)
        g = ul.ana_link(u["link"])
        r = {"item_id": u["id"], "title": u["baslik"][:150],
             "description": kisa(u.get("aciklama_tam") or u.get("aciklama") or u["baslik"], 5000),
             "url": u["link"], "brand": u.get("marka") or ayar["ad"], "seller_name": ayar["ad"],
             "image_url": u["foto"], "availability": STOK_ESLE.get((u.get("stok") or "").lower(), "unknown"),
             "price": fiyat.replace(",", "."), "target_countries": ["RO"], "store_country": "RO"}
        ek = [f for f in u.get("ek_fotolar") or [] if f.startswith("https://")]
        if ek:
            r["additional_image_urls"] = ek
        if gruplar[g] > 1:
            r["group_id"] = slug(g)[:70]
            r["listing_has_variations"] = True
            oz = u.get("ozellikler") or {}
            vd = {ETIKET.get(k, k): v for k, v in oz.items() if k in ("olcu", "renk", "malzeme", "desen") and v}
            r["variant_dict"] = vd or {"Variantă": u["baslik"][:80]}
        gt = (u.get("ozellikler") or {}).get("gtin")
        if gt:
            r["gtin"] = gt
        out.append(r)
    return out


def olustur(marka: str, cikti: Path) -> dict:
    ayar = o.markalar_yukle()[marka]
    site = SITELER[marka]
    taban = f"https://{site['proje']}.pages.dev"
    urunler = ul.feed_indir(ayar["urun_feed"])
    haric = ayar.get("haric_kelimeler") or []
    urunler = [u for u in urunler if ul.stokta_mi(u) and not (haric and ul._iceriyor(u, haric))]
    katalog = ul.katalog_olustur(urunler)
    chatgpt_satirlari = chatgpt_feed(urunler, ayar)
    gruplar: dict[str, list[dict]] = {}
    for u in katalog.values():
        gruplar.setdefault(kategori_adi(u["kategori"]), []).append(u)
    gruplar = {k: sorted(v, key=lambda x: x["baslik"].lower()) for k, v in gruplar.items() if v}
    sirali = sorted(gruplar.items(), key=lambda kv: (-len(kv[1]), kv[0].lower()))
    if cikti.exists():  # silinen kategoriler eski sayfa olarak kalmasın
        import shutil
        shutil.rmtree(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    yazilar = blog_yazilari(marka)
    adresler = [taban + "/"]
    llms_full = [f"# {site['baslik']} — {ayar['ad']}", "",
                 f"> Lista completă a produselor {ayar['ad']} ({site['tema']}), fără prețuri. "
                 f"Prețul și stocul actual: pe pagina fiecărui produs pe {ayar['site']}.", ""]
    for ad, liste in sirali:
        s = slug(ad)
        url = f"{taban}/{s}/"
        adresler.append(url)
        satirlar = []
        for u in liste:
            satirlar.append(f"<tr><td><a href=\"{e(u['link'])}\">{e(u['baslik'])}</a><div class=mic>{e(kisa(u['aciklama']))}</div>"
                            f"</td><td>{varyant_metni(u)}</td><td>{detaylar(u)}</td></tr>")
        govde = (f"<h1>{e(ad)}: listă de produse și ghid de alegere</h1>"
                 f"<p>Pe această pagină găsești {'produsul' if len(liste) == 1 else 'toate cele ' + str(len(liste)) + ' produse'} din categoria „{e(ad)}” disponibile pe "
                 f"<a href=\"{e(ayar['site'])}\">{e(ayar['ad'])}</a>, cu variantele (dimensiuni, cantitate pe set) și "
                 f"detaliile din fișa fiecărui produs. Livrare în toată România.</p>"
                 f"<table><thead><tr><th>Produs</th><th>Variante</th><th>Detalii</th></tr></thead><tbody>"
                 + "".join(satirlar) + "</tbody></table>"
                 + yazilar_html(ilgili_yazilar(ad, liste, yazilar)))
        jsonld = {"@context": "https://schema.org", "@type": "ItemList", "name": ad, "numberOfItems": len(liste),
                  "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": u["link"], "name": u["baslik"]}
                                      for i, u in enumerate(liste[:100])]}
        (cikti / s).mkdir(parents=True, exist_ok=True)
        (cikti / s / "index.html").write_text(
            sayfa(f"{ad} — {site['baslik']} | {ayar['ad']}",
                  f"{ad}: {produs(len(liste))} {ayar['ad']} cu dimensiuni, cantitate pe set și detalii. Livrare în toată România.",
                  govde, url, jsonld, site, ayar, md=url + "index.md"), encoding="utf-8")
        (cikti / s / "index.md").write_text(kategori_md(ad, liste, ayar), encoding="utf-8")
        llms_full += [f"## {ad}", ""]
        for u in liste:
            vs = [v["baslik"] for v in u.get("varyantlar", []) if v.get("stokta", True)]
            ek = f" Variante: {'; '.join(vs[:10])}." if len(vs) > 1 else ""
            dt = detaylar(u)
            llms_full.append(f"- [{u['baslik']}]({u['link']}): {kisa(u['aciklama'], 300)}{ek}"
                             + (f" Detalii: {html.unescape(dt)}." if dt else ""))
        llms_full.append("")
    hesap = False
    if marka == "ambalajshop":  # müşteriyi siparişe götüren hesaplayıcı (23.12.2026); hata rehberi durdurmaz
        try:
            import hesaplayici
            hesap = hesaplayici.olustur(urunler, cikti, taban)
        except Exception as x:  # noqa: BLE001
            print(f"⚠️ hesaplayıcı üretilemedi: {x}", file=sys.stderr)
        if hesap:
            adresler.append(f"{taban}/calculator/")
    liste_html = "".join(f"<li><a href=\"/{slug(ad)}/\">{e(ad)}</a> <span class=mic>({len(l)})</span></li>" for ad, l in sirali)
    toplam = sum(len(l) for _, l in sirali)
    govde = (f"<h1>{e(site['baslik'])}</h1><p>Ghid practic pentru {e(site['tema'])}: {produs(toplam)} în "
             f"{len(sirali)} categorii, cu variantele și detaliile din catalogul "
             f"<a href=\"{e(ayar['site'])}\">{e(ayar['ad'])}</a>. Fiecare produs are legătură directă către pagina lui din "
             f"magazin, unde găsești prețul și stocul actual.</p>"
             + ('<p><a href="/calculator/"><strong>Calculator: cât te costă ambalajul pe comandă</strong></a></p>' if hesap else "")
             + f"<h2>Categorii</h2><ul class=cat>{liste_html}</ul>"
             + yazilar_html(yazilar[:12], "Ghiduri și sfaturi recente"))
    org = {"@context": "https://schema.org", "@type": "WebSite", "name": site["baslik"], "url": taban + "/",
           "publisher": {"@type": "Organization", "name": ayar["ad"], "url": ayar["site"]}}
    (cikti / "index.html").write_text(sayfa(f"{site['baslik']} | {ayar['ad']}",
                                            f"{site['baslik']}: {produs(toplam)} {ayar['ad']} în {len(sirali)} categorii.",
                                            govde, taban + "/", org, site, ayar), encoding="utf-8")
    (cikti / "robots.txt").write_text(
        "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTLARI) + "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {taban}/sitemap.xml\n", encoding="utf-8")
    (cikti / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{e(a)}</loc></url>\n" for a in adresler)
        + "</urlset>\n", encoding="utf-8")
    llms = [f"# {site['baslik']} — {ayar['ad']}", "", f"> Ghid pentru {site['tema']}. Produsele se comandă pe "
            f"{ayar['site']} (livrare în toată România).", "", "## Categorii", ""]
    llms += [f"- [{ad}]({taban}/{slug(ad)}/): {produs(len(l))}" for ad, l in sirali]
    if hesap:
        llms += ["", "## Calculator", "", f"- [Calculator ambalaje HoReCa]({taban}/calculator/): necesar lunar și cost pe comandă"]
    if yazilar:
        llms += ["", "## Ghiduri", ""] + [f"- [{y['baslik']}]({y['url']})" for y in yazilar[:30]]
    llms += ["", "## Optional", "", f"- [Lista completă a produselor]({taban}/llms-full.txt)"]
    (cikti / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
    (cikti / "llms-full.txt").write_text("\n".join(llms_full) + "\n", encoding="utf-8")
    (cikti / "chatgpt-feed.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in chatgpt_satirlari), encoding="utf-8")
    (cikti / f"{INDEXNOW_ANAHTAR}.txt").write_text(INDEXNOW_ANAHTAR, encoding="utf-8")
    (cikti / "_headers").write_text("/*\n  X-Robots-Tag: index, follow\n", encoding="utf-8")
    return {"marka": marka, "adres": taban, "kategori": len(sirali), "urun": toplam, "sayfa": len(adresler),
            "chatgpt_feed": len(chatgpt_satirlari),
            "blog_yazisi": len(yazilar), "adresler": adresler}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--marka", required=True, choices=list(SITELER))
    ap.add_argument("--cikti", default="rehber")
    a = ap.parse_args()
    s = olustur(a.marka, Path(a.cikti) / a.marka)
    (Path(a.cikti) / f"{a.marka}-adresler.txt").write_text("\n".join(s.pop("adresler")) + "\n", encoding="utf-8")
    print(json.dumps(s, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
