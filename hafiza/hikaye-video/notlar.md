# Hikâye videosu — çalışma notları (agent kendi notları)

## 2026-12-23 — video kuyruğa konmadı
- Ürün: Cupă pentru Desert Arissa, 230 cc (kuyruk 05). Kahraman pastacı (kırmızı kazak) + sakallı arkadaş + kurye.
- Klip 1 (sorun, vitrin boş, "Atâtea deserturi și nicio cupă?!") İYİ. Flow projesi "Ara 23 - 10:43" (matiskutu, /u/4/), Mac ~/Downloads/hikaye-2026-12-23-klip1.mp4.
- Klip 2 KULLANILMADI: kahraman 3.–6. sn'de ürünü uzun saplı kadeh/kupa (stemmed coupe glass) gibi gösteriyor; gerçek ürün kısa ayaklı geniş kâse (Kural 9).
- Kredi bitti: 3 resim üretimi (x2) + 2 video sonrası 50 → 0. Resim panelinde "0 kredi" yazmasına rağmen Nano Banana 3 resimleri kredi düşmüş görünüyor. Bundan sonra: resimlerden sonra ve video öncesi avatar menüsünden krediyi kontrol et; resim denemelerini 1–2 ile sınırla.
- Teslimat resminde ürün şekli için iyi çalışan yöntem: sadece ürün fotoğrafını referans ekle (sahne resmini referans ekleme, model aynısını kopyalıyor) + "wide, low round bowl, much wider than tall, short wide pedestal foot" tarifi.
- Klip 2 promptuna mutlaka ekle: "short, wide pedestal foot, NO stem, not a wine glass, not a goblet, not a cocktail glass"; "squeeze" yerine "gently presses the rim".
- Dosya yükleme: Flow'da "Medya yükle" yerel dosya penceresi açıyor; önce HTMLInputElement.click yakalanıp input DOM'a eklenir, sonra file_upload ile /mnt/user-data/outputs/... dosyası yüklenir.

## 2026-12-24 — kuyruk 07 (Cutie Paste Natur cu Fereastra)
- Klip 1 iki kez "Üçüncü taraf içerik sağlayıcıların menfaatleri nedeniyle..." hatası verdi (kredi düşmedi). Sorun resmindeki aşçı (kıvırcık saç + aşçı şapkası + bakır tencereli bistro) büyük ihtimalle bilinen bir animasyon karakterine benzetildi.
- Çözüm: sorun resmini, klip 2'de sorunsuz geçen teslimat resmini referans vererek "kurye ve koliyi kaldır, aynı aşçı, yanına arkadaş" diye düzenlettim; arkadaş kadın (yeşil hırka). Bu resimle klip 1 geçti. Bundan sonra: önce teslimat resmini üret, sorun resmini ondan türet; promptta "Pixar" yazma, "original characters" yaz.
- Nano Banana 3 resimleri (x2, 4 kez) bu sefer kredi düşürmedi; 2 başarılı video = 20 kredi.

## 2026-12-24 akşam — Nea Ursuz S1B01 (office hesabı)
- Konuşmalı klip yöntemi: Video → Frames (Kareler), 9:16, Veo 3.1 Lite x1. Promptta "@" yazınca varlık seçici açılır → "Nea Ursuz"
  karakterini (Algenib custom sesi) prompta çip olarak ekle; Start'a başlangıç karesini koy. Ses karakterden gelir.
- Nano Banana 3, x1 = 0 kredi (6 resim, kredi düşmedi).
- K7 ("radyo kısık enstrümantal müzik çalıyor" + oturan yalnız adam karesi) 2 kez "third-party content providers" hatası (kredi
  düşmedi). Müzik çalma tarifi yazma; kare değiştir.
- İndirme: düzenleyici sayfasında tek <video> var; fetch → blob → a[download]. Kare indirmede küçük resim 288×512 geliyor (kontak
  için yeterli).

## 2026-12-24 19:10 — Flow hazırlık (0 kredi)
- Kredi 0 iken de Nano Banana 3 x1 resim ve "Edit" düzenlemesi çalışıyor (0 kredi). Kredisiz günde HAZIRLIK masası (karakter + başlangıç kareleri) yapılır.
- Yükleme: HTMLInputElement.prototype.click yakala → "Upload media"ya tıkla → find ile file input → file_upload'a Mac yolu DEĞİL, device_stage_files ile alınmış /mnt/user-data/uploads/Downloads/<ad> yolunu ver (Mac yolu reddediliyor).
- Resim indirme: düzenleyicide sağ üst indirme simgesi → "1K Original size" (ücretsiz; 2K/4K'ya dokunma) → Mac ~/Downloads'a <Başlık>_<id>.jpg iner, device_bash ile mv nu-... yap.
- Yan karakteri stil tutarlı üretmek: mevcut bir v1 karakter resmini ekle + "Use the reference ONLY for the art style: draw a completely different original character". Ioana/Andreea aynı yüz şablonundan çıktı → saç/kıyafetle ayır.
- Kare yüklenirken "+" tıklamak bazen eski bir varlığı açıyor; sayfa tam yüklenince (5 sn) tıkla.
