# Nea Ursuz yapım notları (öğrenilen dersler)

## 26.12.2026
- Stil v2 servis kareleri Nano Banana 3'te ÇOK iyi çıktı: tek üretim + "Edit the reference image…" düzenlemeleriyle aynı mekân/yüz/kıyafet korunuyor
  (k03 → k18 bel plan → k10 lift → k11 yakın plan). Kare başına 1 düzenleme genelde yetiyor.
- Düzenleme bazen HİÇ değişmeden aynı resmi döndürüyor (k10 ilk düzeltme); talimatı "Change X only: …" diye tek değişikliğe indir.
- Fotogerçekçi arka planda Nano Banana sobaya/levhaya kendiliğinden dökme harf yazıyor → her kareyi yakınlaştır; küçük harfler OpenCV inpaint ile silinebilir (0 kredi).
- Veo, elde tutulan nesneyi klibin sonunda ÇOĞALTABİLİYOR (k11 7,5 sn'de ikinci fener) → son 1 sn'ye mutlaka bak, gerekirse kurguda kes.
- Bu ortamda konuşmayı yazıya döken araç yok (Hugging Face model indirme engelli) → söz kontrolü silencedetect + ağız açıklığı kareleriyle yapılır.
- ⚠️ "Olağan dışı etkinlik": JS kanca + yükleme yapılan sayfa oturumunda Veo başlatma; aynı Chrome'da iki Flow görevi aynı anda çalışmasın (HESAPLAR.md 26.12 dersi).

## 27.12.2026
- ✅ JS'SİZ DOSYA YÜKLEME BULUNDU: Flow sayfasında javascript_tool hiç kullanılmadan, yüklenecek resim ayrı bir sekmede (claude.ai artifact sayfası "Referans resmi", hash ile resim seçilir, iframe tam ekran yapılır) gösterilir → computer screenshot → mcp__claude-in-chrome__upload_image ile Flow kitaplık ızgarasına (Tüm medya görünümü, ~800,220) SÜRÜKLE-BIRAK. Flow bunu normal yükleme gibi alır. Karakter sayfasında bırakma ÇALIŞMAZ; önce kitaplığa bırak, sonra karakterde "Projeden ekle".
  Sınır: yüklenen resim ekran görüntüsü boyutunda (dikey kare ≈394x700) → doğrudan başlangıç karesi YAPILMAZ (bulanık); sadece referans olarak kullanılır, karenin kendisi o hesabın Nano Banana'sıyla "Recreate the first reference image…" diye yeniden üretilir (k03e, k18e, k10e onaylı karelere çok yakın çıktı).
- Luca karakter resmi = 3'lü sayfa (karakterler/luca-servis-sayfa.png: boy + 2 yüz) → tutarlılık iyi.
- Flow prompt kutusunda "@" yazınca içerik öğesi menüsü açılır; karakter seçilince çip metnin içine girer ("[Nea Ursuz] and [Mesterul Luca] are the two men…").
- Nano Banana avlu/arka plan karelerinde kendiliğinden okunur plaka ve araba rozeti üretiyor (k13 "G 87822") → arabayı yandan/arkadan çek, ızgara ve plaka kadraj dışı.
- Veo kadraj kenarına yabancı kişi sokabiliyor (k06: solda gri saçlı biri) → promptta "Nobody else is in the frame, no other people at the edges".
- Kişi başı resim sınırı (6) çabuk doluyor: hazırlık günü karakter + 5 kare = 6. Ret çıkan kareler ertesi güne kalır.

## 28.12.2026
- Flow "+" (İsteme ekle) menüsünden iki referans resim eklenip "Edit the first reference image… make his outfit exactly the same as in the second reference image" yazmak kıyafet düzeltmede çok iyi çalıştı (K07 yelek, K14 bere). JS'siz, yüklemesiz.
- Nano Banana düzenlemede araba açısını değiştirebiliyor ("show the same car from its rear three-quarter side… front plate outside the frame") → plaka/ızgara sorunu çözüldü (K13).
- Kapı ağzı (garaj içi) karelerinde Nano Banana tavana/kepenge tek tük beyaz leke koyuyor (Veo bunu iç mekânda kara çevirebilir) → her kapı ağzı karesinde üst şeridi yakınlaştır; "remove the two small white spots… change nothing else" tek düzenlemeyle temizleniyor (K08b, yalnız y≤218 değişti).
- Flow indirme menüsünde 1K = orijinal boyut (756x1344, ücretsiz); 2K/4K "yükselt" ister → TIKLAMA.

## 29.12.2026
- Mac'te İKİ Chrome bağlı ("Browser 1", "Browser 2"). Nea Ursuz Flow hesapları "Browser 2"de (mahmutbulut25 = /u/3/). "Browser 1"de ?authuser=mahmutbulut25 → varsayılan "novapak" hesabına düşüyor (Flow'da KULLANILMAZ) → orada hiçbir şeye tıklama, sekmeyi bırak.
- Resim düzenlemesi kütüphanede resmi aç → "Düzenle" → tek cümle "Remove all … Change nothing else" (0 kredi). Aynı resmin "Sürüm 2"si oluşur, çerçeve seçicide arama ile en son sürüm gelir.
- İki referanslı yeni kare: "+" → K13 karesi (mekân + Luca) + K16b (NU kıyafeti) → "On the LEFT: … from the second reference image; on the RIGHT: … from the first reference image" → çok tutarlı K3 karesi; K18 = K3 karesinin "Edit the reference image … change only poses" düzenlemesi.
- Nano Banana kapı eşiğindeki iç zemine kar/buz koyuyor → iç mekân karelerinde alt-sağ zemini de yakınlaştır.
- ⚠️ Veo iki kişilik planda "Unchiule… (duraklama) …" gibi duraklamalı repliklerde DURAKLAMAYA karşıdaki karakterin sözünü sokuyor (K18 ×2). Duraklamalı replik yazma; iki kişilik planda bir karakterin sözü uzunsa planı tek kişiye böl.
- "@" menüsü bazen kapanmış oluyor; karakter satırına tıklamadan önce ekran görüntüsüyle menünün açık olduğunu doğrula (bir kez karakter sayfası açıldı, hiçbir şey değiştirilmeden geri dönüldü).

## 30.12.2026
- Flow resim sayfasında resmin bir bölgesine tıklamak o SEGMENTİ seçiyor (ör. "Workshop floor") → yalnız o bölgeye talimat yazılıp "1 değişikliği uygula" ile düzenleniyor. Zemindeki karı silmek için çok temiz çalıştı (geri kalan resim değişmedi).
- Veo iki kişilik planda 5. saniyeden sonra kıyafet/aksesuarı bırakabiliyor (K20: Luca'nın beresi ~4,9 sn'de kayboldu). Her klipte bereyi son saniyeye kadar kontrol et.
- Kırpılan klipler toplam süreyi 2:50'nin altına düşürebilir: her gün toplamı hesapla (kart 4,6 dahil), eksik varsa sessiz B-roll ya da yeniden çekim planla.
- Chrome adları ("Browser 1/2") değişebiliyor; Nea Ursuz Chrome'u deviceId ca4774c7… ile seçilir, sonra avatar e-postası doğrulanır.
- Patron "bitince haber ver" istiyor: her çalışma sonunda kısa bildirim gönderilir.

## 31.12.2026
- Nano Banana kutucuğunda ⚠ ile başarısızlık: gerekçe metni kutucukta görünmüyor (JS/okuma yasak). Aynı dakikalarda "Sıraya alındı" kuyruğu görüldü → yoğunluk kaynaklı; 60+ sn bekleyip sadeleştirilmiş promptla ikinci deneme iki kez de başarılı. Toast'ı yakalamak için gönderdikten sonra 2–3 sn arayla ekran görüntüsü al.
- "Character reference sheet" (3'lü sayfa) istemi başarısız oldu; tek boy fotoğraf istemi çalıştı.
- Chrome araçlarını AYNI mesajda paralel çağırma → "Couldn't determine which page" hatası; ya sırayla ya da browser_batch içinde.
- Referanslı kare üretiminde Nano Banana arabayı tanınır bir gerçek modele (Trabant) çevirebiliyor → avlu karelerinde araba için K06 karesini referans ver VE "boxy hatchback, no vents" yaz.
- Kapı ağzından avluya bakan karede (K05) NU ve Luca kadrajda değil → K17 aynı kareyle çekilirken NU/Luca ekran dışı yazılır (Veo yoktan karakter üretmesin).
- Mac/Chrome oturum ortasında köprüden düşebiliyor; düşerse 30 dk bekle, sonra YARIM yaz.

## 01.01.2027
- Resim düzenlemede (Düzenle) yalnız "+" referans ekleyip genel talimat yazmak arabayı DEĞİŞTİRMEDİ (Sürüm 2 = aynı resim). Arabanın SEGMENTİNE tıklayıp o segmente talimat yazmak ("1 değişikliği uygula") arabayı değiştirdi — ama metinle tarif edilen araba başka bir gerçek modele (Corsa A) benzedi. Sonraki deneme: segment + K06 referansı birlikte, referanstaki arabanın özelliklerini (uzun, köşeli, dikdörtgen far, krom kapı kolu) metne yaz.
- Mac saati TR (UTC+3): Flow kütüphanesindeki "Bugün/Dün" 00:00 TR'de değişir. Günlük klip sınırını hem Bükreş hem TR gününe göre say; hangisi daha sıkıysa o geçerli.
- Mac gece (~23:00 Bükreş) iki kez köprüden düştü (indirme sonrası). Uzun bekleme yerine: çekimleri ard arda bitir, indirmeleri sona bırakma; her klibi üretim biter bitmez indir ve hemen stage et.
