#!/usr/bin/env python3
"""YouTube Shorts üretici (AmbalajShop) — gerçek ürün fotoğraflarından 1080x1920 dikey video.

Ne yapar:
  1. Markanın canlı ürün feed'ini okur (config/markalar.json → urun_feed), stokta olan ürünleri alır,
     "haric_kelimeler"i çıkarır, daha önce video yapılmış ürünleri (hafiza/youtube/yuklenenler.md) atlar.
  2. Öncelik kelimelerine (ör. pizza) uyan bir ürün seçer, ürünün GERÇEK fotoğraflarını indirir.
  3. 3 sahneli (~18 sn) sessiz bir video yapar: soru → ürün adı → "Detalii pe ambalajshop.ro".
     Yazılar sadece ürün başlığından ve sabit, doğru cümlelerden gelir: FİYAT YOK, uydurma iddia YOK.
  4. calisma/cikti/shorts/ altına <ad>.mp4 + <ad>.json (YouTube başlığı/açıklaması) yazar.

Kullanım: python3 araclar/shorts_uret.py --marka ambalajshop --oncelik pizza --oncelik hartie [--blog URL]
Anahtar/jeton kullanmaz.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import unicodedata
from pathlib import Path

import requests
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402
import urun_listesi as ul  # noqa: E402
import shorts_video as sv  # noqa: E402

KAYIT = o.HAFIZA / "youtube" / "yuklenenler.md"
CIKTI = o.CALISMA / "cikti" / "shorts"
UA = "Mozilla/5.0 (compatible; AgentMerkezi/1.0; +https://github.com)"

# (aranacak kelimeler, kanca sorusu, merak cümlesi) — ilk eşleşen kullanılır.
# Hepsi SORU veya davet: sayı, fiyat, "en iyi", "kanıtlanmış" gibi doğrulanamayan iddia YOK.
SORULAR = [
    (("inaltator", "tripod"), "Ți s-a lipit pizza de capacul cutiei?", "Uite un mic ajutor pentru livrare"),
    (("hartie", "hârtie"), "Ce pui sub pizza în cutie?", "Detaliul pe care clientul îl observă"),
    (("pizza",), "Ce vede clientul când deschide cutia?", "Uite o variantă pentru pizzeria ta"),
    (("caserol",), "În ce trimiți mâncarea la pachet?", "Uite o variantă pentru take-away"),
    (("pahar",), "În ce servești cafeaua la pachet?", "Uite o variantă pentru cafenea"),
    (("tort", "prajitur", "prăjitur", "cofetar", "cofetăr", "patiser"),
     "Cum ambalezi prăjiturile pentru client?", "Uite o variantă pentru cofetărie"),
    (("burger", "hamburger"), "În ce livrezi burgerii?", "Uite o variantă pentru fast-food"),
    (("punga", "pungă", "pungi", "sacos", "sacoș"), "Cum pleacă clientul cu comanda?", "Uite o variantă pentru magazin"),
]
SORU_VARSAYILAN = ("Ce ambalaj folosești în localul tău?", "Uite o variantă pentru HoReCa")


def sade(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", t.lower()) if not unicodedata.combining(c))


def soru_bul(baslik: str) -> tuple[str, str]:
    s = sade(baslik)
    try:  # hikâye türleriyle aynı mantık (ürün ile soru çelişmesin)
        import shorts_hikaye as sh
        tur = sh.tur_bul(s)
        merak = {"cutie_pizza": "Uite o variantă pentru pizzeria ta", "inaltator": "Uite un mic ajutor pentru livrare",
                 "hartie_pizza": "Detaliul pe care clientul îl observă"}.get(tur, "Uite o variantă pentru afacerea ta")
        return sh.SORU[tur], merak
    except Exception:  # noqa: BLE001
        pass
    for kelimeler, soru, merak in SORULAR:
        if any(sade(k) in s for k in kelimeler):
            return soru, merak
    return SORU_VARSAYILAN


def yapilanlar() -> set[str]:
    if not KAYIT.exists():
        return set()
    return {ul.ana_link(u) for u in re.findall(r"https://[^\s|)]+", KAYIT.read_text(encoding="utf-8"))}


# Günde 10 video: saat başı görev hep aynı (pizza) öncelik listesini gönderir. Çeşitlilik için gün içinde
# yayınlanan video sayısına göre gruplar sırayla döner: pizza → kafe/take-away → diğer ürünler.
DONGU_GRUPLARI = [
    ["cutie pizza", "pizza", "inaltator", "hartie"],
    ["pahar", "caserola", "capac", "cutie burger", "salata"],
    ["tort", "prajitura", "punga", "sacose", "oua", "folie", "tavita"],
]


def bugun_yuklenen() -> int:
    from datetime import date
    if not KAYIT.exists():
        return 0
    bugun = date.today().isoformat()
    return sum(1 for satir in KAYIT.read_text(encoding="utf-8").splitlines()
               if satir.startswith(f"| {bugun} |") and "REDDEDİLDİ" not in satir and "youtube.com/shorts/" in satir)


def oncelik_dondur(oncelik: list[str]) -> list[str]:
    if not oncelik or oncelik[0] != DONGU_GRUPLARI[0][0]:
        return oncelik  # özel öncelik verilmişse dokunma
    grup = DONGU_GRUPLARI[bugun_yuklenen() % len(DONGU_GRUPLARI)]
    print(f"öncelik grubu (gün içi sıra): {', '.join(grup)}")
    return grup + [k for k in oncelik if k not in grup]


def populer_linkler(marka: str) -> list[str]:
    """Talep sinyali: reklam/sepet/sipariş verisinden çıkarılmış, en çok tercih edilen ürünler (sırayla).
    Dosya: hafiza/talep/populer-<marka>.json → {"kaynak": "...", "tarih": "...", "urunler": ["<ürün linki>", ...]}
    Patron talimatı (10 Aralık 2026): videolar en çok tercih edilen ürünlerden yapılsın. Dosya yoksa eski sıra."""
    p = o.HAFIZA / "talep" / f"populer-{marka}.json"
    try:
        return [ul.ana_link(x) for x in json.loads(p.read_text(encoding="utf-8")).get("urunler", [])]
    except Exception:  # noqa: BLE001
        return []


def aile(baslik: str) -> str:
    """Ürün ailesi: adın ilk iki anlamlı kelimesi ("Lacat 38mm" → "lacat", "Beteală pentru brad roșie" → "beteala pentru")."""
    k = [w for w in re.findall(r"[a-z]+", sade(baslik)) if len(w) > 2]
    return " ".join(k[:2])


def urun_sec(urunler: list[dict], marka_ayar: dict, oncelik: list[str], haric: set[str],
             haric_aile: set[str] | None = None, cesit_sira: int | None = None) -> dict | None:
    haric_k = [sade(k) for k in marka_ayar.get("haric_kelimeler", [])]
    haric_aile = haric_aile or set()
    adaylar, gorulen = [], set()
    for u in urunler:
        link = ul.ana_link(u["link"])
        metin = sade(f"{u['baslik']} {u.get('kategori', '')}")
        if link in gorulen or link in haric or not ul.stokta_mi(u) or any(k in metin for k in haric_k):
            continue
        if ul.sezon_disi(u, marka_ayar.get("sezon_disi_kelimeler") or []):  # ör. FerroShop: Crăciun bitti (21.12.2026)
            continue
        if aile(u["baslik"]) in haric_aile:
            continue
        gorulen.add(link)
        adaylar.append(u)
    if cesit_sira is not None and adaylar:
        # Emmar/FerroShop (11.12.2026: 6 asma kilit, 4 aynı simli süs çıktı): her video farklı ÜST KATEGORİDEN;
        # kategori sırası günden güne kayar, kategori içinde önce öncelik kelimesi, sonra ilk ürün.
        kategoriler = [k for k, _ in __import__("collections").Counter(
            (u.get("kategori") or "").split(">")[0].strip() for u in adaylar).most_common()]
        from datetime import date
        kat = kategoriler[(date.today().toordinal() * 5 + cesit_sira) % len(kategoriler)]
        icinde = [u for u in adaylar if (u.get("kategori") or "").split(">")[0].strip() == kat]
        for kelime in oncelik:
            for u in icinde:
                if sade(kelime) in sade(u["baslik"]):
                    return u
        return icinde[(date.today().toordinal() + cesit_sira * 7) % len(icinde)]
    populer = populer_linkler(MB.get("kod", "ambalajshop"))
    if populer:  # en çok tercih edilen ürünler önce (sıra korunur), grup çeşitliliği için öncelik kelimesiyle eşleşen
        sira = {link: i for i, link in enumerate(populer)}
        tercih = sorted((u for u in adaylar if ul.ana_link(u["link"]) in sira), key=lambda u: sira[ul.ana_link(u["link"])])
        for kelime in oncelik:
            for u in tercih:
                if sade(kelime) in sade(u["baslik"]):
                    return u
        if tercih:
            return tercih[0]
    for kelime in oncelik:
        for u in adaylar:
            if sade(kelime) in sade(u["baslik"]):
                return u
    return adaylar[0] if adaylar else None


def foto_indir(url: str) -> Image.Image:
    r = requests.get(url, timeout=60, headers={"User-Agent": UA})
    r.raise_for_status()
    im = Image.open(io.BytesIO(r.content))
    im = ImageOps.exif_transpose(im).convert("RGBA")
    arka = Image.new("RGBA", im.size, (255, 255, 255, 255))
    return Image.alpha_composite(arka, im).convert("RGB")


def detay(foto: Image.Image, oran: float = 0.6) -> Image.Image:
    """Fotoğrafın ortasından yakın plan (detay çekimi hissi)."""
    w, h = foto.size
    cw, ch = int(w * oran), int(h * oran)
    return foto.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2))


STOK = o.KOK / "config" / "stok-video.json"
MIXKIT = "https://mixkit.co"


def lisans_serbest_mi(sayfa: str) -> bool:
    """Klibin Mixkit sayfasında 'Free License' yazıyor ve 'Restricted' yazmıyorsa True."""
    try:
        r = requests.get(MIXKIT + sayfa, timeout=30, headers={"User-Agent": UA})
        if r.status_code != 200:
            return False
        metin = r.text.lower()
        return "restricted license" not in metin and "free license" in metin
    except requests.RequestException:
        return False


def klipler_hazirla(baslik: str, rnd, hedef: Path) -> list[Path | None]:
    """Ürüne uygun kategorilerden sahne başına bir lisanslı stok klip indirir (bulunamazsa None)."""
    if not STOK.exists():
        return [None] * 5
    st = json.loads(STOK.read_text(encoding="utf-8"))
    s = sade(baslik)
    plan = next((k["sahneler"] for k in st["urun_kategorisi"] if any(w in s for w in k["kelimeler"])),
                st["varsayilan_sahneler"])
    kullanilan, sonuc = set(), []
    for kat in plan:
        adaylar = [c for c in st["kategoriler"].get(kat, []) if c["id"] not in kullanilan]
        rnd.shuffle(adaylar)
        yol = None
        for c in adaylar[:4]:
            if not lisans_serbest_mi(c["sayfa"]):
                print(f"klip atlandı (lisans doğrulanamadı): {c['id']}")
                continue
            try:
                r = requests.get(f"https://assets.mixkit.co/videos/{c['id']}/{c['id']}-720.mp4",
                                 timeout=90, headers={"User-Agent": UA})
                r.raise_for_status()
            except requests.RequestException as e:
                print(f"klip indirilemedi: {c['id']} ({e})")
                continue
            yol = hedef / f"klip-{c['id']}.mp4"
            yol.write_bytes(r.content)
            kullanilan.add(c["id"])
            print(f"klip: {kat} → {c['id']} (Mixkit Free License)")
            break
        sonuc.append(yol)
    return sonuc


LOGO_YEDEK = o.KOK / "agents" / "sosyal-medya" / "referans" / "logo-ambalajshop-yedek.png"

# Markaya göre sabit bilgiler (patron kararı: AmbalajShop günde 10, Emmar ve FerroShop günde 1 video).
MARKA_BILGI = {
    "ambalajshop": {"ad": "AmbalajShop.ro", "site": "ambalajshop.ro", "okunus": "ambalajshop punct ro",
                    "slogan": "AmbalajShop.ro – ambalaje pentru HoReCa în România.", "etiket": "#ambalaje #horeca",
                    "kayit": "yuklenenler.md", "kitle": "HoReCa ambalaj satıcısı"},
    # 11.12.2026: Emmar ile FerroShop'un ürünleri yer değiştirdi (emmar.ro tesisat/hırdavat, ferroshop.ro Noel/hediye/parti).
    "emmar": {"ad": "Emmar.ro", "site": "emmar.ro", "okunus": "emmar punct ro",
              "slogan": "Emmar.ro – scule, feronerie și instalații sanitare în România.",
              "etiket": "#emmar #instalatii #bricolaj", "kayit": "yuklenenler-emmar.md",
              "kitle": "tesisat, hırdavat ve el aletleri satıcısı"},
    "ferroshop": {"ad": "FerroShop.ro", "site": "ferroshop.ro", "okunus": "ferroshop punct ro",
                  # 29.12.2026: #craciun sabit etiketten çıktı (Aralık'ta sezon_diyez.py zaten ekliyor; Noel sonrası/doğum günü
                  # ürününde kontrol ajanı "ilgisiz #craciun" diye reddediyordu)
                  "slogan": "FerroShop.ro – cadouri, baloane și petreceri în România.",
                  "etiket": "#ferroshop #cadouri", "kayit": "yuklenenler-ferroshop.md",
                  "kitle": "B2C: Crăciun, cadouri, petrecere ve ev ürünleri satıcısı"},
}
MB = dict(MARKA_BILGI["ambalajshop"], kod="ambalajshop")


def logo_al(site: str, marka: str = "ambalajshop") -> Image.Image | None:
    """Sitenin kendi logosunu indirir (img src/alt içinde 'logo'); olmazsa depodaki yedek logo."""
    try:
        r = requests.get(site, timeout=30, headers={"User-Agent": UA})
        for m in re.finditer(r"<img[^>]+>", r.text, flags=re.I):
            etiket = m.group(0)
            if "logo" not in etiket.lower():
                continue
            src = re.search(r'src=["\']([^"\']+)', etiket)
            if not src or src.group(1).lower().endswith(".svg"):
                continue
            url = requests.compat.urljoin(site, src.group(1))
            im = Image.open(io.BytesIO(requests.get(url, timeout=30, headers={"User-Agent": UA}).content))
            if im.width >= 150:
                print(f"logo: {url}")
                bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
                return Image.alpha_composite(bg, im.convert("RGBA")).convert("RGB")
    except Exception as e:  # noqa: BLE001
        print(f"site logosu alınamadı: {e}")
    yedek = LOGO_YEDEK.parent / f"logo-{marka}-yedek.png"
    print(f"logo: yedek ({yedek.name})")
    return Image.open(yedek).convert("RGB") if yedek.exists() else None


BLOG_ARG: list[str] = []
BLOG_KELIMELERI = {
    "cutie_pizza": ("pizza", "cutii", "cutie"), "inaltator": ("pizza",), "hartie_pizza": ("hartie", "pizza"),
    "pahar": ("pahar", "cafea"), "caserola": ("caserol", "take-away", "livrare"),
    "cofetarie": ("cofetar", "prajitur", "tort"), "punga": ("pung", "sacos"), "oua": ("oua",), "implicit": (),
}


def blog_uyumlu_mu(tur: str, blog: str) -> bool:
    """Açıklamadaki blog linki ürünle aynı konuda mı? Değilse link konmaz (izleyiciyi yanıltmasın)."""
    k = BLOG_KELIMELERI.get(tur, ())
    return bool(blog) and any(x in blog.lower() for x in k)


_SARKAN = {"de", "cu", "si", "și", "şi", "pentru", "ptr", "din", "la", "in", "în", "pe", "x", "×", "sau", "și/sau"}


def _sarkani_at(b: str) -> str:
    """Sonda yarım kalan ölçü/bağlaç bırakma: "..., 21 ×", "... Color 10", "... cu" gibi."""
    k = b.split()
    while len(k) > 1 and (k[-1].lower() in _SARKAN or re.fullmatch(r"[\d.,×x*/+-]+", k[-1])):
        k.pop()
    return " ".join(k)


def temiz_ad(baslik: str, n: int = 70) -> str:
    """Ekran için ürün adı: ilk ayraçtan önce; uzunsa önce virgül bölümlerinde (", " + harf) keser, yetmezse
    kelime sınırında keser; sonda / , - veya yarım ölçü/bağlaç kalmaz. Kısaysa olduğu gibi kalır
    (ör. "pentru 10, 12 sau 15 Ouă" bölünmez — kontrol ajanı yakalamıştı)."""
    b = re.split(r"\s[—–-]\s", baslik)[0].strip()
    # model kodları "325l", "680/325l", "100L" litre gibi okunuyor (kontrol ajanı 26.12): hacim cc/ml ile yazılıysa at
    if re.search(r"\d\s*(cc|ml)\b", b, re.I):
        b = re.sub(r"\s*\b\d+\s*/\s*\d+\s*[lL]\b|\s*\b\d+[lL]\b", "", b).strip()
    if len(b) > n:
        parcalar = re.split(r",\s+(?=[^\d\s])", b)
        sec = parcalar[0]
        for p in parcalar[1:]:
            if len(sec) + 2 + len(p) > n:
                break
            sec += ", " + p
        b = sec if len(sec) <= n else sec[:n].rsplit(" ", 1)[0]
        b = _sarkani_at(b.rstrip(" ,/-–—;:"))  # sadece KESİLEN adda sarkan ölçü/bağlaç atılır
        # yarım kalan "Capac Vândut [Separat]" anlamı bozar ("kapak satıldı") → kesilen adda tamamen at
        b = re.sub(r"[,\s]*\b(cu\s+)?capac(ul)?(\s+v[âa]ndut)?(\s+separat)?\s*$", "", b, flags=re.I)
    return b.rstrip(" ,/-–—;:")


_OLCU = re.compile(r"(?:[ØøΦ]\s*)?[\d.,]+(?:\s*[–-]\s*[\d.,]+)?\s*(?:cm|mm|m|ml|l|kg|g)?"
                   r"(?:\s*[×x]\s*[\d.,]+\s*(?:cm|mm|m)?)*", re.I)


def kisa_ad(baslik: str) -> str:
    """Seslendirme/başlık için kısa ürün adı (en fazla ~55 karakter), parantez öncesi.
    Uzun adlarda (FerroShop: "..., roșie, 14 cm × 2 m – pachet 10") sondaki ölçü bölümleri atılır; ölçü kalırsa
    sayı ile birimi bölünmez boşlukla bağlanır ki son kartta "2" ve "m" ayrı satıra düşmesin (kontrol ajanı yakaladı)."""
    b = temiz_ad(re.split(r"\(", baslik)[0], 55)
    parcalar = re.split(r",\s+", b)
    while len(parcalar) > 1 and len(b) > 34 and _OLCU.fullmatch(parcalar[-1].strip()):
        parcalar.pop()
        b = ", ".join(parcalar)
    b = re.sub(r"(\d)\s+(cm|mm|m|ml|l|kg|g|buc|bucăți)\b", "\\1\u00a0\\2", b)
    return re.sub(r"\s+([×x])\s+(?=\d)", "\u00a0\\1\u00a0", b)


def hikaye_sahneleri(u: dict, fotolar: list, soru: str, son_yazi: str, gecici: Path,
                     logo: Image.Image | None = None) -> tuple[list, dict]:
    """ChatGPT çizgi film sahneleri + Romence seslendirme. Döner: (sv.Sahne listesi, bilgi)."""
    import shorts_hikaye as sh
    import seslendirme as ss
    tur = sh.tur_bul(sade(u["baslik"]), MB["kod"])
    soru = sh.SORU[tur]
    bilgi_blog = blog_uyumlu_mu(tur, BLOG_ARG[0]) if BLOG_ARG else True
    plan = tur
    senaryo = sh.senaryo_yaz(u, MB["ad"], MB["kitle"], tur)  # ürüne özel (şablon ürünle çelişmesin)
    if senaryo:
        soru, plan = senaryo
        print(f"senaryo: ürüne özel — {soru}")
    ham = sh.sahneleri_uret(plan, fotolar[0], gecici)
    alanlar = {"soru": soru, "urun": temiz_ad(u["baslik"]),
               "urun_kisa": kisa_ad(u["baslik"]), "site": MB["site"], "site_okunus": MB["okunus"]}
    sahneler, ses_var, yazilar, sesler = [], True, [], []
    for i, (gorsel, ust, alt, ses_metni, kaynak) in enumerate(ham):
        ust, alt, ses_metni = ust.format(**alanlar), alt.format(**alanlar), ses_metni.format(**alanlar)
        if kaynak == "final":
            ust = alanlar["urun_kisa"]
        yazilar.append(" / ".join(x for x in (ust, alt) if x))
        sesler.append(ses_metni)
        ses = None
        try:
            ses = ss.seslendir(ses_metni, gecici)
        except Exception as e:  # noqa: BLE001
            ses_var = False
            print(f"seslendirme yapılamadı (sahne {i + 1}): {e}")
        sure = max(2.4, (len(ses) / sv.SR if ses is not None else 0) + (0.55 if i == 0 else 0.75))
        vurgu = ""
        if i == 0:
            vurgu = next((k for k in ("pizza", "pizzei", "cutia", "cafeaua", "prăjiturile", "comanda", "mâncarea",
                                      "capacul")
                          if k in [w.strip("?!.,").lower() for w in ust.split()]), "")
        if gorsel is not None:  # kontrol için sahne görselini de bırak
            gorsel.save(gecici.parent / f"sahne-{i + 1}.jpg", quality=85)
        if kaynak == "final":  # ürünün GERÇEK fotoğrafı, tamamı görünür + logo
            sahneler.append(sv.Sahne("final", fotolar[0], ust, alt=alt, sure=max(sure, 3.2), ses=ses, logo=logo,
                                     marka_ad=MB["ad"], altyazi=ses_metni.replace(alanlar["site_okunus"], alanlar["site"]) if ses is not None else ""))
            continue
        sahneler.append(sv.Sahne("tam", gorsel if gorsel is not None else fotolar[0], ust, alt=alt, vurgu=vurgu,
                                 sure=sure, ses=ses, marka_ad=MB["ad"],
                                 altyazi=ses_metni.replace(alanlar["site_okunus"], alanlar["site"]) if ses is not None else ""))
    bilgi = {"tur": tur, "kaynaklar": [h[4] for h in ham], "seslendirme": ses_var, "blog_uyumlu": bilgi_blog,
             "yazilar": yazilar, "sesler": sesler, "soru": soru,
             "yapay_zeka": any(h[4] == "chatgpt" for h in ham)}
    return sahneler, bilgi


def kisalt(t: str, n: int) -> str:
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--marka", default="ambalajshop")
    p.add_argument("--oncelik", action="append", default=[])
    p.add_argument("--blog", default="", help="İlgili blog yazısının adresi (açıklamaya eklenir)")
    p.add_argument("--klasor", default="", help="Çıktı klasörü (gece toplu üretimde her video kendi klasörüne)")
    p.add_argument("--haric", default="", help="Virgülle ayrılmış, bu partide zaten seçilmiş ürün linkleri")
    p.add_argument("--sira", type=int, default=-1, help="Toplu üretimde videonun sırası (öncelik grubu döndürmek için)")
    p.add_argument("--mod", default="hikaye", choices=["hikaye", "stok"],
                   help="hikaye: ChatGPT çizgi film sahneleri + Romence ses; stok: stok video arka planları")
    a = p.parse_args()
    BLOG_ARG[:] = [a.blog] if a.blog else []
    global KAYIT, MB
    MB = dict(MARKA_BILGI.get(a.marka, MARKA_BILGI["ambalajshop"]), kod=a.marka)
    KAYIT = o.HAFIZA / "youtube" / MB["kayit"]

    ayar = json.loads((o.KOK / "config" / "markalar.json").read_text(encoding="utf-8"))["markalar"][a.marka]
    urunler = ul.feed_indir(ayar["urun_feed"])
    haric = yapilanlar() | {ul.ana_link(x.strip()) for x in a.haric.split(",") if x.strip()}
    oncelik = a.oncelik
    if a.sira >= 0 and oncelik and oncelik[0] == DONGU_GRUPLARI[0][0]:
        grup = DONGU_GRUPLARI[a.sira % len(DONGU_GRUPLARI)]
        oncelik = grup + [k for k in oncelik if k not in grup]
        print(f"öncelik grubu (parti sırası {a.sira}): {', '.join(grup)}")
    else:
        oncelik = oncelik_dondur(oncelik)
    parti = {ul.ana_link(x.strip()) for x in a.haric.split(",") if x.strip()}
    if a.marka == "ambalajshop":
        u = urun_sec(urunler, ayar, oncelik or ["pizza"], haric)
    else:  # çeşitlilik: partide seçilmiş ürünlerin aileleri tekrar seçilmez, her video başka kategoriden
        basliklar = {ul.ana_link(x["link"]): x["baslik"] for x in urunler}
        u = urun_sec(urunler, ayar, oncelik, haric, {aile(basliklar[l]) for l in parti if l in basliklar},
                     cesit_sira=max(a.sira, 0))
    if not u:
        print("Uygun ürün bulunamadı.")
        return 1

    fotolar = []
    for url in [u["foto"], *u.get("ek_fotolar", [])][:3]:
        try:
            fotolar.append(foto_indir(url))
        except Exception as e:  # noqa: BLE001
            print(f"foto atlandı: {url} ({e})")
    if not fotolar:
        print("Ürün fotoğrafı indirilemedi.")
        return 1
    while len(fotolar) < 3:
        fotolar.append(fotolar[0])

    soru, merak = soru_bul(u["baslik"])
    ad = re.sub(r"[^a-z0-9]+", "-", sade(u["baslik"]))[:50].strip("-")
    klasor = Path(a.klasor) if a.klasor else CIKTI
    klasor.mkdir(parents=True, exist_ok=True)
    son_yazi = "Ghidul complet e în descriere" if a.blog else "Detalii în descriere"
    vurgu = next((k for k in ("pizza", "pizzei", "cafeaua", "prăjiturile", "burgerii", "comanda", "mâncarea")
                  if k in soru.split() or k + "?" in soru.split()), "")
    mp4 = klasor / f"{ad}.mp4"
    import random
    gecici = klasor / "_klipler"
    gecici.mkdir(exist_ok=True)
    bilgi = {"tur": "stok", "yapay_zeka": False}
    hikaye = None
    if a.mod == "hikaye":
        hikaye, bilgi = hikaye_sahneleri(u, fotolar, soru, son_yazi, gecici, logo=logo_al(ayar["site"], a.marka))
        if not bilgi["yapay_zeka"]:
            print("⚠️ ChatGPT sahnesi üretilemedi; stok video moduna geçiliyor.")
            hikaye = None
    if hikaye:
        sv.video_uret(hikaye, mp4, tohum=u["link"])
    k = [] if hikaye else klipler_hazirla(u["baslik"], random.Random(u["link"]), gecici)
    if not hikaye:
        sv.video_uret([
            sv.Sahne("kanca", fotolar[0], soru, vurgu=vurgu, klip=k[0]),                       # 1 kanca
            sv.Sahne("urun", detay(fotolar[0]), merak, klip=k[1]),                            # 2 merak + yakın plan
            sv.Sahne("urun", fotolar[1], "Uite produsul", kisalt(u["baslik"], 90), klip=k[2]),  # 3 ürün
            sv.Sahne("urun", detay(fotolar[2], 0.7), "Vezi detaliile", klip=k[3]),             # 4 detay
            sv.Sahne("cagri", fotolar[0], son_yazi, alt="ambalajshop.ro", klip=k[4]),         # 5 çağrı
        ], mp4, tohum=u["link"])
    for f in gecici.glob("*"):
        f.unlink()
    gecici.rmdir()

    if a.blog and bilgi.get("blog_uyumlu") is False:
        print(f"blog linki ürünle aynı konuda değil, açıklamaya konmadı: {a.blog}")
        a.blog = ""
    link = ul.ana_link(u["link"])
    temiz_ad = re.split(r"\s—\s", u["baslik"])[0].strip()
    aciklama = [kisalt(temiz_ad, 200), "", f"Detalii produs: {link}"]
    if a.blog:
        aciklama += [f"Ghid complet: {a.blog}"]
    etiket = {"cutie_pizza": " #pizzerie #cutiipizza", "inaltator": " #pizzerie", "hartie_pizza": " #pizzerie",
              "pahar": " #cafenea", "caserola": " #takeaway", "cofetarie": " #cofetarie",
              "punga": " #sacose"}.get(bilgi.get("tur"), "")
    # Sezon/gündem diyezi (patron 29.12.2026: "şuan ne popüler ... o diyezi yaz", "bütün sosyal medya"): en güçlü sezon
    # diyezi #Shorts'tan hemen sonra (YouTube ilk 3'ü başlığın üstünde gösterir), sonra marka + ürün, sonra 2. sezon + #romania.
    # Instagram/Facebook'a giden metin sosyal_video.metin_yap'ta 5 diyeze kırpılır (sıra korunur).
    try:
        import sezon_diyez as sd
        _sz = sd.diyezler("youtube", marka=MB.get("kod"), konu=u["baslik"])
    except Exception:  # noqa: BLE001
        sd, _sz = None, []
    _ilk, _kalan = (_sz[:1], _sz[1:]) if _sz and _sz[0] != "#romania" else ([], _sz)
    _dz = (sd.birlestir if sd else (lambda *g, sinir=None: [d for x in g for d in x]))(
        ["#Shorts"], _ilk, (MB["etiket"] + etiket).split(), _kalan, sinir=12)
    aciklama += ["", MB["slogan"], "", " ".join(_dz)]
    soru_son = bilgi.get("soru") or soru
    baslik = f"{soru_son} | {kisa_ad(u['baslik']).replace(chr(160), ' ')}"
    # Marka adı başlıkta (patron 19.12.2026): yapay zekâ çalışmalarında YouTube marka anılması başlıktan sayılıyor.
    marka_ek = f" | {MB['ad']}"
    sinir = 100 - len(marka_ek) - len(" #Shorts")
    baslik = baslik if len(baslik) <= sinir else kisalt(soru_son, sinir)
    if sd:  # dikkat çeken sezon ön eki (ör. "🎆 De Revelion:"), sığarsa; sığmazsa ürün adı kısaltılıp yine denenir
        b2 = sd.baslik_on_ek(baslik, sinir, marka=MB.get("kod"), konu=u["baslik"])
        if b2 == baslik and sd.sezon(marka=MB.get("kod"), konu=u["baslik"])[1]:
            b2 = sd.baslik_on_ek(soru_son, sinir, marka=MB.get("kod"), konu=u["baslik"])
        baslik = b2
    baslik = baslik + marka_ek + " #Shorts"
    meta = {
        "baslik": baslik,
        "aciklama": "\n".join(aciklama),
        "urun_link": link,
        "blog": a.blog,
        "dosya": mp4.name,
        "marka": MB["kod"],
        "yapay_zeka": bilgi.get("yapay_zeka", False),   # YouTube: "Altered or synthetic content" işaretlenmeli mi
        "bilgi": bilgi,
    }
    # VIDEO KONTROL AJANI: geçmeyen video yayınlanmaz
    import video_kontrol as vk
    k_sonuc = vk.kontrol(mp4, fotolar[0], u["baslik"], bilgi.get("tur", "stok"), bilgi.get("yazilar", []),
                         bilgi.get("sesler", []), meta["baslik"], meta["aciklama"], marka_ad=MB["ad"],
                         kitle=MB["kitle"])
    meta["kontrol"] = k_sonuc
    meta["yayinla"] = bool(k_sonuc.get("gecti"))
    print(("✅ VİDEO KONTROLÜ GEÇTİ" if meta["yayinla"] else "⛔ VİDEO KONTROLÜ KALDI — YAYINLANMAYACAK")
          + f" (puan {k_sonuc.get('puan')}): " + "; ".join(k_sonuc.get("sorunlar", [])))
    (klasor / f"{ad}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
