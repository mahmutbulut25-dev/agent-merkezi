"""Çok kanallı dağıtım — kanal tanımları, bağlı hesaplar, günlük sınırlar, kurallar.

Hesap bilgileri SADECE GitHub Secrets'taki KANAL_HESAPLAR (JSON) içindedir; agent'lar göremez:
{
  "ambalajshop": {
    "telegram_kanal": {"kanal": "@ambalajshop_ro"},
    "bluesky":  {"handle": "ambalajshop.bsky.social", "app_sifre": "xxxx-xxxx-xxxx-xxxx"},
    "threads":  {"kullanici_id": "...", "token": "..."},
    "tumblr":   {"blog": "ghidambalaje.tumblr.com", "token": "..."},
    "blogger":  {"blog_id": "...", "client_id": "...", "client_secret": "...", "yenileme": "..."},
    "wordpress":{"site": "ghidambalaje.wordpress.com", "token": "..."}
  }
}
Bir kanal bu JSON'da yoksa o marka için "bağlı değil" sayılır: agent'a hiç sunulmaz, eylemi reddedilir.

Kurallar (patron kararları, 24-25 Kasım 2026):
- Bloglar (blogger, wordpress, tumblr) sadece BİLGİLENDİRİCİ; mağazaya doğrudan link YOK ama site adı düz metin
  olarak geçer (okur ürünü nereden bulacağını bilir). Blogger/WordPress en az 900, Tumblr en az 300 kelime. Sosyal kanallarda (telegram, bluesky, threads) ürün linki normaldir.
- BLOGLARDA FİYAT KESİNLİKLE YOK (patron kararı 25 Kasım 2026): ürün bilgisi olabilir, fiyat/tutar olamaz.
- Sosyal kanallarda fiyat yazılacaksa urun_link zorunlu → Ürün Bilgi Bekçisi o ürünün verisiyle doğrular.
- Her kanalın günlük sınırı var (spam sayılmamak için); aşılırsa eylem reddedilir.

Komut satırı:  python3 araclar/dagitim.py --durum   → calisma/veri/kanallar-durum.json (agent'lar okur, sır içermez)
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402

SAYAC = o.HAFIZA / "dagitim" / "sayac.json"
YAYINLAR = o.HAFIZA / "dagitim" / "yayinlar.jsonl"

# tip: blog = uzun bilgi yazısı (başlık + HTML gövde) · sosyal = kısa metin
KANALLAR: dict[str, dict] = {
    "telegram_kanal": {"ad": "Telegram kanalı", "tip": "sosyal", "max_metin": 1000, "gunluk": 3, "link": True},
    "bluesky": {"ad": "Bluesky", "tip": "sosyal", "max_metin": 300, "gunluk": 4, "link": True},
    "threads": {"ad": "Threads", "tip": "sosyal", "max_metin": 500, "gunluk": 3, "link": True},
    "tumblr": {"ad": "Tumblr", "tip": "blog", "max_metin": 20000, "min_kelime": 300, "gunluk": 2, "link": False},
    "blogger": {"ad": "Blogger", "tip": "blog", "max_metin": 60000, "min_kelime": 900, "gunluk": 1, "link": False},
    "wordpress": {"ad": "WordPress.com", "tip": "blog", "max_metin": 60000, "min_kelime": 900, "gunluk": 1,
                  "link": False},
}

YASAK_HTML = re.compile(r"<\s*(script|iframe|object|embed|form|style|meta|link)\b", re.I)
FIYAT = re.compile(r"\d[\d.,]*\s*(ron|lei|leu|eur|euro|€|\$)(?![a-zăâîșț])|\b(ron|lei|eur)\s*\d|[€$]\s*\d", re.I)
LINK = re.compile(r"https?://[^\s\"'<>)]+", re.I)


def hesaplar() -> dict:
    ham = os.environ.get("KANAL_HESAPLAR", "").strip()
    v: dict = {}
    if ham:
        try:
            v = json.loads(ham)
            v = v if isinstance(v, dict) else {}
        except json.JSONDecodeError:
            v = {}
    # Bluesky (20.12.2026): handle herkese açık → config/markalar.json "bluesky"; uygulama şifresi AYRI secret'ta:
    # BLUESKY_SIFRE_<MARKA> (ör. BLUESKY_SIFRE_AMBALAJSHOP). Patron tek değeri GitHub'a ekler, JSON düzenlemez.
    try:
        for marka, a in (o.markalar_yukle() or {}).items():
            handle = str((a or {}).get("bluesky") or "").strip()
            sifre = os.environ.get(f"BLUESKY_SIFRE_{marka.upper()}", "").strip()
            if handle and sifre and "bluesky" not in (v.get(marka) or {}):
                v.setdefault(marka, {})["bluesky"] = {"handle": handle, "app_sifre": sifre}
    except Exception as e:  # noqa: BLE001
        print(f"[dagitim] bluesky ayarı okunamadı: {e}", file=sys.stderr)
    return v


# Kapıda (OAuth) yönetilen kanallar: anahtarlar kapıda şifreli durur, yayın anında kısa ömürlü anahtar alınır.
KAPI_KANALLARI = {"blogger", "wordpress", "tumblr"}
_kapi_liste: dict | None = None


def kapi_bagli() -> dict:
    """Kapıda bağlı blog kanalları {marka: [kanal]}; kapı yoksa/ulaşılamazsa boş."""
    global _kapi_liste
    if _kapi_liste is None:
        _kapi_liste = {}
        if os.environ.get("KAPI_URL") and os.environ.get("KAPI_SECRET"):
            try:
                _kapi_liste = o.Kapi().kanal_liste() or {}
            except Exception as e:  # noqa: BLE001
                print(f"[dagitim] kapı kanal listesi alınamadı: {e}", file=sys.stderr)
    return _kapi_liste


def config_telegram(marka: str) -> str:
    """Markanın herkese açık Telegram kanalı (config/markalar.json → telegram_kanal, ör. "@ambalajshop_ro").
    Sır değildir; yayın anahtarı TELEGRAM_BOT_TOKEN'dır (bot kanalda yönetici olmalı)."""
    v = str((o.markalar_yukle().get(marka) or {}).get("telegram_kanal") or "").strip()
    return v if re.fullmatch(r"@[A-Za-z0-9_]{5,32}", v) else ""


def kapi_anahtari(marka: str, kanal: str) -> str:
    """Blog anahtarının kapıda hangi ad altında durduğu. Normalde markanın kendisi; ama 11.12.2026'da Emmar ile
    FerroShop'un ürünleri yer değiştirdi: bloglar konularına göre yeni markaya geçti, anahtarlar ise blogun sahibi
    hesapta (eski marka adıyla) kaldı → config/blog-agi.json'daki "kapi_anahtari" bunu söyler."""
    blog = (o.json_oku(o.KOK / "config" / "blog-agi.json", {}) or {}).get(marka, {}).get(kanal) or {}
    return str(blog.get("kapi_anahtari") or marka) if isinstance(blog, dict) else marka


def bagli_kanallar(marka: str) -> list[str]:
    h = hesaplar().get(marka) or {}
    kapida = {k for k in KAPI_KANALLARI if k in (kapi_bagli().get(kapi_anahtari(marka, k)) or [])}
    return [k for k in KANALLAR if (isinstance(h.get(k), dict) and h[k]) or k in kapida
            or (k == "telegram_kanal" and config_telegram(marka))]


def hesap_getir(marka: str, kanal: str) -> dict:
    """Yayın için hesap bilgisi. Kapı kanallarında yayın anında kısa ömürlü anahtar alınır."""
    h = (hesaplar().get(marka) or {}).get(kanal)
    if isinstance(h, dict) and h:
        return h
    if kanal == "telegram_kanal" and config_telegram(marka):
        return {"kanal": config_telegram(marka)}
    if kanal not in KAPI_KANALLARI:
        raise RuntimeError(f"{kanal} hesabı yok")
    v = o.Kapi().kanal_jeton(kapi_anahtari(marka, kanal), kanal)
    # Hedef blog HER ZAMAN config/blog-agi.json'dan gelir (anahtarın kendi bilgisinden değil): anahtar yanlış siteye
    # aitse yayın başka bir markanın bloguna gitmez, platform reddeder.
    blog = (o.json_oku(o.KOK / "config" / "blog-agi.json", {}) or {}).get(marka, {}).get(kanal) or {}
    host = re.sub(r"^https?://", "", str(blog.get("adres", ""))).strip("/")
    if not host:
        raise RuntimeError(f"{marka} {kanal} için config/blog-agi.json'da adres yok")
    if kanal == "blogger":
        if not blog.get("blog_id"):
            raise RuntimeError(f"{marka} blogger blog_id yok")
        return {"blog_id": str(blog["blog_id"]), "erisim": v["erisim"]}
    if kanal == "wordpress":
        return {"site": host, "token": v["erisim"]}
    return {"blog": host, "token": v["erisim"]}


def _sayac_oku() -> dict:
    return o.json_oku(SAYAC, {}) or {}


def bugun_sayisi(marka: str, kanal: str) -> int:
    return int(((_sayac_oku().get(o.simdi().date().isoformat()) or {}).get(marka) or {}).get(kanal, 0))


def say(marka: str, kanal: str) -> None:
    d = _sayac_oku()
    gun = o.simdi().date().isoformat()
    d = {gun: d.get(gun, {})}  # sadece bugünü tut
    d[gun].setdefault(marka, {})
    d[gun][marka][kanal] = d[gun][marka].get(kanal, 0) + 1
    o.json_yaz(SAYAC, d)


def _host(url: str) -> str:
    m = re.match(r"https?://([^/]+)", url or "", re.I)
    return (m.group(1).lower().removeprefix("www.") if m else "")


def kelime_sayisi(metin: str) -> int:
    return len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", metin or "")))


def _kelimeler(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-zăâîșşțţ0-9]+", s.lower()) if len(w) > 3}


def benzer_yayin(marka: str, baslik: str, esik: float = 0.6) -> str:
    """Aynı markanın daha önce yayınlanmış (hangi kanal olursa olsun) çok benzer başlıklı yazısı varsa adresini döner."""
    yeni = _kelimeler(baslik)
    if len(yeni) < 2 or not YAYINLAR.exists():
        return ""
    for satir in YAYINLAR.read_text(encoding="utf-8").splitlines()[-400:]:
        try:
            y = json.loads(satir)
        except ValueError:
            continue
        if y.get("marka") != marka:
            continue
        eski = _kelimeler(y.get("baslik", ""))
        if eski and len(yeni & eski) / min(len(yeni), len(eski)) >= esik:
            return y.get("url", "?")
    return ""


def dogrula(e: dict) -> list[str]:
    """kanal_paylas eyleminin kurallarını kontrol eder. Boş liste = geçti."""
    h: list[str] = []
    markalar = o.markalar_yukle()
    marka, kanal = e.get("marka"), e.get("kanal")
    if marka not in markalar:
        return [f"bilinmeyen marka: {marka}"]
    if not markalar[marka].get("aktif", True):
        return [f"marka pasif: {marka}"]
    if kanal not in KANALLAR:
        return [f"bilinmeyen kanal: {kanal} (izinli: {', '.join(KANALLAR)})"]
    k = KANALLAR[kanal]
    if kanal not in bagli_kanallar(marka):
        return [f"{k['ad']} bu marka için bağlı değil"]
    if bugun_sayisi(marka, kanal) >= k["gunluk"]:
        h.append(f"{k['ad']} günlük sınırı ({k['gunluk']}) doldu")
    benzer = benzer_yayin(marka, e.get("baslik") or "")
    if benzer:
        h.append(f"aynı konu bu markada zaten yayında ({benzer}); tekrar yazı SEO'ya zarar verir")

    metin = e.get("metin")
    if not isinstance(metin, str) or not metin.strip():
        return h + ["metin boş"]
    if len(metin) > k["max_metin"]:
        h.append(f"metin {k['ad']} sınırını ({k['max_metin']} karakter) aşıyor")
    if YASAK_HTML.search(metin):
        h.append("metinde izin verilmeyen HTML etiketi var (script/iframe/form/style...)")

    site = _host(markalar[marka].get("site", ""))
    linkler = LINK.findall(metin)
    if k["tip"] == "blog":
        baslik = e.get("baslik")
        if not isinstance(baslik, str) or not (10 <= len(baslik.strip()) <= 120):
            h.append("blog yazısı için 10-120 karakterlik baslik zorunlu")
        n = kelime_sayisi(metin)
        if n < k.get("min_kelime", 0):
            h.append(f"blog yazısı çok kısa ({n} kelime; en az {k['min_kelime']} kelime)")
        kendi = [u for u in linkler if any(_host(u).endswith(_host(m.get("site", ""))) for m in markalar.values())]
        if kendi:
            h.append("blog yazısında mağazalarımıza doğrudan link olmaz (patron kararı): " + ", ".join(kendi[:3]))
        duz = (e.get("baslik") or "") + " " + re.sub(r"<[^>]+>", " ", metin)
        if site and site.lower() not in duz.lower():
            h.append(f"blog yazısında site adı ({site}) düz metin olarak geçmeli (okur ürünü nereden bulacağını bilsin)")
        m = FIYAT.search(duz)
        if m:
            h.append(f"blog yazısında fiyat olmaz (patron kararı): '{m.group(0).strip()}'")
    else:
        agi = o.json_oku(o.KOK / "config" / "blog-agi.json", {}) or {}
        bloglari = {_host(b.get("adres", "")) for b in (agi.get(marka) or {}).values() if isinstance(b, dict)} - {""}
        # markanın yapay zekâ rehber sitesi (Cloudflare Pages) de kendi sitemiz sayılır
        bloglari |= {_host(((agi.get("_rehber_siteleri") or {}).get(marka) or {}).get("adres", ""))} - {""}
        yabanci = [u for u in linkler if _host(u) and not _host(u).endswith(site) and _host(u) not in bloglari]
        if yabanci:
            h.append("sosyal paylaşımda sadece markanın kendi sitesine veya kendi bloglarına link olabilir: "
                     + ", ".join(yabanci[:3]))

    foto = e.get("foto_url")
    if foto and not str(foto).startswith("https://"):
        h.append("foto_url https olmalı")

    urun_link = str(e.get("urun_link") or "")
    if k["tip"] == "blog":
        # Bloglar bilgi yazısıdır ve fiyat içermez (yukarıda reddedilir); genel bilgi sayıları (ml, mm, yönetmelik no)
        # tek bir ürünün verisiyle karşılaştırılamaz. Ürün Bekçisi sosyal paylaşımlar içindir.
        return h
    if urun_link:
        import urun_dogrula
        sahte = {"tur": "meta_paylas", "marka": marka, "urun_link": urun_link,
                 "metin": (e.get("baslik") or "") + "\n" + re.sub(r"<[^>]+>", " ", metin),
                 "foto_url": foto if foto else urun_link, "urun_foto": e.get("urun_foto") or urun_link,
                 "gorsel_yazilari": e.get("gorsel_yazilari") or []}
        h += urun_dogrula.kontrol(sahte)
    elif FIYAT.search(re.sub(r"<[^>]+>", " ", metin)):
        h.append("metinde fiyat var ama urun_link yok — fiyat sadece Bekçi'nin doğrulayabileceği bir ürünle yazılır")
    return h


def _kaydet(e: dict, url: str, kaynak: str = "") -> None:
    say(e["marka"], e["kanal"])
    YAYINLAR.parent.mkdir(parents=True, exist_ok=True)
    kayit = {"zaman": o.simdi().isoformat(timespec="minutes"), "marka": e["marka"], "kanal": e["kanal"],
             "baslik": e.get("baslik", ""), "url": url, "urun_link": e.get("urun_link", ""),
             "ozet": yayincilar_ozet(e["metin"])}
    if kaynak:
        kayit["kaynak"] = kaynak  # duyurunun bağlantı verdiği blog yazısı
    with YAYINLAR.open("a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")


def uygula(e: dict) -> str:
    import yayincilar
    import ro_kalite
    # Romence kalite kapısı: çengelli ş/ţ → virgüllü ș/ț (güvenli, anlam değişmez)
    for alan in ("metin", "baslik"):
        if isinstance(e.get(alan), str):
            e[alan] = ro_kalite.duzelt(e[alan])
    hesap = hesap_getir(e["marka"], e["kanal"])
    url = yayincilar.YAYINCILAR[e["kanal"]](hesap, e)
    _kaydet(e, url)
    sonuc = f"{KANALLAR[e['kanal']]['ad']} ({e['marka']}): yayınlandı {url}".strip()
    if KANALLAR[e["kanal"]]["tip"] == "blog":
        not_ = blog_duyur(e, url)
        if not_:
            sonuc += " · " + not_
    return sonuc


def duyuru_metni(e: dict, url: str) -> str:
    """Yayınlanan blog yazısından Telegram duyurusu: başlık + yazının ilk cümleleri + bağlantı.
    İçerik yazının kendisinden gelir (yeni bilgi eklenmez); blogda fiyat olmadığı için duyuruda da olmaz."""
    import yayincilar
    govde = yayincilar.duz_metin(e.get("metin") or "")
    satirlar = [x.strip() for x in govde.splitlines() if len(x.strip()) > 60]
    giris = " ".join(satirlar)[:420]
    if len(giris) == 420:
        giris = giris.rsplit(" ", 1)[0] + "…"
    return f"📘 {e.get('baslik', '').strip()}\n\n{giris}\n\n👉 Citește ghidul complet: {url}"


def blog_duyur(e: dict, url: str) -> str:
    """Blog yazısı yayınlanınca markanın Telegram kanalına otomatik duyuru (onay gerekmez: içerik zaten yayında).
    Hata blog yayınını bozmaz; sadece not döner."""
    marka = e["marka"]
    if not str(url).startswith("https://") or "telegram_kanal" not in bagli_kanallar(marka):
        return ""
    if bugun_sayisi(marka, "telegram_kanal") >= KANALLAR["telegram_kanal"]["gunluk"]:
        return "Telegram duyurusu atlandı (günlük sınır)"
    import yayincilar
    d = {"marka": marka, "kanal": "telegram_kanal", "baslik": e.get("baslik", ""), "metin": duyuru_metni(e, url)}
    if e.get("foto_url"):
        d["foto_url"] = e["foto_url"]
    try:
        t = yayincilar.telegram_kanal(hesap_getir(marka, "telegram_kanal"), d)
    except Exception as x:  # noqa: BLE001
        return f"Telegram duyurusu gitmedi: {x}"
    _kaydet(d, t, kaynak=url)
    return f"Telegram'a duyuruldu {t}"


def _yayinlar() -> list[dict]:
    if not YAYINLAR.exists():
        return []
    sonuc = []
    for x in YAYINLAR.read_text(encoding="utf-8").splitlines():
        try:
            sonuc.append(json.loads(x))
        except json.JSONDecodeError:
            continue
    return sonuc


def telegram_gecmis(adet: int = 1) -> list[str]:
    """Kanallar açılmadan önce yayınlanmış blog yazılarını, en eskiden başlayarak marka başına `adet` kadar duyurur.
    Günlük sınır yeni yazılarla ortaktır; duyurulmuş yazı tekrar duyurulmaz. Hepsi bitince hiçbir şey yapmaz."""
    import yayincilar
    kayitlar = _yayinlar()
    duyurulan = {r.get("kaynak") or "" for r in kayitlar if r.get("kanal") == "telegram_kanal"}
    duyurulan |= {u for r in kayitlar if r.get("kanal") == "telegram_kanal" for u in LINK.findall(r.get("ozet", ""))}
    sonuc = []
    for marka in o.markalar_yukle():
        if "telegram_kanal" not in bagli_kanallar(marka):
            continue
        bekleyen = [r for r in kayitlar if r.get("marka") == marka and KANALLAR.get(r.get("kanal"), {}).get("tip") == "blog"
                    and str(r.get("url", "")).startswith("https://") and r["url"] not in duyurulan]
        gonderilen = 0
        for r in bekleyen:
            if gonderilen >= adet or bugun_sayisi(marka, "telegram_kanal") >= KANALLAR["telegram_kanal"]["gunluk"]:
                break
            baslik = (r.get("baslik") or "").strip()
            ozet = (r.get("ozet") or "").strip()
            if baslik and ozet.startswith(baslik):
                ozet = ozet[len(baslik):].strip()
            if len(ozet) >= 150:
                ozet = ozet.rsplit(" ", 1)[0] + "…"
            d = {"marka": marka, "kanal": "telegram_kanal", "baslik": baslik,
                 "metin": f"📘 {baslik}\n\n{ozet}\n\n👉 Citește ghidul complet: {r['url']}"}
            try:
                t = yayincilar.telegram_kanal(hesap_getir(marka, "telegram_kanal"), d)
            except Exception as x:  # noqa: BLE001
                sonuc.append(f"⚠️ {marka}: {x}")
                break
            _kaydet(d, t, kaynak=r["url"])
            duyurulan.add(r["url"])
            gonderilen += 1
            sonuc.append(f"✅ {marka}: {baslik} → {t}")
        kalan = len(bekleyen) - gonderilen
        sonuc.append(f"– {marka}: kalan {kalan}")
    return sonuc


def telegram_kontrol() -> list[str]:
    """Her markanın Telegram kanalı var mı ve bot orada mesaj atabilen yönetici mi? (mesaj göndermez)"""
    import requests
    jeton = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not jeton:
        return ["⚠️ TELEGRAM_BOT_TOKEN yok"]
    taban = f"https://api.telegram.org/bot{jeton}"
    ben = requests.get(f"{taban}/getMe", timeout=30).json().get("result") or {}
    sonuc = []
    for marka in o.markalar_yukle():
        kanal = config_telegram(marka)
        if not kanal:
            sonuc.append(f"– {marka}: kanal ayarlı değil")
            continue
        c = requests.get(f"{taban}/getChat", params={"chat_id": kanal}, timeout=30).json()
        if not c.get("ok"):
            sonuc.append(f"⚠️ {marka} {kanal}: kanal bulunamadı ({c.get('description', '')})")
            continue
        u = requests.get(f"{taban}/getChatMember", params={"chat_id": kanal, "user_id": ben.get("id")},
                         timeout=30).json().get("result") or {}
        if u.get("status") == "administrator" and u.get("can_post_messages"):
            sonuc.append(f"✅ {marka} {kanal}: bot yönetici, paylaşabilir")
        else:
            sonuc.append(f"⚠️ {marka} {kanal}: bot yönetici değil veya mesaj izni yok (durum: {u.get('status')})")
    return sonuc


def yayincilar_ozet(metin: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", metin or "")).strip()[:200]


def kaynak(gun_sayisi: int = 2) -> dict:
    """Dağıtım için hammadde: son günlerde patronun onayladığı sosyal paylaşımlar + son yayınlar."""
    from datetime import timedelta
    bugun = o.simdi().date()
    onayli = []
    for i in range(gun_sayisi):
        klasor = o.GUNLUK / (bugun - timedelta(days=i)).isoformat()
        for f in sorted(klasor.glob("*-onay.json")):
            d = o.json_oku(f, {}) or {}
            if d.get("karar") == "onaylandi" and d.get("agent") in ("sosyal-medya", "blog-yazari"):
                onayli.append({"agent": d["agent"], "baslik": d.get("baslik", ""), "icerik": str(d.get("icerik", ""))[:3000]})
    son = []
    if YAYINLAR.exists():
        son = [json.loads(x) for x in YAYINLAR.read_text(encoding="utf-8").splitlines()[-60:] if x.strip()]
    return {"onayli_paylasimlar": onayli, "son_yayinlar": son}


def durum() -> dict:
    """Agent'ların göreceği özet (sır içermez)."""
    markalar = o.markalar_yukle()
    return {
        "kanallar": {k: {x: v[x] for x in ("ad", "tip", "max_metin", "gunluk", "link")} | (
            {"min_kelime": v["min_kelime"]} if "min_kelime" in v else {}) for k, v in KANALLAR.items()},
        "markalar": {m: {"bagli": bagli_kanallar(m),
                         "bugun": {k: bugun_sayisi(m, k) for k in bagli_kanallar(m)}}
                     for m, a in markalar.items() if a.get("aktif", True)},
    }


if __name__ == "__main__":
    if "--telegram-gecmis" in sys.argv:
        print("\n".join(telegram_gecmis(1)))
        o.kaydet_ve_gonder("Telegram: eski blog yazılarının kanal duyurusu",
                           [str(YAYINLAR.relative_to(o.KOK)), str(SAYAC.relative_to(o.KOK))])
        sys.exit(0)
    if "--telegram-kontrol" in sys.argv:
        print("\n".join(telegram_kontrol()))
        sys.exit(0)
    if "--kaynak" in sys.argv:
        o.json_yaz(o.VERI / "dagitim-kaynak.json", kaynak())
    if "--durum" in sys.argv or "--kaynak" in sys.argv:
        d = durum()
        o.json_yaz(o.VERI / "kanallar-durum.json", d)
        print(json.dumps({m: v["bagli"] for m, v in d["markalar"].items()}, ensure_ascii=False))
