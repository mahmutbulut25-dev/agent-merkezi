"""Görsel Üretici — sosyal medya görselini bulutta, ChatGPT'nin görsel modeliyle üretir.

İki yol var, öncelik sırasıyla:
  1. PATRONUN CHATGPT HESABI (varsayılan, EK ÜCRET YOK): Codex CLI, ChatGPT aboneliğiyle (codex_hesap.py).
     Telegram'dan /chatgpt_bagla ile bir kere bağlanır.
  2. OpenAI Images API (ücretli, sadece OPENAI_API_KEY tanımlıysa ve hesap bağlı değilse).

Patronun kesin talimatı: onaya gelen her paylaşımın görseli ChatGPT modeliyle hazırlanmış olmalı,
bilgisayar kapalıyken de. Akış (taslak Ürün Bilgi Bekçisi'nden GEÇTİKTEN sonra):
  1. Ürünün sitedeki gerçek fotoğrafı indirilir.
  2. OpenAI'ye 2 görsel + istem gider: (1) patronun seçtiği tasarım şablonu, (2) ürün fotoğrafı.
  3. Çıkan görsel Claude'a (Görsel Denetçisi) gösterilir: ürün fotoğraftakiyle aynı mı, görseldeki her
     yazı beklenen listeyle harfi harfine aynı mı (rakamlar, ă ș ț), fazladan yazı/nesne var mı?
  4. Denetimden geçmezse sorunlar istem eklenerek 1 kez daha üretilir (taslak başına en fazla 2 deneme).
  5. Görsel kontrol kapısına yüklenir (herkese açık, tahmin edilemez adres) → Telegram'da onay mesajında
     görünür, onaylanınca Facebook/Instagram'a bu görsel gider.

Güvenlik ve maliyet:
  - Hesap bağlı değilse ve OPENAI_API_KEY yoksa görsel üretilmez (istem metni patrona gider).
  - Anahtar Claude'a ASLA verilmez (ortak.GIZLI_DEGISKENLER).
  - Günlük üst sınır: OPENAI_GORSEL_GUNLUK (varsayılan 20 deneme; 3 marka × 2 deneme + düzeltmeler). Sınır dolunca üretim durur.
"""
from __future__ import annotations

import base64
import io
import json
import os
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import requests

import gorsel_birlestir as gb
import ortak as o

API = "https://api.openai.com/v1/images/edits"
REFERANS_KLASORU = o.KOK / "agents" / "sosyal-medya" / "referans"


def stil_referansi(marka: str):
    """Markanın tasarım/stil referansı (logo, renkler, çerçeveli reklam düzeni). Patron kuralı: HER reklamda çerçeve."""
    p = REFERANS_KLASORU / f"stil-{marka}.jpg"
    return p if p.exists() else None
SAYAC = o.HAFIZA / "sosyal-medya" / "gorsel-sayac.json"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
MAKS_DENEME = 2


def api_var() -> bool:
    return bool(os.environ.get("OPENAI_API_KEY", "").strip())


def etkin() -> bool:
    """Bir üretim yolu olabilir mi? (Hesap bağlantısı kapıda kontrol edilir; kapı yoksa sadece API.)
    GORSEL_URETIMI=kapali → tamamen kapalı (testler / acil durum)."""
    if os.environ.get("GORSEL_URETIMI", "").strip().lower() == "kapali":
        return False
    return api_var() or bool(os.environ.get("KAPI_URL", "").strip())


def yol_sec(kapi):
    """(isim, üretici) döner veya (None, neden)."""
    import codex_hesap
    if codex_hesap.bagli_mi(kapi):
        return "chatgpt-hesabi", (lambda istem, g: codex_hesap.gorsel_uret(istem, g, kapi))
    if api_var():
        return "openai-api", openai_uret
    return None, "ChatGPT hesabı bağlı değil (Telegram'a /chatgpt_bagla yazın)"


def model() -> str:
    return os.environ.get("OPENAI_GORSEL_MODEL", "").strip() or "gpt-image-2"


# Patron kararı (24 Kasım 2026 09:26): "bütün çalışmayı ChatGPT yapsın, böyle bozuk oluyor".
# Görselin TAMAMINI (ürün dahil) ChatGPT çizer; ürünün sitedeki gerçek fotoğrafı referans olarak verilir.
# Kod ürünü yapıştırmaz. Eski yöntem (boş alan + gerçek foto yapıştırma) sadece GORSEL_MOD=birlestir ile açılır.
URUN_SADAKAT_EKI = """
PRODUCT FIDELITY (very important): The LAST attached image is the REAL product photo from the shop. Show THIS exact
product as the large hero in the main area (left/center, about 55-60% of the width): same shape, proportions,
colors, material, quantity of pieces, and the same printed logos/labels/text on the product (copy them exactly, do not
invent or change any letters; if a tiny print is unreadable keep it as a plain area rather than inventing text).
Do not add any extra product, food, accessory, lid or object that is not in the real photo, and do not duplicate the
product. Keep it clean and naturally lit on a simple surface with a soft shadow. No text, badge or icon may overlap
the product. THIRD-PARTY BRANDS: never show any other company's, restaurant's or shop's logo, brand name or
trademark anywhere (on the product, packaging, signs, clothes or in the inset). If the product is a customizable /
personalized ("personalizat") item, do NOT copy any customer logo from the photo: leave the print area plain or show
only a neutral placeholder word "LOGO". Put the title and logo above it, the price badge and the small application inset photo in the right
column, the benefit icons and the button at the bottom. Thin brand-colored frame around the whole image."""


def mod() -> str:
    return (os.environ.get("GORSEL_MOD", "").strip().lower() or "chatgpt")


def gunluk_sinir() -> int:
    try:
        return max(0, int(os.environ.get("OPENAI_GORSEL_GUNLUK", "").strip() or "20"))
    except ValueError:
        return 20


def _sayac_oku() -> dict:
    try:
        s = json.loads(SAYAC.read_text(encoding="utf-8"))
        return s if s.get("tarih") == date.today().isoformat() else {"tarih": date.today().isoformat(), "adet": 0}
    except Exception:  # noqa: BLE001
        return {"tarih": date.today().isoformat(), "adet": 0}


def kalan_hak() -> int:
    return max(0, gunluk_sinir() - _sayac_oku()["adet"])


def _sayac_artir() -> None:
    s = _sayac_oku()
    s["adet"] += 1
    SAYAC.parent.mkdir(parents=True, exist_ok=True)
    SAYAC.write_text(json.dumps(s), encoding="utf-8")


def png_yap(veri: bytes, en_uzun: int | None = None) -> bytes:
    from PIL import Image
    im = Image.open(io.BytesIO(veri)).convert("RGB")
    if en_uzun and max(im.size) > en_uzun:
        im.thumbnail((en_uzun, en_uzun))
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def jpeg_yap(veri: bytes) -> bytes:
    from PIL import Image
    b = io.BytesIO()
    Image.open(io.BytesIO(veri)).convert("RGB").save(b, "JPEG", quality=90)
    return b.getvalue()


def foto_indir(url: str) -> bytes:
    r = requests.get(url, timeout=60, headers={"User-Agent": UA, "Accept": "image/*"})
    r.raise_for_status()
    if not r.headers.get("content-type", "").startswith("image/"):
        raise RuntimeError(f"ürün fotoğrafı yerine başka içerik döndü ({r.headers.get('content-type')}); Cloudflare doğrulaması olabilir")
    return png_yap(r.content, 1600)


def openai_uret(istem: str, gorseller: list[bytes]) -> bytes:
    """OpenAI Images API (edits): birden çok referans görselle yeni görsel üretir. PNG döner."""
    dosyalar = [("image[]", (f"g{i}.png", g, "image/png")) for i, g in enumerate(gorseller)]
    veri = {"model": model(), "prompt": istem, "size": "1024x1536", "quality": "high", "n": "1"}
    r = requests.post(API, headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY'].strip()}"},
                      data=veri, files=dosyalar, timeout=300)
    if r.status_code >= 400:
        try:
            mesaj = r.json().get("error", {}).get("message", r.text)
        except Exception:  # noqa: BLE001
            mesaj = r.text
        raise RuntimeError(f"OpenAI {r.status_code}: {str(mesaj)[:300]}")
    return base64.b64decode(r.json()["data"][0]["b64_json"])


DENETCI_ISTEMI = """Sen bir sosyal medya görsel denetçisisin. İki dosyayı Read ile aç:
- ÜRETİLEN GÖRSEL: {gorsel}
- ÜRÜNÜN GERÇEK FOTOĞRAFI (sitedeki): {urun}

Görselde olması gereken yazılar (birebir, Romence aksanlarıyla, başka yazı OLMAYACAK):
{yazilar}

Kontrol et:
1. Ortadaki büyük ürün, gerçek fotoğraftaki ürünle AYNI mı? Şekil, oran, renk, malzeme, parça sayısı ve ürünün
   üstündeki baskı/etiket/logo yazıları gerçek fotoğraftakiyle aynı mı (harf harf; uydurma veya bozuk baskı = sorun)?
   Ürün çoğaltılmış mı, yanında ikinci bir ürün/kalıntı var mı, üstüne yazı/rozet binmiş mi?
   Köşedeki küçük UYGULAMA FOTOĞRAFI temsilîdir (kullanım anını gösteren çizim): oradaki ürünün etiket ayrıntısı,
   küçük yazıları ya da tam renk tonu SORUN DEĞİLDİR. Sadece bambaşka bir ürün tipi (ör. silikon yerine boya kutusu)
   ya da okunaklı yanlış bir marka/ürün adı gösteriyorsa sorun say.
2. Görseldeki her yazıyı tek tek oku. Beklenen listedeki her yazı var mı, harfi harfine doğru mu (rakamlar,
   virgül, ă â î ș ț)? Bozuk, eksik, fazladan harf ya da rakam var mı?
3. Listede olmayan fazladan bir yazı var mı (ürünün kendi baskısı hariç)?
3b. BAŞKA FİRMA LOGOSU (patron 13.12.2026, telif/marka hakkı): ürünün, kutunun, tabelanın, kıyafetin üstünde ya da
   köşe fotoğrafında başka bir firmanın/restoranın/mağazanın logosu, markası veya ticari adı var mı? Varsa SORUN.
   Kişiye özel (personalizat) üründe baskı alanı boş ya da sadece "LOGO" yazılı olmalı; gerçek bir müşteri logosu = SORUN.
4. Gerçek fotoğrafta olmayan, ürünün parçası sanılabilecek bir şey (yiyecek, kapak, aksesuar) eklenmiş mi?
5. Logo ve satış butonu okunaklı mı?

SADECE şu JSON ile cevap ver, başka hiçbir şey yazma:
{{"gecti": true/false, "sorunlar": ["Türkçe kısa sorun 1", "..."], "duzeltme_istemi": "İngilizce, sorunları düzeltmek için tek paragraf talimat (geçtiyse boş)"}}
Ana ürün, fiyat, rakamlar ve listedeki yazılar konusunda emin olmadığın her şeyi sorun say (gecti=false)."""


def buyut(gorsel_yolu: Path) -> list[Path]:
    """Görseli üst üste binen 6 parçaya bölüp 2 kat büyütür (denetçi ș/ş, ț/ţ gibi küçük farkları kesin görsün).
    22.12.2026: AmbalajShop paylaşımı sadece "küçük boyutta kesin doğrulanamadı" yüzünden yayınlanmamıştı."""
    from PIL import Image
    im = Image.open(gorsel_yolu).convert("RGB")
    w, h = im.size
    out = []
    for s in range(3):
        for k in range(2):
            kutu = (int(w * k * 0.45), int(h * s * 0.31), int(w * (k * 0.45 + 0.55)), int(h * (s * 0.31 + 0.38)))
            p = im.crop(kutu)
            yol = gorsel_yolu.with_name(f"{gorsel_yolu.stem}-buyuk-{s * 2 + k + 1}.png")
            p.resize((p.width * 2, p.height * 2), Image.LANCZOS).save(yol)
            out.append(yol)
    return out


def denetle(gorsel_yolu: Path, urun_yolu: Path, yazilar: list[str]) -> dict:
    istem = DENETCI_ISTEMI.format(gorsel=gorsel_yolu, urun=urun_yolu,
                                  yazilar="\n".join(f"- {y}" for y in yazilar) or "- (liste yok)")
    try:
        istem += ("\n\nBÜYÜTÜLMÜŞ PARÇALAR (aynı üretilen görsel, 2 kat): " + ", ".join(str(p) for p in buyut(gorsel_yolu))
                  + "\nYazı, rakam, ș/ț işareti veya etiket konusunda karar vermeden önce ilgili parçayı da Read ile aç. "
                    "'Küçük boyutta okunamadı' deme: büyütülmüş parçaya bakıp kesin karar ver. Harf orada doğruysa sorun yazma, "
                    "yanlışsa sorun yaz.")
    except Exception as e:  # noqa: BLE001
        print(f"büyütme yapılamadı: {e}", file=sys.stderr)
    komut = ["claude", "-p", "--allowedTools", "Read", "--output-format", "json", "--permission-mode", "dontAsk",
             "--no-session-persistence", "--model", "sonnet"]
    try:
        r = subprocess.run(komut, input=istem, cwd=o.KOK, capture_output=True, text=True, timeout=300,
                           env=o.claude_ortami())
        sonuc = ""
        for satir in reversed((r.stdout or "").strip().splitlines()):
            try:
                sonuc = json.loads(satir).get("result", "")
                break
            except json.JSONDecodeError:
                continue
        bas, son = sonuc.find("{"), sonuc.rfind("}")
        d = json.loads(sonuc[bas:son + 1])
        return {"gecti": bool(d.get("gecti")), "sorunlar": [str(x) for x in d.get("sorunlar") or []][:8],
                "duzeltme_istemi": str(d.get("duzeltme_istemi") or "")}
    except Exception as e:  # noqa: BLE001
        return {"gecti": False, "sorunlar": [f"görsel denetimi yapılamadı: {e}"], "duzeltme_istemi": ""}


def hazirla(taslak: dict, eylem: dict, kapi, uret=None, denetci=denetle) -> dict:
    """Taslak için görsel üretir, denetler, kapıya yükler.
    Döner: {"url": str|None, "gecti": bool, "sorunlar": [...], "deneme": n} veya {"atlandi": "neden"}."""
    istem = str(taslak.get("gorsel_istemi") or "").strip()
    if not istem:
        return {"atlandi": "taslakta gorsel_istemi yok"}
    if kalan_hak() <= 0:
        return {"atlandi": f"günlük görsel sınırı doldu ({gunluk_sinir()})"}
    if uret is None:
        _, uret = yol_sec(kapi)
        if isinstance(uret, str):
            return {"atlandi": uret}
    yazilar = [str(y) for y in eylem.get("gorsel_yazilari") or []]
    klasor = Path(tempfile.mkdtemp(prefix="gorsel-", dir=o.CALISMA))
    try:
        urun = foto_indir(eylem.get("urun_foto") or eylem["foto_url"])
    except Exception as e:  # noqa: BLE001
        return {"url": None, "gecti": False, "sorunlar": [f"ürün fotoğrafı indirilemedi: {e}"], "deneme": 0}
    (klasor / "urun.png").write_bytes(urun)
    stil = stil_referansi(str(eylem.get("marka", "")))
    referanslar = ([png_yap(stil.read_bytes(), 1600)] if stil else []) + [urun]
    son = {"url": None, "gecti": False, "sorunlar": [], "deneme": 0}
    ek = ""
    for deneme in range(1, MAKS_DENEME + 1):
        if kalan_hak() <= 0:
            son["sorunlar"].append(f"günlük görsel sınırı doldu ({gunluk_sinir()})")
            break
        try:
            _sayac_artir()
            ek_kural = gb.YERLESIM_EKI if mod() == "birlestir" else URUN_SADAKAT_EKI
            tasarim = uret(istem + "\n" + ek_kural + ek, referanslar)
        except Exception as e:  # noqa: BLE001
            son["sorunlar"] = [f"görsel üretilemedi: {e}"]
            son["deneme"] = deneme
            break
        try:
            # Ortadaki ürün: sitedeki GERÇEK fotoğraf (yapay zekâ çizimi değil) → etiket/baskı birebir doğru.
            gorsel = gb.birlestir(tasarim, urun) if mod() == "birlestir" else png_yap(tasarim)
        except Exception as e:  # noqa: BLE001
            son["sorunlar"] = [f"gerçek ürün fotoğrafı yerleştirilemedi: {e}"]
            son["deneme"] = deneme
            break
        yol = klasor / f"deneme-{deneme}.png"
        yol.write_bytes(gorsel)
        d = denetci(yol, klasor / "urun.png", yazilar)
        son.update(gecti=d["gecti"], sorunlar=d["sorunlar"], deneme=deneme, _gorsel=gorsel)
        if d["gecti"]:
            break
        ek = " IMPORTANT CORRECTIONS (previous attempt was wrong): " + (d.get("duzeltme_istemi") or "; ".join(d["sorunlar"]))
    gorsel = son.pop("_gorsel", None)
    if gorsel:
        try:
            son["url"] = kapi.gorsel_yukle(jpeg_yap(gorsel))
        except Exception as e:  # noqa: BLE001
            son["sorunlar"].append(f"görsel kapıya yüklenemedi: {e}")
    return son
