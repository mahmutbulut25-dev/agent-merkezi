# Reddit + LinkedIn günlük paylaşım (patron 19.12.2026)
Patron: "canlı insanlara bulaşmadan internet mecrasında herşeyi yapabilirsin. reddit ve linkedin de hergün paylaşım yap. ambalajshopa link verirsen iyi olur. reddit için dikkatli ol. red yeme. ayrıca gazetecilere yani gerçek insanlara mesaj veya email gönderme"
## Genel
- Gerçek kişilere DM, e-posta, bağlantı isteği, yorum cevabı, etiketleme YOK. Başka kullanıcıların gönderilerine yorum YOK.
- Dil Romence; içerik bilgilendirici (rehber, ipucu, ölçü tablosu, malzeme farkı). Fiyat, stok, uydurma istatistik, "producător", rakip kötüleme YOK.
- Görselde başka firma logosu yok; ambalaj boş gösterilir. Konu o haftanın kümesi (dis-seo/PLAN.md takvimi).
- Kayıt: paylasilanlar.md'ye | tarih | platform | başlık | link var mı | adres |.
## Reddit (u/ambalajshop, sadece kendi topluluğumuz r/AmbalajeRomania)
- ⚠️ 19.12.2026: Claude'un tarayıcı araçları reddit.com'a erişemiyor (Chrome eklentisi ve uygulama tarayıcısı "site izinli değil"). Reddit adımını ATLA, tekrar deneme, raporda her gün yazma. Aşağıdaki kurallar erişim açılırsa geçerli.
- Günde 1 gönderi. Başka subreddit'e gönderi/çapraz paylaşım YOK (spam ve ban riski).
- Link kuralı: ambalajshop.ro linki haftada en fazla 2 gönderide ve gönderinin sonunda tek link; diğer günler linksiz, marka adı düz metin ("AmbalajShop.ro").
- Aynı metni/başlığı tekrar etme; son 30 günün başlıklarına bak. Reddit uyarı/kaldırma/kısıtlama görürsen o gün dur ve ⚠️ yaz.
## LinkedIn (AmbalajShop.ro şirket sayfası)
- Patron (19.12.2026): "linkedin benim hesabımda paylaşma ambalajshop hesabında paylaş" → Mahmut'un kişisel profilinde ASLA paylaşım, beğeni, yorum yok. Gönderi kutusunda "AmbalajShop.ro olarak paylaşılıyor" görünmüyorsa paylaşma.
- Günde 1 sayfa gönderisi (kişisel profilden değil). Link: ilgili ambalajshop.ro kategori/ürün sayfası veya blog rehberi (her gün 1 link serbest).
- Ayda 2 kez uzun yazı (makale) — haftanın ana rehberinin özeti.

## LinkedIn — Emmar.ro ve FerroShop.ro sayfaları (20.12.2026 açıldı, patron onayı)
- Emmar.ro: linkedin.com/company/emmar-ro (yönetici: /company/145624445/admin/) — tesisat, hırdavat, el aletleri, bahçe.
- FerroShop.ro: linkedin.com/company/ferroshop-ro (yönetici: /company/145636205/admin/) — PARTİ, KUTLAMA, DOĞUM GÜNÜ (21.12'den itibaren Crăciun/yılbaşı YOK).
- Tempo DENGELİ: her sayfaya günde 1 gönderi (AmbalajShop dahil toplam 3). Kurallar AmbalajShop ile aynı: sadece şirket sayfası
  olarak paylaş ("<Marka> olarak paylaşılıyor" görünmeli), kişisel profil ASLA; bilgi sadece o markanın feed/katalog verisinden ve
  hafiza/marka-baglam.md'den; marka karıştırma (Emmar=tesisat, FerroShop=parti/kutlama/doğum günü — Crăciun yok, 21.12).
- Link: o markanın sitesindeki ilgili kategori/ürün sayfası veya o markanın blog rehberi.

## Görsel
- LinkedIn gönderisine mümkünse infografik ekle (1080×1350, Inter yazı tipi, yeşil/turuncu marka renkleri, logo sol üstte, altta yeşil şerit "AmbalajShop.ro"). Örnek üretici: gorseller/info_cutii_pizza.py. Ölçü/bilgi sadece depodaki verilerden. Alt metin (ALT) mutlaka Romence yazılır.
- Görsel yükleme: medya düzenleyici iframe içinde; sayfaya geçici bir input[type=file] ekleyip file_upload ile yükle, change olayında dosyayı iframe'deki girişe aktar.
- Metin yazarken ilk karakterler kaybolabilir: yayından önce ekran görüntüsüyle metnin başını kontrol et.

## DOĞRULUK KONTROLÜ (patron 19.12.2026: "sakın yanlış birşey paylaşma")
- Yayından önce metin ve görseldeki HER sayı/iddia tek tek kaynağa (depodaki ürün verisi veya kendi rehberimiz) karşı kontrol edilir; şemalar dahil
  (ör. 19.12 hatası: "+2–3 cm toplam" kuralı şemada tek kenar boşluğu gibi gösterildi → düzeltildi: "≈1–1,5 cm / latură").
- Görsel üretildikten sonra açılıp okunur; Türkçe karşılığı yazılıp mantık kontrolü yapılır. Emin olunmayan bilgi çıkarılır.

## ROMENCE KALİTE KAPISI (19.12.2026)
- Paylaşmadan önce metni `hafiza/marka-baglam.md` ile karşılaştır (orada/feed'de olmayan bilgi yok).
- Metni dosyaya yaz ve çalıştır: `python3 araclar/ro_kalite.py --dosya metin.txt --lt --duzelt`
  → çengelli ş/ţ otomatik düzelir; "supheli" (diakritiksiz kelime) ve "languagetool" bulgularını düzelt, sonra paylaş.
  LanguageTool'a ulaşılamazsa (null) diakritik kontrolüyle devam et.

## X (Twitter) — AmbalajShop.ro: x.com/ambalajshop (21.12.2026; eski @novapakro hesabı patron onayıyla AmbalajShop.ro'ya çevrildi)
- Günde 1 gönderi (DENGELİ). Tarayıcıdan, sadece bu hesaptan. Kısa Romence metin (≤280), 1 görsel, 1 ambalajshop.ro linki.
- Konu: o günün LinkedIn/blog rehberinin kısa özeti veya bir ürün; bilgi sadece feed/katalog + hafiza/marka-baglam.md.
- Takip etme, beğeni, yanıt, DM YOK (gerçek kişilerle temas yasağı). Eski Novapak gönderilerine dokunma.

## Notlar (22.12.2026)
- LinkedIn görsel yükleme: gönderi kutusunda fotoğraf simgesi → "Bilgisayardan yükle" file input'u doğrudan file_upload ile çalışıyor (iframe hilesi gerekmedi). Dosya /mnt/user-data/outputs/ altında olmalı.
- Yayından sonra "Bu gönderiyi profilinizde paylaşın" penceresi çıkar → "Şimdi değil" (kişisel profil YASAK).
- X'te yayından sonra "Terms of Service güncellemesi" bildirimi çıktı; dokunulmadı (patron isterse kendisi kapatır).
- 23.12.2026: X'te yayından sonra "Unlock more on X" (graduated access) bilgi penceresi çıktı; gönderi yayımlandı, pencereye dokunulmadı.
- 24.12.2026: LinkedIn'de yayından sonra "profilinde paylaş" penceresi çıkmadı; gönderi adresi data-urn'den (urn:li:activity) alındı. X'te yayından sonra yine graduated-access sayfasına yönlendirdi, gönderi yayımlandı.
- 26.12.2026: LinkedIn'de metin linki önce yazılırsa link önizleme kartı çıkar ve fotoğraf düğmesi gizlenir → önce fotoğrafı yükle (ALT ekle, İleri), SONRA metni yaz. JS ile paste/insertText güvenilir değil; computer "type" çalışıyor (yazdıktan sonra metnin başını JS ile kontrol et).
- 29.12.2026: Mac'te 2 Chrome bağlı; "Browser 1"de LinkedIn ve X oturumu kapalı, "Browser 2"de (ca4774c7…) ikisi de açık → önce Browser 2'yi dene.
- 31.12.2026: Mac'te tek Chrome bağlı ("Browser 1", ca4774c7…), LinkedIn ve X oturumu açık. X'te yeni editörün metni JS ile okunamıyor (contenteditable yok); computer "type" ile yazınca ilk ~60 karakter kayboldu → metnin başını zoom ile kontrol et, cmd+Up ile başa gidip eksik kısmı yaz.
- 01.01.2027: LinkedIn şirket sayfası MAKALESİ: admin sayfasında "Yazı yaz" → editör (yazar = sayfa). Kapak: "Bilgisayardan yükle"ye basmadan önce JS ile HTMLInputElement.prototype.click'i yakala (native pencere açılmaz), açılan diyalogdaki file input'a file_upload. Gövde: ClipboardEvent('paste') + text/html (h2→h3, ul korunur). Editör metindeki "AmbalajShop.ro"yu otomatik linke çevirir → tek link kuralı için marka adını "gama noastră" gibi yaz veya linki seçip kelimeyi baştan yeniden yaz. Yayından sonra çıkan "ağınızla paylaşın" penceresi X ile kapatılır (kişisel profil YASAK). Chrome bağlantısı gece sık koptu (Mac uykuya geçiyor).
