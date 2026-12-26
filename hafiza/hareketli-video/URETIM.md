# NEA URSUZ — ÜRETİM HATTI (yapım şirketi düzeni)

> ⚠️ 24.12.2026 18:44 patron kararı: dizi AmbalajShop kanallarında YAYINLANMAZ. Bitmiş bölüm shorts-kuyruk yerine `hafiza/hareketli-video/yayin-bekleyen/` klasörüne konur (CLAUDE.md).

Patron (24.12.2026): "gerçek bir prodüksiyon şirketi gibi bu işi ciddiye alalım" · "ambalajshop altında çalışsın,
izlenmelere göre profesyonelliğe geçeriz." → Bölümler AmbalajShop'un mevcut kanallarında yayınlanır (YouTube
"ambalajshop shop", TikTok @ambalajshop.ro, AmbalajShop Facebook + Instagram). Ayrı kanal açılmaz.

Ekip ve roller: agents/dizi-ekibi/EKIP.md (Yapımcı, Senarist, Yönetmen, Toplum Bilimci, Dil Editörü, Görüntü
Yönetmeni, Kurgucu/Ses, Kalite Şefi, Analist + ChatGPT ortak yazar + Google çekim). İnceleme rolleri bağımsız alt ajan.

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
- Sonra (EKIP.md sırası): ChatGPT ortak yazar (oturum varsa) → bağımsız alt ajanlar: YÖNETMEN (çekim listesi + plan
  ölçeği + kamera + süreklilik) ve TOPLUM BİLİMCİ + DİL EDİTÖRÜ. Hepsi ONAY verene kadar (en fazla 2 tur) çekime geçilmez.
  Yönetmenin çekim listesi senaryo dosyasına "ÇEKİM LİSTESİ" olarak eklenir.

## 2. HAZIRLIK MASASI (karakter + mekân + başlangıç kareleri) — kameraman + yönetmen
- Mekân kitabı: hafiza/hareketli-video/mekanlar/ (referans resim + sabitler). Mekân resmi yoksa ilk çekimde üretilip konur.
- Kontak sayfası + yönetmen onayı (EKIP.md §6 c) olmadan Veo'ya geçilmez.
- karakterler/*.png referanslarını kullan. Karakter ilk kez giriyorsa önce resmini üret, karakterler/'e koy (BENIOKU.md).
- Her klip için Nano Banana ile 9:16 başlangıç karesi: sahnedeki karakterlerin referans resmi malzeme olarak eklenir
  (sahne resmini referans ekleme — model kopyalıyor). Prompta: "original characters, same face as reference, no text,
  no logos, no brand names, all packaging plain and empty".
- Kare kontrolü: Nea Ursuz'un yüzü/bıyığı/kasketi referansla aynı mı? Yazı/logo var mı? Değilse yeniden üret (en fazla 2).

## 3. ÇEKİM MASASI (Veo) — her prompt = STİL BLOĞU + sahnedeki karakterlerin bloğu (karakterler/KARAKTER-PROMPTLARI.md, birebir) + sahne tarifi + replik — 21 klip/gün; hesap başına 4–5 klip; HESAPLAR.md "HESAP GÜVENLİĞİ" harfiyen
- HESAPLAR.md sırasıyla hesap seç; Veo 3.1 Lite · Kareler · 9:16 · x1 (10 kredi). Kredi defterine yaz.
- Prompt: İngilizce sahne tarifi + tırnak içinde Romence replik + konuşanın adı + "Lips perfectly synced. Natural human
  pace, no fast motion. No text on screen, no logos." Konuşan karakter, hesabın o karakter kaydıyla (sesiyle) verilir.
- Flow "üçüncü taraf içerik" hatası verirse: promptta ünlü/çizgi film çağrışımı yapan kelimeyi çıkar, "original characters"
  yaz, başlangıç karesini teslim/sorunsuz bir kareden türet (hikaye-video/notlar.md 24.12).

## 4. KALİTE MASASI (yayından önce, her klip; bitmiş bölüm ayrıca bağımsız KALİTE ŞEFİ alt ajanına gösterilir)
Her klipten 1 sn aralıklı kareler (el/temas anlarında 0,5 sn + ellerin büyütülmüş kırpıntısı) + sesi kontrol et. RET sebepleri:
- Bozuk parmak/el (altı/dört parmak, erimiş parmak), cismin içinden geçme (kapı, korkuluk, masa, duvar, başka karakter),
  şekil değiştiren/kaybolan/çoğalan nesne (YONETMEN-NOTLARI "FİZİK VE ANATOMİ").
- Nea Ursuz (veya diğer kalıcı karakter) referanstan farklı yüz/saç/bıyık/kıyafet; ses farklı.
- Ekranda yazı, logo, marka, okunur tabela. Açık ambalajın içinde yiyecek.
- Bozuk el/yüz, ani hızlı hareket, kopuk ses, replik söylenmemiş ya da yanlış söylenmiş.
- Romen kültürüne aykırı/rahatsız edici görüntü, Türk kültürüne ait görünen mekân/yemek.
Ret → agents/dizi-ekibi/EKIP.md "SORUN ÇÖZME MERDİVENİ" (6 basamak, kredi bitene kadar). İş durmaz. Kusurlu klip asla
yayınlanmaz; gün içinde bitmezse iyi klipler saklanır, ertesi gün kaldığı yerden devam edilir (dizi atlamaz), ⚠️ rapor.

## 5. KURGU MASASI
- python3 araclar/hikaye_video.py --ses-profili k01.mp4 … k21.mp4 → konuşma aralıklarını bul.
- plan.json: 0'dan 176 sn'ye (22 klip; 24.12 21:16 patron: en az 3 dk) BOŞLUKSUZ aralıklar, altyazı = replik (≤ ~40 karakter), tüyo anında "📒 Sfatul lui Nea Ursuz: …".
- python3 araclar/hikaye_video.py --klipler k01.mp4 … k21.mp4 --plan plan.json --tema nea-ursuz \
    --dizi-kart "Episodul următor:|<yarının başlığı>" --cikti nea-ursuz-<kod>.mp4
  (Faz A: --son-kart KULLANILMAZ; ekranda marka yerine "Nea Ursuz" etiketi çıkar. --tema nea-ursuz = dizinin sabit müziği.)
- Çıktıdan her 5 sn'de bir kare al (3 dk bölümde ~34 kare; kontak sayfası gibi ızgara yap) ve BAK (altyazı okunuyor mu, kesik var mı); ffprobe ile görüntü
  ve ses süresi eşit mi.

## 6. YAYIN MASASI
- shorts-kuyruk dalında sıradaki boş klasör (07, 08…): nea-ursuz-<kod>.mp4 + aynı adlı .json. JSON:
  {"klasor", "mp4", "dosya", "baslik": "Nea Ursuz #<n> – <başlık> #Shorts", "aciklama": "<1 cümle Romence özet>\n\nVoi ce
  ați fi făcut?\n\n#NeaUrsuz #animatie #umor #desenanimat #comedie #romania #romanesc #amuzant #funny #animation #<konu> #Shorts\nAnimație realizată cu inteligență artificială.",
  "urun_link": "nea-ursuz/<kod>?utm_campaign=hikaye", "blog": "", "puan": 9, "hikaye": true, "yapay_zeka": true,
  "dizi": "nea-ursuz", "bolum": "<kod>"}. DİYEZ: CLAUDE.md "DİYEZ (HASHTAG)" — TikTok/Instagram/Facebook metninde o platformun setini kullan (Instagram en fazla 5). kuyruk.json "videolar" sonuna da ekle. Commit + push (force YOK).
- Saatlik yükleme görevi "dizi" alanlı videoyu YouTube + TikTok'a koyar (Pinterest'e koymaz), FB + IG'yi GitHub koyar.
- Kayıt: yapilanlar.md satırı.

## 7. ÖLÇÜM MASASI (pazar)
ICERIK-HARITASI.md §7. olcum.md'ye yaz; en çok/en az izlenen bölümün nedeni tek satır.

## 8. PAZAR UZUN VİDEO (~20 dk, haftanın 7 bölümü — ICERIK-HARITASI §5 geçerlidir; bu bölümdeki eski film tarifinin yerine)
Haftanın 5 bölümünün ham klipleri (dizi kartları hariç) + Senaristin yazdığı 6–8 yeni klip (giriş "Săptămâna asta în
bloc…", bölümler arası bağlantılar, uzatılmış final) → python3 araclar/hikaye_video.py --klipler <hepsi sırayla>
--plan film-plan.json --tema nea-ursuz --dizi-kart "Săptămâna viitoare:|<yay adı>". (Okuyucu kareleri sırayla okur;
40 klipte de bellek sorunu yok.) Kuyruğa "film": true ile konur; yükleme görevi YouTube'a normal video olarak yükler
(3 dk'yı geçen dikey video Shorts sayılmaz), TikTok'a da.

## 9. SİNEMA VE KISA VİDEO ZANAATI (her masa uyar)
- İlk 1 sn: hareket + yüz + soru. Logo/intro/siyah ekranla başlanmaz. İlk kare = küçük resim.
- 2–3 sn kuralı: her 2–3 sn'de bir şey değişir (plan, ifade, yeni bilgi, ses vuruşu). Ölü an kırpılır.
- Hedef–engel–dönüş: her bölümde karakterin küçük bir hedefi, komik engeli, sıcak çözümü var.
- Plan dili: yakın (duygu) · orta (ilişki) · geniş (mekân). 180° kuralı, bakış yönü ve süreklilik korunur.
- Komedi: üç vuruş, espriden önce duraklama, espriden sonra tepki planı, karakterden doğan şaka.
- Ses: konuşma her şeyden önce net; müzik konuşmanın altında; espriden önce kısa sessizlik; ortam sesi gerçek.
- Altyazı: kısa, okunur, konuşmayla eş zamanlı, üst güvenli alanda (alttaki uygulama düğmelerine çarpmaz).
- Sessiz izlenebilirlik: ses kapalıyken de hikâye anlaşılmalı (çoğu kişi sessiz başlar).
- Tekrar izleme: final kancası ve dizi kartı merak bırakır; seri numarası başlıkta.
- Tutarlılık = güven: aynı yüz, aynı ses, aynı müzik, aynı açılış/kapanış sözü, aynı saat civarında yayın.
- Ölç ve öğren: her pazar en çok tutan unsuru (kanca türü, plan, şaka türü) bir sonraki haftada artır.

## Kod (bölüm kodu)
S1B00 = sezon 1 pilot, S1B01…S1B20 bölümler, S1C1…S1C4 cumartesi özetleri, S1F1…S1F4 pazar filmleri. Başlıktaki #n = S1B numarası (pilot #0).

## ALTYAZI KONTROLÜ (patron kesin talimatı 24.12.2026 22:36 — "hepsinde altyazı eksiksiz")
1. Her klip için: ffmpeg -i klip.mp4 -af silencedetect=noise=-28dB:d=0.3 -f null - → konuşma aralıkları.
2. plan.json'daki altyazı aralıkları bu konuşma aralıklarının HEPSİNİ kapsamalı (boşluk yok). Kapsamıyorsa altyazıyı böl/uzat.
3. Altyazı metni videodaki sözle aynı olmalı; Veo kelimeyi değiştirdiyse altyazı videoya göre düzeltilir.
4. Kurgudan sonra 1 sn aralıklı karelerde altyazının okunabilirliği (taşma, kesilme) kontrol edilir. Eksik → yayın YOK.


## KAPANIŞ KLİBİ — ABONE/PAYLAŞ ÇAĞRISI (patron 25.12.2026: "bunu amca istesin")
- Dosya: hafiza/hareketli-video/kanal/kapanis-cta.mp4 (bir kez üretilir, BÜTÜN bölümlerde aynı; ilk 3 sn kullanılır).
- Üretim: 1 Veo klibi (10 kredi), Nea Ursuz'un kayıtlı sesi (Algenib) olan hesapta, başlangıç karesi = kanal/avatar.jpg pozu (mutfak, sıcak amber ışık).
- Veo: "Close-up of Nea Ursuz in his warm kitchen, looking straight into the camera. In the first two seconds he raises one finger
  playfully and says clearly in Romanian: 'Abonează-te și dă mai departe!' then gives a cheeky wink and a warm smile. Calm natural
  movement, no text, no logos, hands with five normal fingers, nothing passes through objects."
- Kalite: söz 0,2–2,8 sn arasında bitmeli (silencedetect), dudak Nea Ursuz'da, parmak sayısı doğru. Söz farklı çıktıysa
  --kapanis-cta ile videodaki gerçek sözü altyazıla.
- Kurgu: --kapanis-klip hafiza/hareketli-video/kanal/kapanis-cta.mp4 (zil yerine klibin kendi sesi; altyazı + "NEA URSUZ · Episodul următor" bandı araçta).

## BÜYÜK DOSYA YÜKLEME (3,8 MB sınırı aşımı, 25.12.2026)
- file_upload çağrı başına ≤3,8 MB. Çözüm: `split -b 3500000 -d -a 1 video.mp4 video.part` → sayfaya JS ile gizli `<input type=file id=parcaN>` ekle → her parçayı ayrı file_upload ile ver → JS'de `new File([parçalar], ad, {type:'video/mp4'})`, SHA-256'yı yereldekiyle karşılaştır → sitenin kendi file input'una `DataTransfer` ile ver + `change` olayı. YouTube Studio ve TikTok Studio'da çalıştı (20 MB, 3:30).
