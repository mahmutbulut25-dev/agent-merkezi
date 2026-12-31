# Facebook grup paylaşımı — KURALLAR (patron 21.12.2026: "bizim reklamlardan 1 tanesini günlük gruplarda paylaşabilir mi",
# "ambalajshop için yapalım", "gruplarda gruba göre paylaşım organize etmek gerekir", "nasıl bir yol izlemek gerekirse onu yapalım")

## Kim, nerede
- SADECE AmbalajShop.ro. SADECE "AmbalajShop.ro" SAYFASI olarak (gönderi kutusunda yazar AmbalajShop.ro olmalı; patronun kişisel
  profili ASLA). Facebook sağ üstte sayfa profili açık değilse profil değiştiriciden AmbalajShop.ro'ya geç; geçemiyorsan dur, ⚠️.
- Grup listesi ve sınıflar: GRUPLAR.md. Yeni grup: haftada en fazla 5 katılım, sadece A/B sınıfı, önce "Hakkında" kuralı okunur.
  Katılım sorusu çıkarsa dürüst cevap: "Furnizor pentru industria HoReCa: AmbalajShop.ro – ambalaje ... livrare în toată România."

## Tempo (patron 21.12 10:02: "gruplarda 1 paylaşım günde yap. ama bir çok grupta gruba göre farklı paylaşım yap")
- Her GRUPTA günde en fazla 1 paylaşım; her gün BİRÇOK grupta paylaşım (günde en fazla 6 grup), her gruba KENDİ konusuna göre farklı
  ürün + farklı metin. Aynı gün iki grupta aynı ürün/metin YOK.
- Grubun kuralı daha sıkıysa grubun kuralı geçerli: B sınıfı sadece izinli gün (HoReCa România → pazartesi, fiyat şart);
  C sınıfı (reklam yasak) 14 günde 1 linksiz bilgi. A sınıfında da aynı gruba üst üste gönderi yönetici onayında bekliyorsa yenisini atma.
- Gönderiler arasında en az 10 dakika bekle (art arda hızlı paylaşım Facebook'ta spam sayılır).
- Gönderi "yönetici onayı bekliyor" olabilir: normal. Reddedilen/silinen gönderi olursa o grubu 30 gün dinlendir, GRUPLAR.md'ye not.
- Grup havuzu: günde en fazla 3 yeni gruba katıl (sadece A/B, önce Hakkında kuralı) — havuz büyüdükçe günlük grup sayısı dolar.

## İçerik (gruba göre)
- GRUPLAR.md "Konu eşleşmesi": pizza grubu → pizza kutusu; cofetărie → tort/prăjitură kutuları; catering → caserole/platouri; vb.
- Görsel: AmbalajShop.ro Facebook SAYFASINDAKİ kendi reklam/paylaşım görsellerimizden biri (sayfa gönderisini aç, 1080×1350 görseli
  tarayıcıda blob olarak al, grup gönderisine dosya olarak ekle — paylaş/share YAPMA, çoğu grup share'i siler). Konuya uyan en yeni görsel.
- Metin: Romence, kısa ve net; HER GRUPTA FARKLI cümle (aynı metin → Facebook spam sayar). Ürün adı + set adedi + fiyat(lar) "lei / X buc"
  + "(prețuri cu TVA inclus)" + onaylı mesajdan biri + tek ürün linki. Fiyat ve özellik SADECE depodan:
  hafiza/sosyal-medya/urun-bilgi/ambalajshop.jsonl veya rehber/ambalajshop/chatgpt-feed.jsonl (price, aynı varyant). Emin değilsen fiyat yazma.
  Uydurma, "producător", rakip adı, abartı ("cel mai ieftin") YOK. Ambalaj boş gösterilir. python3 araclar/ro_kalite.py ile kontrol.
- Yayından önce gönderi kutusundaki metnin başını yakınlaştırıp kontrol et (ilk karakterler düşebiliyor).

## Hesaplayıcı gönderisi (23.12.2026)
- A sınıfı grupta o günkü ürün gönderisinin YERİNE hesaplayıcı paylaşılabilir: günde en fazla 2 grup, aynı grupta 21 günde 1.
  Kural, link, metin ve görsel: hafiza/hesaplayici/PAYLASIM.md (önce sayfanın açıldığını doğrula; metinde fiyat yok).

## Etkileşim
- Yorumlara/mesajlara CEVAP YOK, kimseyi etiketleme, admin'e mesaj yok (gerçek kişilerle temas yasağı).
- Her çalışmada son 14 günün grup gönderilerimizin yorumlarını OKU; yeni soru/yorum varsa patrona raporda: grup + kısa özet (Türkçe) +
  gönderi adresi — patron kendisi cevaplar.
- Uyarı, kısıtlama, "spam" bildirimi, CAPTCHA → hemen dur, ⚠️ rapor.

## Kayıt
paylasilanlar.md: | tarih | grup | ürün | fiyat yazıldı mı | durum (yayında/onay bekliyor/silindi) | gönderi adresi |

## Teknik not (21.12 öğrenildi)
- Metni `type` ile yazma: diyalog kapanabiliyor/odak kayıyor. Doğrusu: composer diyaloğunu bul (role=dialog + contenteditable + "Gönderi oluştur"),
  görseli O DİYALOGUN input[type=file]'ına DataTransfer ile ekle, sonra editöre focus + ClipboardEvent('paste', text/plain) ile metni yapıştır.
  Sayfadaki ilk input[type=file] yorum kutusuna ait olabilir — asla diyalog dışındaki input'u kullanma.
- Linkin sonundaki büyük harfli parça "bahsetme" önerisi açabilir: metinde boş bir yere tıklayıp kapat, editörde mention olmadığını kontrol et.
- Sayfa fotoğraf ızgarasında fbid eşlemesi kayabiliyor: görseli almadan önce fotoğraf sayfasını ekran görüntüsüyle doğrula.
- Yeni katılınan gruba aynı gün paylaşım yapılmaz (agresif görünmesin); ertesi gün başlanır.
- (22.12) Görsel seçerken köşedeki küçük uygulama fotoğrafına da bak: içinde yiyecek olan reklam görseli (ör. Doner Box, Pungi covrigi,
  Cutie natur cu fereastră) "ambalaj boş" kuralı gereği gruplarda KULLANILMAZ. Temiz (boş) görseller: Fish & Chips, Meniu PP Combi,
  Set Bis, Cutii Premium aurii tort, Palete lemn, Caserolă 187L, Cupă Minerva, Cutii tort aurii square.
- (22.12) "Yayında" yazmadan önce grubun /my_pending_content/ sayfasına bak: akışta görünen gönderi onayda olabilir (177998876170268 öyleydi).
- (22.12) Sayfa fotoğraf ızgarası → fbid: [role=main] a[href*="fbid="] sırası ekrandaki ızgarayla birebir eşleşti; yine de fotoğraf sayfasında ekran görüntüsüyle doğrula.
- (23.12) Feed fiyatları 23.12'de ~%10 arttı; sayfadaki eski reklam görsellerinde eski fiyat yazıyor. Görseldeki fiyat güncel feed fiyatıyla BİREBİR
  değilse o görsel kullanılmaz (yanlış fiyat paylaşılmaz) — o gün sadece fiyatı tutan görsel + hesaplayıcı (görselde fiyat yok) paylaşılır.
- (23.12) Gönderiden ~10 dk sonra /my_posted_content, /my_pending_content ve /my_removed_content kontrol et: kaldırılan gönderi akışta görünmeye devam edebilir.
- (23.12) Yerel PNG görsel: /mnt/user-data/outputs/ altına kopyala, diyalogdaki input[type=file]'ı find ile bul, file_upload ile ekle (çalıştı).
- (24.12) Fiyatı güncel feed'i tutan sayfa görselleri: Pungă Kraft Natur cu mâner plat (105,70 lei, 1024×1536) ve Suport 2 pahare (48,21 lei). Diğer ızgara görselleri eski fiyatlı. Görsel ızgarası ambalajshop.ro/photos_by; fotoğraf görüntüleyicide ArrowRight sonraki görsele geçer.
- (24.12) Uzun bekleme sırasında Chrome sekme grubu kapanabiliyor: tabs_context_mcp(createIfEmpty) ile yeni sekme al (sessionStorage görselleri kaybolur — önce gönderilecek görselleri kullan).
- (25.12) Tatil günlerinde (25–26.12, 1.1 vb.) 'pleacă în aceeași zi' mesajı yanıltıcı olabilir → 'Livrare în toată România' / 'Fără comandă minimă' kullanıldı. file_upload için diyalog input'una JS ile aria-label ver, find ile ref al.
- (26.12) Chrome'da Facebook başka bir sayfa profilinde (Kağıt Çanta Dünyası) açık olabiliyor: her çalışmada önce sol üst/yorum kutusundaki adı kontrol et, profil menüsünden AmbalajShop.ro'ya geç. /my_posted_content sayfa gönderilerini göstermiyor — yorum kontrolü gönderi adresini açıp [role=article][aria-label] okuyarak yapılır.
- (29.12) Chrome bekleme (sleep) sırasında sekmeyi uyutuyor/yeniden açıyor: sekme kimliği değişir, sessionStorage VE facebook.com localStorage'ı da boşalabilir (localStorage'a koyduğun görsel kayboldu → fetch(null) HTML döndü, görsel eklenmedi). Doğrusu: her gönderiden hemen önce aynı sekmede photos_by → fotoğrafı aç → sessionStorage'a al → gruba git → ekle; eklemeden önce `if(!du) throw` kontrolü yap ve ekran görüntüsünde görselin diyalogda göründüğünü doğrula.
- (29.12) Başlangıç profili 'Novapak Ambalaje Srl' olabilir (profil menüsünde en üstteki = açık profil). AmbalajShop.ro'ya geç, iş bitince en üsttekine geri dön.
- (30.12) Profil KONTROLÜ YORUM/ONAY KONTROLÜNDEN ÖNCE yapılır: /my_pending_content başka profilde 'Gösterilecek gönderi yok' der (yanıltıcı). photos_by'da [role=main] a[href*="fbid="] ilk linki kapak fotoğrafı olabilir — ızgaranın ilk görseli 2. link. Gönderi yorumları JS ile [role=article][aria-label] okunarak toplu (browser_batch) kontrol edilir; fetch ile HTML'den okunmaz (yorumlar dinamik).
- (31.12) Chrome eklentisi iki gün üst üste (30.12 ve 31.12) gönderiler arasındaki uzun beklemede koptu (31.12: Bash sleep 4–5 dk sonrası; Mac uykuya geçiyor olabilir). Beklemeyi tek uzun sleep ile yapma: 10 dk aralığı tarayıcıda kısa adımlarla doldur (ör. her 60–90 sn'de bir browser_batch içinde birkaç 10 sn'lik computer wait + hafif bir javascript çağrısı; tek batch 2 dakikayı geçerse zaman aşımı verir). Ayrıca: gezinmeden hemen sonra left_click ile başlayan batch 'Couldn't determine which page' hatası verebiliyor → batch'i bir screenshot ile başlat.
