# Sosyal Medya — öğrenilenler (agent tutar)
# Patronun düzeltmelerinden çıkan kalıcı kurallar, tarihli, her biri tek satır.
- 2026-11-23: Patron: ürün resimleriyle çok oynama. Varsayılan = ürün birebir, sadece arka plan değişir. Kurgu sahne (el + pizza, açık kutu) beğenilmedi.
- 2026-11-23: Patron paylaşımların çok önemli olduğunu, görsel araştırmasının derin yapılmasını istedi; görsel kararlarını saha-bilgisi.md'ye dayandır.
- 2026-11-23: Patron ambalajshop için kendi tasarım dilini seçti (tiramisu kaserolü gönderisi) → tasarim-sablonu.md. Görsele giren her yazı ve iddia ürün sayfasından doğrulanır; Romence harfler tek tek kontrol edilir.
- 2026-11-23: Görsele ASLA uydurma müşteri yorumu/isim/yıldız koyma (patronun eski tiramisu karuselinde "Andreea V." yorumu vardı — gerçek olup olmadığı patrona soruldu).
- 2026-11-23: Site fiyatları "TVA inclus". Kişiye özel pizza kutusu sitede 500/1000 buc set (100 değil).
- 2026-11-23: Patron: "her ürüne göre kendinden katkı yapmadan, orijinine bağlı kalarak paylaşım hazırla." Görsel ve metin sadece ürün sayfasından + onaylı mesajlardan. Ürün fotoğrafında yoksa yiyecek/aksesuar eklenmez; kendi sloganı yazılmaz.
- 2026-11-23: Patron: "sinyaller çok önemli, ilk bakan ne anlamalı" → saha-bilgisi.md §11 (2 saniyede: ne, kimin için, neden, nereden).
- 2026-11-23: ChatGPT fiyat rakamlarını bozdu ("600,00"), patron yakaladı. Rakamlar her zaman büyütülüp kontrol edilir; bozuksa araclar/fiyat_etiketi.py ile basılır.
- 2026-11-23: Kontrol listesi 1. madde işe yaradı: ChatGPT patates kutusunun baskısında 'Mozza Sticks' yerine 'Burger', 'chilly Cheese' yerine 'Pizza' yazmıştı. Ürün baskısı fotoğrafla kelime kelime karşılaştırılır; fark varsa baskı öğeleri tek tek sayılarak düzeltme istenir.
- 2026-11-24: Ferroshop silikon görseli denetimden geçmedi (etiketteki küçük yazılar yeniden çizilip bozuldu). Üstünde küçük etiket yazısı olan ürünlerde istem "ürünü sabit kesit say, etiket dahil hiçbir yazıya dokunma, sadece arka planı değiştir, ürünü büyük koy" diye yazılır.
- 2026-11-23: Patron: "ürünler hakkında sıfır yanlış olmalı, bu çok önemli." → Ürün Bilgi Bekçisi kuruldu (araclar/urun_dogrula.py). Taslak her sayı, fiyat, görsel kelimesi ve özellik iddiası için katalogla karşılaştırılır; hata varsa patrona gitmez.
- 2026-11-24: Patron: çerçeveli reklam BÜTÜN markalarda ve her paylaşımda (Ferroshop'a çerçevesiz görsel gitmişti, patron 'eğitim olmamış, unutuyorsun' dedi). Ana şablon: ürün + köşede uygulama fotoğrafı + promosyon havasında fiyat rozeti + fayda ikonları + buton + ince çerçeve. Sahte indirim yok: eski fiyat sadece katalogda eski_fiyat varsa.
