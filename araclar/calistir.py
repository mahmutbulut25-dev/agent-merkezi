#!/usr/bin/env python3
"""Agent Merkezi — Çalıştırıcı.

Her GitHub Actions işinde bu dosya çalışır. Sırası:
  1. Olayı oku (takvim, patron mesajı, onay sonucu, manuel).
  2. Kontrol kapısına sor: sistem durdurulmuş mu? (Kapıya ulaşamazsa güvenlik için durur.)
  3. Hazırlık verilerini topla (araclar/*.py) → calisma/veri/
  4. Claude'u agent'ın eğitimiyle çalıştır. Claude'un elinde gizli anahtar YOKTUR; sadece dosya okur/yazar.
  5. İzin dışı dosya değişikliklerini geri al, ayar değişikliklerini denetle.
  6. Çıktıları işle: onaylar → kapı (Telegram düğmeleri), eylemler → uygula.py, tetikleme → GitHub.
  7. Raporu Telegram'a gönder, günlüğe yaz, depoya kaydet, kapıya nabız gönder.
"""
from __future__ import annotations

import json
import re
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ortak as o  # noqa: E402
import codex_hesap  # noqa: E402
import gorsel_uret  # noqa: E402
import urun_dogrula  # noqa: E402
import uygula  # noqa: E402

MAKS_ONAY = 10
MAKS_TETIKLE = 5
ONAY_SEMASI = """{
  "baslik": "Kısa başlık (Türkçe)",
  "ozet": "Patron için Türkçe açıklama: ne, neden, ne zaman",
  "icerik": "Uygulanacak içerik (ör. Romence paylaşım metni) + altında Türkçe çevirisi",
  "foto_url": "https://... (varsa)",
  "eylem": { ...aşağıdaki türlerden biri... }
}"""
EYLEM_TURLERI = """  (meta_paylas taslağına ayrıca üst seviyede "gorsel_istemi": "<İngilizce görsel istemi>" ekle: görsel bulutta bununla üretilir)
- {"tur": "meta_paylas", "marka": "ambalajshop|emmar|ferroshop", "platformlar": ["facebook", "instagram"], "metin": "Romence paylaşım metni (en fazla 2200 karakter, en fazla 5 hashtag)", "foto_url": "https://<markanın sitesi>/...", "urun_link": "https://<markanın sitesi>/<ürün sayfası>", "gorsel_yazilari": ["görsele yazılacak her metin parçası, tek tek"]}
  ⚠️ meta_paylas taslakları Ürün Bilgi Bekçisi'nden geçer: metindeki ve görsel yazılarındaki her sayı ve fiyat
  calisma/veri/katalog-<marka>.json içindeki o ürünün verisinde olmalı; yoksa taslak patrona gitmeden reddedilir.
- {"tur": "bilgi"}   ← dış dünyada işlem yok; sadece onay kaydı (ör. blog taslağı onayı)
- {"tur": "kanal_paylas", "marka": "...", "kanal": "telegram_kanal|bluesky|threads|tumblr|blogger|wordpress", "metin": "Romence metin (blog kanallarında HTML: <h2>,<p>,<ul><li>,<table>)", "baslik": "blog kanallarında zorunlu", "foto_url": "https://... (isteğe bağlı)", "urun_link": "fiyat/ölçü yazıyorsan zorunlu: o ürünün sayfası", "etiketler": ["isteğe bağlı"]}
  ⚠️ Sadece calisma/veri/kanallar-durum.json'da o marka için "bagli" görünen kanallara yaz; günlük sınırlara uy.
  Blog kanallarında mağazaya link YOK. urun_link yoksa metinde fiyat OLAMAZ. Her kanala ayrı, o kanala özgü metin."""


# ---------------------------------------------------------------------------
# Olay
# ---------------------------------------------------------------------------
def olay_oku() -> dict:
    ad = os.environ.get("GITHUB_EVENT_NAME", "")
    yol = os.environ.get("GITHUB_EVENT_PATH")
    veri = o.json_oku(Path(yol), {}) if yol else {}
    if ad == "workflow_dispatch":
        g = veri.get("inputs", {}) or {}
        return {"tur": "agent-calistir", "agent": g.get("agent", ""), "gorev": g.get("gorev") or "manuel", "kaynak": "manuel"}
    if ad == "repository_dispatch":
        return {"tur": veri.get("action"), **(veri.get("client_payload") or {})}
    if len(sys.argv) >= 2:  # yerel deneme: python3 araclar/calistir.py site-sagligi
        return {"tur": "agent-calistir", "agent": sys.argv[1], "gorev": sys.argv[2] if len(sys.argv) > 2 else "manuel", "kaynak": "manuel"}
    raise SystemExit("Olay bulunamadı")


# ---------------------------------------------------------------------------
# Ana akış
# ---------------------------------------------------------------------------
def main() -> int:
    olay = olay_oku()
    kapi = o.Kapi()
    try:
        durum = kapi.durum()
    except Exception as e:  # noqa: BLE001
        o.telegram_gonder(f"⚠️ Çalıştırıcı kontrol kapısına ulaşamadı; güvenlik için iş yapılmadı.\n{e}")
        return 1

    tur = olay.get("tur")
    if tur == "onay-sonucu":
        return onay_sonucu(olay, kapi, durum)
    if tur == "mesaj":
        return agent_calistir("yonetici", "patron-mesaji", "telegram", kapi, durum, mesaj=olay.get("metin", ""))
    if tur == "feed-kontrol":
        r = subprocess.run([sys.executable, "araclar/urun_listesi.py"], cwd=o.KOK, capture_output=True, text=True, timeout=300)
        satirlar = ["📦 Ürün listesi kontrolü (taslak üretilmedi)"]
        for m in o.markalar_yukle():
            try:
                v = json.loads((o.VERI / f"urunler-{m}.json").read_text(encoding="utf-8"))
                if v.get("hata"):
                    satirlar.append(f"• {m}: ❌ {v['hata']}")
                    continue
                foto = next((a.get("foto") for a in v.get("adaylar", []) if a.get("foto")), "")
                try:
                    gorsel_uret.foto_indir(foto)
                    foto_durum = "fotoğraf ✓"
                except Exception as e:  # noqa: BLE001
                    foto_durum = f"fotoğraf ❌ ({str(e)[:120]})"
                satirlar.append(f"• {m}: ✓ {v.get('toplam_urun', 0)} ürün, {len(v.get('adaylar', []))} aday · {foto_durum}")
            except Exception as e:  # noqa: BLE001
                satirlar.append(f"• {m}: ❌ okunamadı ({e})")
        rapor = "\n".join(satirlar)
        print(rapor, flush=True)
        o.telegram_gonder(rapor)
        return 0
    if tur == "meta-kontrol":
        import meta
        rapor = meta.kontrol_raporu()
        print(rapor, flush=True)  # gizli bilgi içermez: sadece marka, sayfa adı, izin durumu
        o.telegram_gonder(rapor)
        return 0
    if tur == "codex-giris":
        return codex_hesap.giris(kapi)
    if tur == "agent-calistir":
        return agent_calistir(olay.get("agent", ""), olay.get("gorev", "manuel"), olay.get("kaynak", "?"), kapi, durum)
    o.telegram_gonder(f"⚠️ Bilinmeyen olay türü: {tur}")
    return 1


def blog_bugun_yazildi(gorev: str) -> bool:
    """Blog Yazarı günde marka başına bir kez çalışır: elle erken başlatıldıysa takvimdeki çalışma tekrar yazmaz."""
    if not str(gorev).startswith("blog-"):
        return False
    marka = str(gorev)[5:]
    ikinci = marka.endswith("-2")  # ör. blog-ambalajshop-2: aynı markaya günün ikinci uzun yazısı
    marka = marka[:-2] if ikinci else marka
    bugun = o.zaman_bilgisi()["tarih"]
    dosya = o.KOK / "hafiza" / "blog-yazari" / "yazilanlar.jsonl"
    if not dosya.exists():
        return False
    uzun = toplam = 0
    for satir in dosya.read_text(encoding="utf-8").splitlines():
        try:
            k = json.loads(satir)
        except ValueError:
            continue
        if k.get("marka") == marka and str(k.get("tarih", "")).startswith(bugun):
            toplam += 1
            uzun += k.get("yayin_yeri") in ("blogger", "wordpress")
    return uzun >= 2 if ikinci else toplam > 0


def agent_calistir(ad, gorev, kaynak, kapi, durum, mesaj=None, duzeltme=None) -> int:
    kayit = o.agents_yukle()
    a = kayit.get("agents", {}).get(ad)
    if not a:
        o.telegram_gonder(f"⚠️ '{ad}' adında agent yok (görev: {gorev}).")
        return 1

    patron_istegi = mesaj is not None or duzeltme is not None or kaynak == "manuel"
    if durum.get("durduruldu") and mesaj is None:
        o.gunluk_yaz({"agent": ad, "tur": "atlandi", "gorev": gorev, "neden": "sistem durduruldu"})
        o.kaydet_ve_gonder(f"{ad}: atlandı (durduruldu)", ["hafiza"])
        return 0
    if not a.get("aktif") and not patron_istegi:
        o.gunluk_yaz({"agent": ad, "tur": "atlandi", "gorev": gorev, "neden": "agent pasif"})
        o.kaydet_ve_gonder(f"{ad}: atlandı (pasif)", ["hafiza"])
        return 0

    if ad == "video-uretici":
        # Takvim kancası: asıl iş aynı olayla tetiklenen .github/workflows/shorts-gece.yml'dedir (Claude çalışmaz).
        o.gunluk_yaz({"agent": ad, "tur": "tetik", "gorev": gorev, "not": "shorts-gece iş akışı başlatıldı"})
        try:
            kapi.nabiz(ad, True, gorev, "shorts-gece iş akışı başlatıldı")
        except Exception as e:  # noqa: BLE001
            print(f"nabız gönderilemedi: {e}", file=sys.stderr)
        o.kaydet_ve_gonder(f"{ad}: shorts-gece tetiklendi", ["hafiza"])
        return 0

    if ad == "blog-yazari" and kaynak == "takvim" and blog_bugun_yazildi(gorev):
        o.gunluk_yaz({"agent": ad, "tur": "atlandi", "gorev": gorev, "neden": "bu marka için bugün zaten yazıldı"})
        o.kaydet_ve_gonder(f"{ad}: atlandı ({gorev}: bugün zaten yazıldı)", ["hafiza"])
        try:  # nöbetçi "bitirmedi" alarmı vermesin: atlanan iş de tamamlanmış sayılır
            kapi.nabiz(ad, True, gorev, "bugün zaten yazıldı, atlandı")
        except Exception as e:  # noqa: BLE001
            print(f"nabız gönderilemedi: {e}", file=sys.stderr)
        return 0

    calisma_hazirla()
    if ad == "yonetici":
        o.json_yaz(o.VERI / "kapi_durum.json", durum)
    hazirlik_hatalari = hazirlik_calistir(ad, a)

    istem = istem_olustur(ad, a, gorev, kaynak, mesaj, duzeltme, hazirlik_hatalari)
    baslangic = time.time()
    sonuc = claude_calistir(a, istem)
    notlar: list[str] = []
    # Bekçi ön kontrolü: reddedilecek taslak varsa ajana hataları verip BİR KEZ otomatik düzelttir
    # (24 Kasım: 'Tacâmuri'/'Crăciun' yüzünden iki marka sessizce düşmüştü).
    if not sonuc["hata"] and ad != "yonetici":
        red = bekci_on_kontrol()
        if red:
            duz = claude_calistir(a, istem + "\n\n" + bekci_duzeltme_istemi(red))
            notlar.append("🔁 Ürün Bilgi Bekçisi ilk taslakta sorun buldu; ajan otomatik düzeltti: "
                          + "; ".join(f"{d}: {h[0]}" for d, h in red.items())[:500])
            if not duz["hata"] and duz["metin"].strip():
                sonuc = duz
    # Blog yazıları patrona gitmeden önce BAĞIMSIZ bir editörden geçer (yazanı kendi kendine notlandırmaz).
    if not sonuc["hata"] and ad == "blog-yazari":
        sorunlar = editor_kontrol()
        if any(sorunlar.values()):
            duz = claude_calistir(a, istem + "\n\n" + editor_duzeltme_istemi(sorunlar))
            notlar.append("🔁 Editör ilk taslakta sorun buldu; yazar düzeltti.")
            if not duz["hata"] and duz["metin"].strip():
                sonuc = duz
            sorunlar = editor_kontrol()
        editor_notu_yaz(sorunlar)
    sure = round(time.time() - baslangic)

    geri_alinan = o.izinsiz_degisiklikleri_geri_al(izinli_yollar(ad))
    if geri_alinan:
        notlar.append("🛡 İzin dışı dosya değişiklikleri geri alındı: " + ", ".join(geri_alinan[:5]))
    if ad == "yonetici":
        notlar += ayar_kontrol(kayit, patron_istegi=mesaj is not None)

    ciktilar = ciktilari_isle(ad, a, kapi, durum)
    rapor = sonuc["metin"].strip()
    basarili = not sonuc["hata"]

    bildir = a.get("bildir", "her-zaman")
    sorun = (not basarili) or rapor.startswith("⚠") or bool(ciktilar["hatalar"]) or bool(notlar)
    if mesaj is not None or duzeltme is not None or kaynak == "manuel" or bildir == "her-zaman" \
            or (bildir == "sorun-varsa" and sorun):
        o.telegram_gonder(rapor_hazirla(ad, a, rapor, ciktilar, notlar, basarili))

    o.gunluk_yaz({
        "agent": ad, "tur": "calisma", "gorev": gorev, "kaynak": kaynak, "basarili": basarili,
        "sure_sn": sure, "rapor": rapor[:2000], "onaylar": ciktilar["onaylar"], "eylemler": ciktilar["eylemler"],
        "tetiklenen": ciktilar["tetiklenen"], "hatalar": ciktilar["hatalar"] + hazirlik_hatalari,
        "notlar": notlar,
        "gorsel": ciktilar.get("notlar", []),
    })
    kaydedildi = o.kaydet_ve_gonder(f"{a['ad']}: {gorev}", ["hafiza", "config/agents.json"])
    if not kaydedildi:
        # Sessiz kayıp yok: iş kırmızıya düşer, "Hata alarmı" adımı patrona Telegram'dan haber verir.
        print(f"{ad} ({gorev}): sonuç depoya kaydedilemedi", file=sys.stderr)
        basarili = False
    if kaynak == "takvim":
        try:
            kapi.nabiz(ad, basarili, gorev, rapor[:300])
        except Exception as e:  # noqa: BLE001
            print(f"nabız gönderilemedi: {e}", file=sys.stderr)
    return 0 if kaydedildi else 1


# ---------------------------------------------------------------------------
# Onay sonucu
# ---------------------------------------------------------------------------
def onay_sonucu(olay, kapi, durum) -> int:
    onay_id, karar = olay.get("onay_id"), olay.get("karar")
    try:
        kayit = kapi.onay_getir(onay_id)
    except Exception as e:  # noqa: BLE001
        o.telegram_gonder(f"⚠️ Onay kaydı okunamadı ({onay_id}): {e}")
        return 1
    ad = kayit.get("agent", "bilinmeyen")
    geri_bildirim = {"onay_id": onay_id, "baslik": kayit.get("baslik"), "zaman": o.zaman_bilgisi()["tarih"],
                     "icerik": str(kayit.get("icerik", ""))[:800]}

    if karar == "evet":
        # Cloudflare KV bölgeler arası gecikmeli güncellenir: onay düğmesine basıldıktan hemen sonra GitHub'ın
        # okuduğu kopya birkaç saniye eski ("bekliyor") olabilir. Sadece bu durumda kısa aralıklarla tekrar oku.
        for _ in range(9):
            if kayit.get("durum") != "bekliyor":
                break
            time.sleep(float(os.environ.get("ONAY_TEKRAR_SN", "10")))
            try:
                kayit = kapi.onay_getir(onay_id)
            except Exception:  # noqa: BLE001
                pass
        if kayit.get("durum") != "onaylandi":
            o.telegram_gonder(f"⚠️ '{kayit.get('baslik')}' onaylı görünmüyor (durum: {kayit.get('durum')}); uygulanmadı.")
            return 1
        if durum.get("durduruldu"):
            kapi.onay_sonuc(onay_id, "bekletildi", "sistem durduruldu")
            o.telegram_gonder(f"⏸ '{kayit.get('baslik')}' uygulanmadı çünkü sistem durdurulmuş.")
            return 0
        try:
            eylem = kayit.get("eylem") or {}
            if eylem.get("tur") == "meta_paylas":
                # Eski taslak paylaşılmaz: görseli eski yöntemle yapılmış ya da fiyatı değişmiş olabilir (patron kuralı:
                # bütün görseli ChatGPT çizer). Bir günden eski sosyal medya taslağı yeniden hazırlanmalı.
                yas_saat = (time.time() * 1000 - float(kayit.get("zaman") or 0)) / 3_600_000
                if kayit.get("zaman") and yas_saat > 20:
                    raise RuntimeError(f"taslak {int(yas_saat)} saat önce hazırlanmış (eski görsel/fiyat olabilir); "
                                       "paylaşılmadı. Sosyal Medya yarın güncel ChatGPT görseliyle yeniden hazırlar.")
                # Paylaşımdan HEMEN önce sitenin o anki verisiyle son kontrol (fiyat değişmiş olabilir).
                try:
                    katalog = urun_dogrula.canli_katalog(eylem.get("marka"))
                except Exception as e:  # noqa: BLE001
                    raise RuntimeError(f"ürün bilgisi canlı doğrulanamadı, güvenlik için paylaşılmadı ({e})")
                h = urun_dogrula.kontrol(eylem, katalog)
                if h:
                    raise RuntimeError("⛔ Ürün Bilgi Bekçisi durdurdu (site verisi değişmiş): " + "; ".join(h[:6]))
            aciklama = uygula.uygula(kayit.get("eylem"))
            kapi.onay_sonuc(onay_id, "uygulandi", aciklama)
            o.telegram_gonder(f"✅ Uygulandı: {kayit.get('baslik')}\n{aciklama}")
            geri_bildirim["karar"] = "onaylandi"
        except Exception as e:  # noqa: BLE001
            kapi.onay_sonuc(onay_id, "hata", str(e))
            o.telegram_gonder(f"❌ Uygulanamadı: {kayit.get('baslik')}\nSebep: {e}")
            geri_bildirim["karar"] = "onaylandi-ama-hata"
            geri_bildirim["hata"] = str(e)[:300]
    elif karar == "hayir":
        geri_bildirim["karar"] = "reddedildi"
    elif karar == "duzelt":
        geri_bildirim.update(karar="duzeltme-istendi", not_=olay.get("not", ""))
    else:
        o.telegram_gonder(f"⚠️ Bilinmeyen onay kararı: {karar}")
        return 1

    # Öğrenme döngüsü: patronun her kararı agent'ın hafızasına yazılır.
    gb_yolu = o.HAFIZA / ad / "geri-bildirim.jsonl"
    gb_yolu.parent.mkdir(parents=True, exist_ok=True)
    with gb_yolu.open("a", encoding="utf-8") as f:
        f.write(json.dumps({k.rstrip("_"): v for k, v in geri_bildirim.items()}, ensure_ascii=False) + "\n")
    o.gunluk_yaz({"agent": ad, "tur": "onay", **{k.rstrip("_"): v for k, v in geri_bildirim.items()}})
    o.kaydet_ve_gonder(f"{ad}: onay {geri_bildirim['karar']}", ["hafiza"])

    if karar == "duzelt":
        return agent_calistir(ad, "duzeltme", "onay", kapi, durum, duzeltme={
            "onceki_onay_id": onay_id,
            "baslik": kayit.get("baslik"), "ozet": kayit.get("ozet"), "icerik": kayit.get("icerik"),
            "foto_url": kayit.get("foto_url"), "eylem": kayit.get("eylem"),
            "patronun_notu": olay.get("not", ""),
        })
    return 0


# ---------------------------------------------------------------------------
# Hazırlık
# ---------------------------------------------------------------------------
def bekci_on_kontrol() -> dict[str, list[str]]:
    """Onay dosyalarındaki paylaşım taslaklarını Bekçi'den geçirir. {dosya_adı: [hatalar]} (boş = hepsi temiz)."""
    red: dict[str, list[str]] = {}
    for dosya in sorted((o.CIKTI / "onaylar").glob("*.json")):
        try:
            eylem = json.loads(dosya.read_text(encoding="utf-8")).get("eylem")
        except Exception as e:  # noqa: BLE001
            red[dosya.name] = [f"JSON okunamadı: {e}"]
            continue
        if (eylem or {}).get("tur") not in ("meta_paylas", "kanal_paylas"):
            continue
        try:
            h = uygula.dogrula(eylem) + urun_dogrula.kontrol(eylem)
            h = [x for x in h if "günlük sınırı" not in x]  # sınır düzeltmeyle çözülmez
        except Exception as e:  # noqa: BLE001
            h = [f"kontrol yapılamadı: {e}"]
        if h:
            red[dosya.name] = h[:8]
    return red


EDITOR = {"ad": "Blog Editörü", "egitim": "agents/blog-yazari/EDITOR.md", "model": "sonnet",
          "zaman_asimi_dk": 8, "araclar": ["Read", "Glob", "Grep"]}


def _blog_onaylari() -> list:
    sonuc = []
    for dosya in sorted((o.CIKTI / "onaylar").glob("*.json")):
        try:
            g = json.loads(dosya.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        e = g.get("eylem") or {}
        if e.get("tur") == "kanal_paylas" and e.get("kanal") in ("blogger", "wordpress", "tumblr"):
            sonuc.append((dosya, g, e))
    return sonuc


def editor_kontrol() -> dict[str, list[str]]:
    """Her blog taslağını ayrı bir editör çağrısıyla denetler. {dosya: [sorunlar]} (boş liste = sorunsuz)."""
    sonuc: dict[str, list[str]] = {}
    for dosya, g, e in _blog_onaylari():
        istem = (f"Marka: {e.get('marka')} · Kanal: {e.get('kanal')}\n"
                 f"Katalog dosyası (ürün bilgisi kontrolü için): calisma/veri/katalog-{e.get('marka')}.json\n\n"
                 f"BAŞLIK: {e.get('baslik', '')}\n\nMETİN (HTML):\n{e.get('metin', '')}\n\n"
                 "Sadece JSON döndür: {\"sorunsuz\": true|false, \"sorunlar\": [\"Türkçe kısa madde\", ...]}")
        r = claude_calistir(EDITOR, istem)
        if r["hata"]:
            sonuc[dosya.name] = ["editör kontrolü yapılamadı: " + r["metin"][:200]]
            continue
        m = re.search(r"\{.*\}", r["metin"], re.S)
        try:
            v = json.loads(m.group(0)) if m else {}
        except ValueError:
            v = {}
        if not isinstance(v, dict) or "sorunsuz" not in v:
            sonuc[dosya.name] = ["editör cevabı okunamadı"]
            continue
        sonuc[dosya.name] = [] if v.get("sorunsuz") else [str(x)[:300] for x in (v.get("sorunlar") or ["belirtilmemiş sorun"])][:8]
    return sonuc


def editor_duzeltme_istemi(sorunlar: dict[str, list[str]]) -> str:
    satirlar = ["## EDİTÖR DÜZELTME TURU (çalıştırıcıdan)",
                "Bağımsız editör aşağıdaki blog taslaklarında sorun buldu. Sadece bu dosyaları düzelt (aynı dosya adı), "
                "diğerlerine dokunma. Kurallar aynı: fiyat yok, mağaza linki yok, site adı düz metin, uzunluk sınırı. "
                "Bitince kısa Türkçe rapor ver."]
    for d, h in sorunlar.items():
        if h:
            satirlar.append(f"- calisma/cikti/onaylar/{d}:")
            satirlar += [f"    • {x}" for x in h]
    return "\n".join(satirlar)


EDITOR_TEMIZ: set[str] = set()  # bu çalışmada editörden sorunsuz geçen blog taslakları (otomatik yayına aday)


def editor_notu_yaz(sorunlar: dict[str, list[str]]) -> None:
    """Editörün kararını onay mesajının başına yazar; patron her yazıyı okumadan karar verebilsin."""
    for dosya, g, e in _blog_onaylari():
        h = sorunlar.get(dosya.name)
        if h is None:
            continue
        if h:
            not_ = "⚠️ EDİTÖR UYARISI — onaylamadan önce bak:\n• " + "\n• ".join(h)
        else:
            EDITOR_TEMIZ.add(dosya.name)
            not_ = ("✅ Bütün kontrollerden geçti: sistem (fiyat yok, mağaza linki yok, site adı var, uzunluk tamam) "
                    "+ bağımsız editör (bilgi doğruluğu, Romence, tutarlılık).")
        g["ozet"] = not_ + "\n\n" + str(g.get("ozet", ""))
        dosya.write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")


def bekci_duzeltme_istemi(red: dict[str, list[str]]) -> str:
    satirlar = ["## OTOMATİK DÜZELTME TURU (çalıştırıcıdan)",
                "Ürün Bilgi Bekçisi (sabit kod) aşağıdaki taslakları REDDEDECEK. Sadece bu dosyaları düzelt, diğerlerine "
                "dokunma. Kural: görsele ve metne giren her kelime/sayı ürünün başlığı, açıklaması, özellikleri, kategorisi "
                "veya markanın onaylı metinlerinde geçmeli. Uymayan kelimeyi ürün verisindeki karşılığıyla değiştir ya da "
                "çıkar; ürünü/fiyatı değiştirme. Blog yazısı (kanal_paylas) hatasıysa: kısa ise yeni gerçek bilgi, örnek, "
                "tablo veya SSS ekleyerek uzat (dolgu yok, hedefin en az 150 kelime üstüne çık); fiyat varsa sil; site adı "
                "eksikse sona düz metin 'Unde găsești' paragrafı ekle. Bitince kısa Türkçe rapor ver."]
    for d, h in red.items():
        satirlar.append(f"- calisma/cikti/onaylar/{d}:")
        satirlar += [f"    • {x}" for x in h]
    return "\n".join(satirlar)


def calisma_hazirla() -> None:
    shutil.rmtree(o.CALISMA, ignore_errors=True)
    for k in (o.VERI, o.CIKTI / "onaylar", o.CIKTI / "eylemler", o.CIKTI / "tetikle"):
        k.mkdir(parents=True, exist_ok=True)


def hazirlik_calistir(ad: str, a: dict) -> list[str]:
    hatalar = []
    for komut in a.get("hazirlik") or []:
        if not komut.startswith("python3 araclar/"):
            hatalar.append(f"izin verilmeyen hazırlık komutu: {komut}")
            continue
        try:
            r = subprocess.run(shlex.split(komut), cwd=o.KOK, capture_output=True, text=True, timeout=300,
                               env={**os.environ, "AGENT_ADI": ad})
            if r.returncode != 0:
                hatalar.append(f"{komut}: {(r.stderr or r.stdout)[-400:].strip()}")
        except subprocess.TimeoutExpired:
            hatalar.append(f"{komut}: 5 dakikada bitmedi")
    if hatalar:
        (o.VERI / "hazirlik-hatalari.txt").write_text("\n".join(hatalar), encoding="utf-8")
    return hatalar


def izinli_yollar(ad: str) -> list[str]:
    if ad == "yonetici":
        return ["config/agents.json", "hafiza/yonetici/"]
    return [f"hafiza/{ad}/"]


# ---------------------------------------------------------------------------
# İstem
# ---------------------------------------------------------------------------
def istem_olustur(ad, a, gorev, kaynak, mesaj, duzeltme, hazirlik_hatalari) -> str:
    z = o.zaman_bilgisi()
    seviye = a.get("seviye", 0)
    veri_dosyalari = sorted(p.name for p in o.VERI.glob("*") if p.is_file())
    hafiza_klasoru = o.HAFIZA / ad
    hafiza_dosyalari = sorted(str(p.relative_to(o.KOK)) for p in hafiza_klasoru.rglob("*") if p.is_file()) \
        if hafiza_klasoru.exists() else []

    b = [
        f"Sen \"{a['ad']}\" agent'ısın (kod adı: {ad}).",
        f"Yetki seviyen: {seviye} — {o.SEVIYE_ACIKLAMA[seviye]}.",
        f"Şu an: {z['tarih']} {z['saat']} (Bükreş), {z['gun']}.",
        f"Görev: {gorev}  (tetikleyen: {kaynak})",
        "",
        "Önce CLAUDE.md (anayasa) ve eğitim talimatlarına göre hareket et.",
        f"Hazırlık verileri (calisma/veri/): {', '.join(veri_dosyalari) or 'yok'}",
    ]
    if hazirlik_hatalari:
        b.append("⚠️ Bazı veriler toplanamadı (calisma/veri/hazirlik-hatalari.txt). Raporunda belirt.")
    b.append(f"Kalıcı hafızan ({hafiza_klasoru.relative_to(o.KOK)}/): {', '.join(hafiza_dosyalari[-30:]) or 'henüz boş'}")
    b.append("Patronun geçmiş kararları hafızandaki geri-bildirim.jsonl dosyasındadır; varsa mutlaka oku ve ondan öğren.")

    if mesaj is not None:
        b += ["", "PATRONUN TELEGRAM MESAJI:", '"""', mesaj, '"""',
              "Bu mesaja cevap ver. Cevabın doğrudan patrona gidecek."]
    if duzeltme is not None:
        b += ["", "DÜZELTME İSTENDİ. Patron önceki taslağını şu notla geri çevirdi:",
              json.dumps(duzeltme, ensure_ascii=False, indent=2),
              "Nota göre taslağı yeniden hazırla ve yeniden onaya sun. Notta öğrendiğin genel bir kural varsa "
              "hafızandaki ogrenilenler.md dosyasına ekle."]

    b += ["", "ÇIKTI SÖZLEŞMESİ",
          "- Son cevabın = patrona Telegram'dan gidecek rapor. Türkçe, kısa, düz metin."]
    if seviye >= 1:
        b += ["- Onaya sunulacak her iş için calisma/cikti/onaylar/ klasörüne AYRI bir JSON dosyası yaz:",
              ONAY_SEMASI, "  İzinli eylem türleri:", EYLEM_TURLERI,
              f"- Bir çalışmada en fazla {MAKS_ONAY} onay."]
    else:
        b.append("- Seviye 0'sın: onay veya eylem dosyası YAZMA. Sadece rapor ver.")
    if seviye >= 2:
        b.append('- Doğrudan uygulanacak iş: calisma/cikti/eylemler/<ad>.json → {"aciklama": "...", "eylem": {...}}')
        if a.get("dogrudan_eylemler") is not None:
            b.append(f"  Doğrudan uygulayabileceğin eylem türleri SADECE: {', '.join(a['dogrudan_eylemler'])}. "
                     "Diğer her şey onaya gider.")
    if ad == "yonetici":
        b += ["- Başka bir agent'ı çalıştırmak için: calisma/cikti/tetikle/<ad>.json → "
              '{"agent": "kod-adi", "gorev": "görev adı veya kısa talimat"}',
              "- Ayar değişikliği için config/agents.json dosyasını düzenleyebilirsin (yapıyı bozma). "
              "Yetki yükselten değişiklikler sadece patron açıkça istediyse kabul edilir."]
    return "\n".join(b)


# ---------------------------------------------------------------------------
# Claude
# ---------------------------------------------------------------------------
def claude_calistir(a: dict, istem: str) -> dict:
    egitim = (o.KOK / a["egitim"]).read_text(encoding="utf-8")
    araclar = list(a.get("araclar") or (["Read", "Glob", "Grep", "Write", "Edit"] + list(a.get("ek_araclar") or [])))
    komut = [
        "claude", "-p",
        "--allowedTools", ",".join(araclar),
        "--output-format", "json",
        "--permission-mode", "dontAsk",
        "--no-session-persistence",
        "--append-system-prompt", egitim,
    ]
    if a.get("model"):
        komut += ["--model", a["model"]]
    dk = int(a.get("zaman_asimi_dk", 10))
    try:
        r = subprocess.run(komut, input=istem, cwd=o.KOK, capture_output=True, text=True,
                           timeout=dk * 60, env=o.claude_ortami())
    except subprocess.TimeoutExpired:
        return {"hata": True, "metin": f"❌ {a['ad']} {dk} dakikada bitiremedi (zaman aşımı)."}
    except FileNotFoundError:
        return {"hata": True, "metin": "❌ Claude Code kurulu değil (npm install -g @anthropic-ai/claude-code)."}
    return claude_ciktisini_coz(r.stdout, r.stderr, r.returncode, a["ad"])


def claude_ciktisini_coz(stdout: str, stderr: str, kod: int, ad: str) -> dict:
    veri = None
    for satir in reversed((stdout or "").strip().splitlines()):
        try:
            veri = json.loads(satir)
            break
        except json.JSONDecodeError:
            continue
    if isinstance(veri, dict) and "result" in veri:
        hata = bool(veri.get("is_error")) or veri.get("subtype") not in (None, "success")
        metin = str(veri.get("result") or "").strip() or "(agent boş cevap verdi)"
        return {"hata": hata, "metin": (f"❌ {ad} hata verdi: " + metin) if hata else metin}
    ayrinti = (stderr or stdout or "").strip()[-600:]
    return {"hata": True, "metin": f"❌ {ad} çalıştırılamadı (çıkış kodu {kod}).\n{ayrinti}"}


# ---------------------------------------------------------------------------
# Denetim ve çıktılar
# ---------------------------------------------------------------------------
def ayar_kontrol(eski: dict, patron_istegi: bool) -> list[str]:
    yeni = o.agents_yukle()
    if yeni == eski:
        return []
    hatalar = o.agents_dogrula(yeni)
    if hatalar:
        o.git("checkout", "--", "config/agents.json", kontrol=False)
        return ["⚠️ Ayar değişikliği geçersizdi, geri alındı:\n- " + "\n- ".join(hatalar[:5])]
    fark, yukseltme = o.agents_farki(eski, yeni)
    if yukseltme and not patron_istegi:
        o.git("checkout", "--", "config/agents.json", kontrol=False)
        return ["🛡 Yönetici patron isteği olmadan yetki yükseltmeye çalıştı; geri alındı:\n" + "\n".join(fark)]
    return ["🛠 Ayar değişikliği:\n" + "\n".join(fark)] if fark else []


def bekci_red_kaydet(ad: str, taslak: dict, hatalar: list[str]) -> None:
    """Bekçinin reddi de agent'ın öğrenme kaynağıdır (patronun kararları gibi geri-bildirim.jsonl'a yazılır)."""
    yol = o.HAFIZA / ad / "geri-bildirim.jsonl"
    yol.parent.mkdir(parents=True, exist_ok=True)
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"zaman": o.zaman_bilgisi()["tarih"], "baslik": taslak.get("baslik"),
                            "karar": "bekci-reddetti", "hatalar": hatalar[:10],
                            "metin": str((taslak.get("eylem") or {}).get("metin", ""))[:800]},
                           ensure_ascii=False) + "\n")


def _site_isi(ad: str, eylem) -> bool:
    """Canlı siteye yapılacak iş mi (SEO metni, başlık, sayfa)? Bunlar yazılımcıya gider."""
    return ad == "seo-analist" and (eylem or {}).get("tur") not in ("kanal_paylas", "meta_paylas")


def ciktilari_isle(ad: str, a: dict, kapi, durum) -> dict:
    s = {"onaylar": [], "eylemler": [], "tetiklenen": [], "hatalar": [], "notlar": []}
    seviye = a.get("seviye", 0)

    for i, dosya in enumerate(sorted((o.CIKTI / "onaylar").glob("*.json"))):
        if seviye < 1:
            s["hatalar"].append(f"{dosya.name}: seviye 0 onay sunamaz")
            continue
        if i >= MAKS_ONAY:
            s["hatalar"].append(f"en fazla {MAKS_ONAY} onay; fazlası atlandı")
            break
        try:
            g = json.loads(dosya.read_text(encoding="utf-8"))
            eylem = g.get("eylem")
            h = uygula.dogrula(eylem)
            if h:
                raise ValueError("; ".join(h))
            h = urun_dogrula.kontrol(eylem)
            if h:
                bekci_red_kaydet(ad, g, h)
                raise ValueError("⛔ Ürün Bilgi Bekçisi durdurdu: " + "; ".join(h[:6]))
            if (ad == "blog-yazari" and a.get("otomatik_blog_yayini") and dosya.name in EDITOR_TEMIZ
                    and (eylem or {}).get("tur") == "kanal_paylas" and not durum.get("durduruldu")):
                # Patron kararı (10.12.2026): sistem + bekçi + bağımsız editörden temiz geçen blog yazısı onay
                # beklemeden yayınlanır. Sorunlu olan (editör uyarısı, bekçi, günlük sınır) onaya gider.
                try:
                    s["eylemler"].append(f"{g.get('baslik') or dosya.stem} → {uygula.uygula(eylem)}")
                    continue
                except Exception as x:  # noqa: BLE001
                    s["notlar"].append(f"otomatik yayın olmadı, onaya sunuluyor: {str(x)[:200]}")
            ozet = g.get("ozet", "")
            if (eylem or {}).get("tur") == "meta_paylas" and gorsel_uret.etkin():
                _t = time.time()
                gs = gorsel_uret.hazirla(g, eylem, kapi)
                _not = (f"görsel [{eylem.get('marka')}]: süre={int(time.time() - _t)}sn deneme={gs.get('deneme')} "
                        f"gecti={gs.get('gecti')} atlandi={gs.get('atlandi')} sorunlar={gs.get('sorunlar')}")
                print(_not, flush=True)
                s["notlar"].append(_not[:600])
                if not gs.get("url"):
                    # Patron kesin talimatı: onaya giden her paylaşım çerçeveli ChatGPT görseliyle gelir.
                    # Görselsiz (sadece site fotoğraflı) taslak onaya GÖNDERİLMEZ.
                    neden = gs.get("atlandi") or "; ".join(gs.get("sorunlar") or ["bilinmeyen neden"])
                    raise ValueError(f"görsel üretilemedi ({neden[:200]}) — taslak onaya gönderilmedi. "
                                     f"Tekrar için Telegram'a '{eylem.get('marka')} sosyal medya yeniden hazırla' yaz.")
                eylem["urun_foto"] = eylem.get("urun_foto") or eylem.get("foto_url")
                eylem["foto_url"] = g["foto_url"] = gs["url"]
                if (a.get("otomatik_sosyal_yayin") and gs.get("gecti") and not durum.get("durduruldu")):
                    # Patron kararı (11.12.2026): "artık bana paylaşımlar için onay gönderme, direkt yayınla".
                    # Bekçiden ve görsel denetiminden temiz geçen paylaşım onay beklemeden yayınlanır;
                    # görsel denetimi geçmezse veya paylaşım hata verirse eskisi gibi onaya gider.
                    try:
                        s["eylemler"].append(f"{g.get('baslik') or dosya.stem} → {uygula.uygula(eylem)}")
                        continue
                    except Exception as x:  # noqa: BLE001
                        s["notlar"].append(f"otomatik paylaşım olmadı, onaya sunuluyor: {str(x)[:200]}")
                if gs.get("gecti"):
                    ozet = f"🖼 Görsel ChatGPT modeliyle üretildi ve otomatik denetimden geçti ({gs['deneme']}. deneme).\n" + ozet
                else:
                    ozet = ("⚠️ GÖRSEL DENETİMDEN GEÇMEDİ — onaylamadan önce dikkatle bak:\n• "
                            + "\n• ".join(gs.get("sorunlar") or ["bilinmeyen sorun"]) + "\n" + ozet)
            if a.get("patrona_sorma"):
                # Patron kesin talimatı (13.12.2026): "bana ihtiyaç duymayan ... bütün çalışmalar hatasız eksiksiz
                # tamamlansın". Otomatik yayınlanamayan taslak patrona GİTMEZ: site işi yazılımcı listesine, diğerleri
                # agent'ın bir sonraki çalışmada düzelteceği klasöre konur.
                if "zaten yayında" in " ".join(s["notlar"][-1:]):
                    # Tekrar konu düzeltmeyle düzelmez (blog-yazari 20.12 raporu): düzeltilecek klasörüne konmaz,
                    # aksi halde agent her çalışmada silemediği aynı taslakla uğraşır. Taslak atılır, kayıt düşülür.
                    s["notlar"].append(f"{g.get('baslik') or dosya.stem} → konu zaten yayında, taslak atıldı")
                    continue
                hedef = o.HAFIZA / ad / ("yazilimciya" if _site_isi(ad, eylem) else "duzeltilecek")
                hedef.mkdir(parents=True, exist_ok=True)
                g["_neden"] = "; ".join(s["notlar"][-1:]) or ozet[:300]
                (hedef / dosya.name).write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")
                s["notlar"].append(f"{g.get('baslik') or dosya.stem} → patrona sorulmadı, {hedef.name}/ klasörüne kondu")
                continue
            onay_id = kapi.onay_olustur({
                "agent": ad, "agent_ad": a["ad"], "baslik": g.get("baslik") or dosya.stem,
                "ozet": ozet, "icerik": g.get("icerik", ""),
                "foto_url": g.get("foto_url") or (eylem or {}).get("foto_url"),
                "eylem": eylem, "kaynak_dosya": dosya.name,
                "paylasim_saati": (o.markalar_yukle().get((eylem or {}).get("marka", ""), {}).get("paylasim_saati")
                                   if (eylem or {}).get("tur") == "meta_paylas" else None),
            })
            s["onaylar"].append(f"{g.get('baslik') or dosya.stem} [{onay_id}]")
        except Exception as e:  # noqa: BLE001
            s["hatalar"].append(f"{dosya.name}: {e}")

    for dosya in sorted((o.CIKTI / "eylemler").glob("*.json")):
        if seviye < 2:
            s["hatalar"].append(f"{dosya.name}: doğrudan eylem için seviye 2 gerekli; uygulanmadı")
            continue
        if durum.get("durduruldu"):
            s["hatalar"].append(f"{dosya.name}: sistem durdurulmuş; uygulanmadı")
            continue
        try:
            g = json.loads(dosya.read_text(encoding="utf-8"))
            izinli = a.get("dogrudan_eylemler")  # agent'a özel: seviye 2 olsa da sadece bu türleri doğrudan uygular
            tur = (g.get("eylem") or {}).get("tur", "bilgi")
            if izinli is not None and tur not in izinli:
                s["hatalar"].append(f"{dosya.name}: '{tur}' bu agent için doğrudan uygulanamaz "
                                    f"(izinli: {', '.join(izinli)}); onaya sunulmalı")
                continue
            s["eylemler"].append(f"{g.get('aciklama', dosya.stem)} → {uygula.uygula(g.get('eylem'))}")
        except Exception as e:  # noqa: BLE001
            s["hatalar"].append(f"{dosya.name}: {e}")

    tetik = sorted((o.CIKTI / "tetikle").glob("*.json"))
    if tetik and ad != "yonetici":
        s["hatalar"].append("sadece Yönetici başka agent'ı tetikleyebilir")
        tetik = []
    agents = o.agents_yukle().get("agents", {})
    for dosya in tetik[:MAKS_TETIKLE]:
        try:
            g = json.loads(dosya.read_text(encoding="utf-8"))
            hedef = g.get("agent")
            if hedef not in agents or hedef == "yonetici":
                raise ValueError(f"geçersiz hedef agent: {hedef}")
            if durum.get("durduruldu"):
                raise ValueError("sistem durdurulmuş")
            if not o.github_dagit("agent-calistir", {"agent": hedef, "gorev": str(g.get("gorev", "manuel"))[:300], "kaynak": "manuel"}):
                raise RuntimeError("GitHub tetiklemeyi kabul etmedi")
            s["tetiklenen"].append(f"{agents[hedef]['ad']} ({g.get('gorev', 'manuel')})")
        except Exception as e:  # noqa: BLE001
            s["hatalar"].append(f"{dosya.name}: {e}")
    return s


KISA_RAPORLU = {"blog-yazari", "sosyal-medya"}  # işleri zaten onay kartıyla gelir; uzun rapor sohbeti doldurur


def rapor_hazirla(ad, a, rapor, c, notlar, basarili) -> str:
    if ad == "sosyal-medya" and basarili and c["eylemler"] and not c["hatalar"]:
        p = [f"📣 {a['ad']}: {len(c['eylemler'])} paylaşım otomatik yayınlandı (bekçi + görsel denetiminden geçti)."]
        p += [f"• {x}" for x in c["eylemler"]]
        if c["onaylar"]:
            p.append(f"📥 {len(c['onaylar'])} paylaşım denetim uyarısıyla onayınıza geldi.")
        return "\n".join(p + notlar)
    if ad == "blog-yazari" and basarili and c["eylemler"] and not c["hatalar"]:
        p = [f"📗 {a['ad']}: {len(c['eylemler'])} yazı otomatik yayınlandı (editör kontrolünden geçti)."]
        p += [f"• {x}" for x in c["eylemler"]]
        if c["onaylar"]:
            p.append(f"📥 {len(c['onaylar'])} yazı editör uyarısıyla onayınıza geldi.")
        return "\n".join(p + notlar)
    if ad in KISA_RAPORLU and basarili and not c["hatalar"] and not c["eylemler"]:
        if c["onaylar"]:
            return "\n".join([f"📥 {a['ad']}: {len(c['onaylar'])} iş onaya geldi; Onayınıza sunuldu, kartlar aşağıda."] + notlar)
        uyari = [s for s in rapor.splitlines() if s.strip().startswith("⚠️")][:2]
        return "\n".join([f"🤖 {a['ad']}: bugün onaya iş çıkmadı."] + uyari + notlar)
    ikon = "🧭" if ad == "yonetici" else ("🤖" if basarili else "❌")
    p = [f"{ikon} {a['ad']}", "", rapor]
    if c["onaylar"]:
        p += ["", f"📥 Onayınıza sunuldu ({len(c['onaylar'])}): ayrı mesajlarda düğmeleriyle geliyor."]
    if c["eylemler"]:
        p += ["", "✅ Uygulandı:"] + [f"• {x}" for x in c["eylemler"]]
    if c["tetiklenen"]:
        p += ["", "▶️ Başlatıldı:"] + [f"• {x}" for x in c["tetiklenen"]]
    if c["hatalar"]:
        p += ["", "⚠️ İşlenemeyen çıktılar:"] + [f"• {x}" for x in c["hatalar"][:6]]
    if notlar:
        p += [""] + notlar
    return "\n".join(p)


if __name__ == "__main__":
    sys.exit(main())
