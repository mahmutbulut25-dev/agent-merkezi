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
