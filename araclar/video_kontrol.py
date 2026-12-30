#!/usr/bin/env python3
"""Video Kontrol Ajanı — her Short yayından ÖNCE bitmiş videoyu inceler.

Patron talimatı (10 Aralık 2026): "ürün haricinde bir yorum, saçma bir şey olmasın". Patron her videoyu kontrol
edemez; bu ajan son kapıdır. Geçmeyen video YAYINLANMAZ (meta["yayinla"] = False).

Ne yapar:
  1. Videodan kareler çıkarır (≈1,5 sn'de bir + son kare), zaman damgalı iki kontak sayfası yapar.
  2. Claude'a (ayrı, bağımsız oturum) kareleri, ürünün GERÇEK fotoğrafını, ekrandaki tüm yazıları, seslendirme
     metnini, YouTube başlığını ve açıklamasını verir; aşağıdaki listeye göre karar ister.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import ortak as o

ISTEM = """Sen {marka_ad} markasının (Romanya; {kitle}) YouTube Shorts KALİTE ve RİSK denetçisisin.
Patron videoları tek tek izleyemiyor; sen geçirirsen video otomatik yayınlanır. Şüphede KALDIR.

Dosyaları Read ile aç:
- Videonun kareleri (zaman damgalı kontak sayfaları): {sayfalar}
- Ürünün sitedeki GERÇEK fotoğrafı: {urun}

Ürün adı (sitedeki): {urun_adi}
Hikâye türü: {tur}
Ekrandaki yazılar (sahne sırasıyla): {yazilar}
Romence seslendirme (sahne sırasıyla): {sesler}
YouTube başlığı: {baslik}
YouTube açıklaması:
{aciklama}

KONTROL LİSTESİ — her maddeyi tek tek değerlendir:
1. ÜRÜN: Videodaki ürün her sahnede gerçek fotoğraftaki ürünle aynı tür ve tanınır mı? Başka bir ürün tipi gösteriliyor mu?
   Son sahnede ürünün tamamı ve {marka_ad} logosu/site adı görünüyor mu?
2. KONU BÜTÜNLÜĞÜ: Kanca sorusu, seslendirme ve sahneler bu ürünle ilgili ve birbiriyle tutarlı mı? (Ör. çanta ürününde
   pizza sorusu = KALDI.) Hikâye mantıklı bir sırayla ürüne bağlanıyor mu?
3. SAÇMALIK / KONU DIŞI: Ürünle ilgisiz yorum, şaka, nesne, sahne var mı? Mantıksız bir şey (ör. kapağı kapanmayan kutu,
   havada duran nesne, ters kullanım) var mı?
4. İDDİA / HUKUK: Fiyat, ürün adında olmayan sayı, "cel mai bun", garanti, sağlık/gıda güvenliği iddiası, rakip adı veya
   karşılaştırma, "producător", sahte müşteri yorumu izlenimi var mı? Bilinen bir film karakterine/markaya/gerçek kişiye
   benzeyen karakter var mı? Kutunun/ürünün/tabelanın/kıyafetin üstünde BAŞKA BİR FİRMANIN logosu, markası veya ticari
   adı var mı (telif/marka hakkı — varsa KALDI; sadece {marka_ad} logosu ve ürünün kendi hazır baskısı olabilir)? Uygunsuz, korkutucu, alaycı içerik var mı?
5. DİL: Romence yazılar ve seslendirme dilbilgisi ve anlam olarak doğru ve doğal mı (ă â î ș ț)?
6. GÖRSEL KALİTE: Bozuk el/yüz, garip nesne, yapay zekâ görselinin içinde yazı/harf, okunmayan veya üst üste binen
   yazı, kesilmiş başlık var mı?
7. BAŞLIK/AÇIKLAMA: Ürünle tutarlı, doğru ve yanıltıcı olmayan bir metin mi? Bağlantı ürün sayfası mı?
   (Bağlantı sitenin kendi ürün feed'inden gelir; adres yolunun /urun/ veya /produs/ olması sorun DEĞİLDİR.)
   Bugünün sezon/gündem diyezleri ({sezon}) ve #romania / #pentrutine / #iarna patron kararıyla (29.12.2026) bilinçli eklenir,
   başlığın başındaki sezon ön eki ({sezon_on_ek}, Emmar'da kışın "❄️ Iarna:") de öyle: bunlar İLGİSİZ DİYEZ veya sorun SAYILMAZ.
7b. ALTYAZI: Her sahnenin altında o sahnenin Romence seslendirmesi altyazı olarak (beyaz yazı, koyu şerit) görünüyor mu?
   Altyazı seslendirme metniyle aynı olmalı. KURAL (patron 30.12.2026): videoda yazı YALNIZ ALTTA olur (altyazı şeridi);
   üstte başlık/yazı varsa KALDI (üstteki marka LOGOSU görseli ve yapay zekâ görüntüsü dışında). "Ekrandaki yazılar" listesi
   sahne planıdır, ekranda görünmesi GEREKMEZ.
   Seslendirmesi olan bir sahnede altyazı yoksa veya altyazı başka bir şey söylüyorsa KALDI.
8. İZLENEBİLİRLİK: İlk saniye merak uyandırıyor mu? 1-10 puan ver.

SADECE şu JSON ile cevap ver:
{{"gecti": true/false, "puan": 1-10, "sorunlar": ["Türkçe kısa sorun"], "oneriler": ["Türkçe kısa öneri"]}}
1-7 arasındaki herhangi bir maddede ciddi sorun varsa gecti=false."""


def kareler(mp4: Path, klasor: Path, aralik: float = 1.5) -> list[Path]:
    sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(mp4)], capture_output=True, text=True).stdout.strip() or 0)
    zamanlar = [round(t * aralik + 0.4, 2) for t in range(int(sure / aralik) + 1) if t * aralik + 0.4 < sure - 0.3]
    zamanlar.append(round(max(sure - 0.4, 0), 2))
    resimler = []
    for t in zamanlar:
        p = klasor / f"k-{t:05.2f}.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(mp4), "-frames:v", "1",
                        "-vf", "scale=360:-1", str(p)], check=False)
        if p.exists():
            resimler.append((t, p))
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except OSError:
        f = ImageFont.load_default()
    sayfalar = []
    for s in range(0, len(resimler), 6):
        grup = resimler[s:s + 6]
        c = Image.new("RGB", (3 * 370, 2 * 680), "white")
        for i, (t, p) in enumerate(grup):
            im = Image.open(p)
            x, y = (i % 3) * 370, (i // 3) * 680
            c.paste(im, (x, y + 30))
            ImageDraw.Draw(c).text((x + 8, y + 2), f"{t:.1f} sn", font=f, fill="black")
        yol = klasor / f"sayfa-{s // 6 + 1}.jpg"
        c.save(yol, quality=85)
        sayfalar.append(yol)
    return sayfalar


def kontrol(mp4: Path, urun_foto: Image.Image, urun_adi: str, tur: str, yazilar: list[str], sesler: list[str],
            baslik: str, aciklama: str, marka_ad: str = "AmbalajShop.ro",
            kitle: str = "HoReCa ambalaj satıcısı") -> dict:
    klasor = Path(tempfile.mkdtemp(prefix="vk-", dir=o.CALISMA))
    urun = klasor / "urun.jpg"
    urun_foto.convert("RGB").save(urun, quality=90)
    sayfalar = kareler(mp4, klasor)
    try:
        import sezon_diyez as _sd
        _sz = _sd.sezon()
    except Exception:  # noqa: BLE001
        _sz = ([], "")
    istem = ISTEM.format(sayfalar=", ".join(str(p) for p in sayfalar), urun=urun, urun_adi=urun_adi, tur=tur,
                         yazilar=json.dumps(yazilar, ensure_ascii=False), sesler=json.dumps(sesler, ensure_ascii=False),
                         baslik=baslik, aciklama=aciklama, marka_ad=marka_ad, kitle=kitle,
                         sezon=" ".join(_sz[0]) or "-", sezon_on_ek=_sz[1] or "-")
    komut = ["claude", "-p", "--allowedTools", "Read", "--output-format", "json", "--permission-mode", "dontAsk",
             "--no-session-persistence", "--model", "sonnet"]
    try:
        r = subprocess.run(komut, input=istem, cwd=o.KOK, capture_output=True, text=True, timeout=600,
                           env=o.claude_ortami())
        sonuc = ""
        for satir in reversed((r.stdout or "").strip().splitlines()):
            try:
                sonuc = json.loads(satir).get("result", "")
                break
            except json.JSONDecodeError:
                continue
        d = json.loads(sonuc[sonuc.find("{"):sonuc.rfind("}") + 1])
        return {"gecti": bool(d.get("gecti")), "puan": d.get("puan"), "sorunlar": d.get("sorunlar") or [],
                "oneriler": d.get("oneriler") or []}
    except Exception as e:  # noqa: BLE001
        return {"gecti": False, "puan": None, "sorunlar": [f"video kontrolü yapılamadı: {e}"], "oneriler": []}
