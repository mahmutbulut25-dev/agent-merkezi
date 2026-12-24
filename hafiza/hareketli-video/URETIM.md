# NEA URSUZ — ÜRETİM HATTI (yapım şirketi düzeni)

Patron (24.12.2026): "gerçek bir prodüksiyon şirketi gibi bu işi ciddiye alalım" · "ambalajshop altında çalışsın,
izlenmelere göre profesyonelliğe geçeriz." → Bölümler AmbalajShop'un mevcut kanallarında yayınlanır (YouTube
"ambalajshop shop", TikTok @ambalajshop.ro, AmbalajShop Facebook + Instagram). Ayrı kanal açılmaz.

Her gün 6 masa sırayla çalışır. Bir masa geçmezse bölüm bir sonraki masaya GEÇMEZ.

## 1. YAZI MASASI (senarist)
- Bugünün bölümünü ICERIK-HARITASI.md §5–6 ve bolumler/<sezon-hafta>.md'den al (yapilanlar.md'deki son bölümden sonraki).
- Haftanın senaryo dosyası yoksa ÖNCE onu yaz (S1-H1.md biçiminde: 4 klip, İngilizce sahne + Romence replik + Türkçe
  anlam, tüyo, kanca). Cumartesi/pazar günü bir sonraki haftanınkini de yaz.
- Senaryo kontrol listesi (hepsi EVET olmalı):
  [ ] Dünkü kancanın devamıyla açılıyor, yarına kanca bırakıyor.
  [ ] Başı-ortası-sonu var; ilk 3 sn'de soru/şaşkınlık var.
  [ ] Tanıdık Romen gündelik hayatı (ICERIK-HARITASI §3 KULLAN listesi), KAÇIN listesinden hiçbir şey yok.
  [ ] En az 1 gerçek gülme anı; Nea Ursuz kaba/kızgın değil; kimse aşağılanmıyor.
  [ ] Tüyo genel, doğru, zararsız; sağlık/elektrik/gaz/finans/hukuk tavsiyesi yok.
  [ ] Faz A: reklam repliği, ürün adı, link, fiyat YOK. Ambalaj görünüyorsa BOŞ, yazısız, logosuz.
  [ ] Her klipte en fazla ~2 kısa replik (8 sn'ye sığar). Romence: python3 araclar/ro_kalite.py --dosya <replikler> --lt.

## 2. HAZIRLIK MASASI (karakter + başlangıç kareleri)
- karakterler/*.png referanslarını kullan. Karakter ilk kez giriyorsa önce resmini üret, karakterler/'e koy (BENIOKU.md).
- Her klip için Nano Banana ile 9:16 başlangıç karesi: sahnedeki karakterlerin referans resmi malzeme olarak eklenir
  (sahne resmini referans ekleme — model kopyalıyor). Prompta: "original characters, same face as reference, no text,
  no logos, no brand names, all packaging plain and empty".
- Kare kontrolü: Nea Ursuz'un yüzü/bıyığı/kasketi referansla aynı mı? Yazı/logo var mı? Değilse yeniden üret (en fazla 2).

## 3. ÇEKİM MASASI (Veo)
- HESAPLAR.md sırasıyla hesap seç; Veo 3.1 Lite · Kareler · 9:16 · x1 (10 kredi). Kredi defterine yaz.
- Prompt: İngilizce sahne tarifi + tırnak içinde Romence replik + konuşanın adı + "Lips perfectly synced. Natural human
  pace, no fast motion. No text on screen, no logos." Konuşan karakter, hesabın o karakter kaydıyla (sesiyle) verilir.
- Flow "üçüncü taraf içerik" hatası verirse: promptta ünlü/çizgi film çağrışımı yapan kelimeyi çıkar, "original characters"
  yaz, başlangıç karesini teslim/sorunsuz bir kareden türet (hikaye-video/notlar.md 24.12).

## 4. KALİTE MASASI (yayından önce, her klip)
Her klipten 1 sn aralıklı kareler + sesi kontrol et. RET sebepleri:
- Nea Ursuz (veya diğer kalıcı karakter) referanstan farklı yüz/saç/bıyık/kıyafet; ses farklı.
- Ekranda yazı, logo, marka, okunur tabela. Açık ambalajın içinde yiyecek.
- Bozuk el/yüz, ani hızlı hareket, kopuk ses, replik söylenmemiş ya da yanlış söylenmiş.
- Romen kültürüne aykırı/rahatsız edici görüntü, Türk kültürüne ait görünen mekân/yemek.
Ret → aynı klip 1 kez yeniden çekilir. Yine ret → bölüm bugün YAYINLANMAZ, yarın aynı bölüm (dizi atlamaz), ⚠️ rapor.

## 5. KURGU MASASI
- python3 araclar/hikaye_video.py --ses-profili k1.mp4 k2.mp4 k3.mp4 k4.mp4 → konuşma aralıklarını bul.
- plan.json: 0'dan 32 sn'ye BOŞLUKSUZ aralıklar, altyazı = replik (≤ ~40 karakter), tüyo anında "📒 Sfatul lui Nea Ursuz: …".
- python3 araclar/hikaye_video.py --klipler k1.mp4 k2.mp4 k3.mp4 k4.mp4 --plan plan.json --tema nea-ursuz \
    --dizi-kart "Episodul următor:|<yarının başlığı>" --cikti nea-ursuz-<kod>.mp4
  (Faz A: --son-kart KULLANILMAZ; ekranda marka yerine "Nea Ursuz" etiketi çıkar. --tema nea-ursuz = dizinin sabit müziği.)
- Çıktıdan 1, 5, 10, 15, 20, 25, 30, 34. sn karelerini al ve BAK (altyazı okunuyor mu, kesik var mı); ffprobe ile görüntü
  ve ses süresi eşit mi.

## 6. YAYIN MASASI
- shorts-kuyruk dalında sıradaki boş klasör (07, 08…): nea-ursuz-<kod>.mp4 + aynı adlı .json. JSON:
  {"klasor", "mp4", "dosya", "baslik": "Nea Ursuz #<n> – <başlık> #Shorts", "aciklama": "<1 cümle Romence özet>\n\nVoi ce
  ați fi făcut?\n\n#NeaUrsuz #viațadebloc #România #Shorts\nAnimație realizată cu inteligență artificială.",
  "urun_link": "nea-ursuz/<kod>?utm_campaign=hikaye", "blog": "", "puan": 9, "hikaye": true, "yapay_zeka": true,
  "dizi": "nea-ursuz", "bolum": "<kod>"}. kuyruk.json "videolar" sonuna da ekle. Commit + push (force YOK).
- Saatlik yükleme görevi "dizi" alanlı videoyu YouTube + TikTok'a koyar (Pinterest'e koymaz), FB + IG'yi GitHub koyar.
- Kayıt: yapilanlar.md satırı.

## 7. ÖLÇÜM MASASI (pazar)
ICERIK-HARITASI.md §7. olcum.md'ye yaz; en çok/en az izlenen bölümün nedeni tek satır.

## Kod (bölüm kodu)
S1B00 = sezon 1 pilot, S1B01…S1B20 bölümler, S1C1…S1C4 cumartesi özetleri. Başlıktaki #n = S1B numarası (pilot #0).
