# TASARIM ŞABLONU — Patronun seçtiği görsel dili (23 Kasım 2026)

Bu dosya patronun kendi hesaplarındaki paylaşımların incelenmesiyle yazıldı (instagram.com/ambalajshop.ro,
facebook.com/ambalajshop.ro). Patron "bunun gibi olabilir" diyerek ŞABLON A'yı (tiramisu kaserolü) seçti.
Görsel istemi yazarken bu dosya `EGITIM.md`'deki eski "sadece arka plan, yazı yok" kuralının YERİNE geçer.
Değişmeyen tek kural: ÜRÜNÜN KENDİSİ (şekli, rengi, baskısı, yazısı) birebir aynı kalır.
KAPSAM: bu şablonlar AmbalajShop içindir. Emmar ve Ferroshop için patron kendi stilini onaylayana kadar
eski yöntem (ürün aynen, sadece arka plan) sürer.

## Hangi şablon ne zaman
- ŞABLON A "Premium Mermer" → pastane/tatlı/yemek ambalajı, şık sunum isteyen ürünler, özel baskı.
  3 slaytlık karusel. Fiyat yok, satış çağrısı var.
- ŞABLON B "Yeşil Çerçeve — Fiyatlı" → standart, sık alınan ürünler (karton bardak, standart pizza kutusu,
  folyo, pişirme kâğıdı). Tek görsel, fiyat ve set adedi görünür.
- Aynı markada art arda iki gün aynı şablonu kullanma; A ve B'yi dönüştür.

## ŞABLON A — "Premium Mermer" (patronun seçtiği referans)
Dikey 4:5 (1080x1350). Yukarıdan aşağıya:
1. LOGO: sol üst köşede beyaz panel, kenarında turuncu-altın kavis. "ambalaj" koyu yeşil, "shop.ro" turuncu,
   iki satır. Logo her görselde AYNI olmalı (ChatGPT bozarsa yeniden ürettir).
2. BAŞLIK (3 kat):
   a) Kırmızı yuvarlak kurdele, içinde beyaz kalın italik yazı: ürün kategorisi (1-3 kelime). Ör. "Caserole Premium"
   b) Küçük koyu yeşil kalın italik bağlaç: "pentru"
   c) Dev, çikolata kahvesi el yazısı (script): kullanım / yiyecek adı, TEK kelime. Ör. "Tiramisu"
   Yanında altın ışık çizgileri ve ince altın çizgi şef şapkası ikonu.
3. ALTIN ROZET KURDELE: solda daire içinde elmas ikonu; 2 satır kalite mesajı
   (1. satır büyük kalın, 2. satır küçük italik).
4. KAHRAMAN ÜRÜN: ürün sitedeki fotoğrafında NASIL görünüyorsa öyle (aynı açı, kapalı/açık, dolu/boş).
   Sitedeki fotoğrafta yiyecekle doluysa (ör. tiramisu kaserolü) dolu gösterilir + yanında boş hâli olabilir.
   Sitedeki fotoğrafta yiyecek YOKSA görsele yiyecek eklenmez (ör. pizza kutusunun yanına pizza konmaz).
5. ARKA PLAN: açık renk mermer tezgâh, sıcak yumuşak gün ışığı; kenarlarda bulanık aksesuar (meyve, nane,
   kahve çekirdeği, aynı üründen 1-2 bulanık örnek). Kalabalık yok, orta alan temiz.
6. FAYDA SATIRI: 4 ikon yan yana; altın halka içinde koyu yeşil çizgi ikon, altında koyu yeşil kalın
   2-3 satırlık kısa metin; aralarında ince altın dikey çizgiler.
7. SATIŞ BUTONU: kırmızı hap şeklinde buton, solda beyaz alışveriş sepeti ikonu, beyaz yazı
   "Comandă Acum" / "pe ambalajshop.ro" (2 satır), sağ altta tıklayan imleç eli, iki yanda altın ışık çizgileri.
8. Renk paleti: kırmızı, altın, koyu yeşil, çikolata kahve, krem/mermer beyazı.
9. Görseldeki toplam yazı ≈ 25 kelime. Daha fazlası telefonda okunmaz.

### Fiyat etiketi (patron isteği, 23 Kasım 2026: "fiyat daha belirgin olsun")
Fiyat varsa altın kurdele yerine sağda büyük, hafif eğik kırmızı yuvarlak etiket: kalın altın halka, beyaz yazı.
Üstte küçük "De la", ortada çok büyük "600,00" ve altında "RON", sonra küçük set bilgisi ("set 500 buc."),
en altta altın küçük kurdelede "TVA inclus". Ürünle birlikte ilk bakışta görülen 2. öğe fiyattır.
RAKAMLAR: ChatGPT büyük rakamları sık bozar (23.11.2026'da "600,00" bozuk çıktı, patron fark etti). Görsel
gelince fiyat rakamlarını büyütüp tek tek kontrol et. Bozuksa etiketi `araclar/fiyat_etiketi.py` ile gerçek
yazı tipiyle bastır (eski etiketin merkezi ve yarıçapı verilir, üstünü tamamen kapatır).
Set fiyatını tek adet fiyatı gibi gösterme: set adedi etikette mutlaka yazar. Etiket ürünün baskısını kapatmaz.

### Karusel (3 slayt) — patronun tiramisu gönderisindeki sıra
1. Slayt 1: yukarıdaki tam şablon (ürün + 4 fayda + buton).
2. Slayt 2: "Expediere în aceeași zi!" (kırmızı kurdele, kamyon ikonu) + altın rozet
   "Comenzi până la 10:00 — plecare din depozit în aceeași zi" + ürün + 3 güven ikonu
   (ör. "Ambalaj Sigur", "Protecție în Transport"). MÜŞTERİ YORUMU YOK (aşağıdaki kurala bak).
3. Slayt 3: farklı bir başlık (ör. "<Yiyecek> Perfect într-un Ambalaj Premium!") + 3 yeşil tikli madde +
   kırmızı rozet + "Comandă Acum!" butonu.

## ŞABLON B — "Yeşil Çerçeve — Fiyatlı" (patronun Kasım 2026'daki son gönderileri)
- Koyu yeşil çerçeve, altta koyu yeşil bant ve ortada beyaz kalın "ambalajshop.ro".
- Sol üst: beyaz hap içinde "ambalajshop.ro". Sağ üst: sarı kenarlı yeşil rozet, büyük harfle kategori
  ve küçük çizgi ikon (ör. "PAHARE CARTON", "CUTII PIZZA").
- Başlık sol üstte: 1. satır beyaz kalın, 2. satır sarı kalın (ör. "Pahar din carton" / "pentru cafea").
- Sarı hap içinde ölçü (ör. "12 oz", "32 x 32 cm") + altında beyaz küçük adet satırı ("100 bucăți/set").
- Yanda 1-2 yuvarlak özellik ikonu (yeşil daire, sarı kenar, beyaz ikon + kısa yazı).
- Sağ altta sarı daire/hap içinde FİYAT: "104,71 lei" + küçük "/set de 100 bucăți".
- Arka plan: gerçekçi işletme sahnesi (kafe tezgâhı, pizzeria fırını), sıcak ışık; ürün önde ve net.

## ORİJİNE SADIKLIK — KENDİNDEN KATKI YOK (patron kuralı, 23 Kasım 2026, en yüksek öncelik)
Her paylaşım YALNIZCA o ürünün sitedeki sayfasına dayanır. Hazırlamadan önce ürün sayfasını aç ve şunları
not et: ürün adı, açıklama cümlesi, varyantlar (renk, ölçü, set adedi), fiyat ve "TVA inclus", sayfadaki
teslimat notu. Paylaşımda bunların DIŞINDA bilgi olmaz.
- Görseldeki ve metindeki her kelime ya ürün sayfasından birebir alınır ya da patronun onayladığı
  mesajlardandır (marka dosyası). Kendi sloganını, kendi fayda iddianı uydurma
  (YANLIŞ örnek: "Logo-ul Tău la Fiecare Livrare", "Sigur pentru Alimente" — sayfada yoksa yazılmaz).
- Mümkünse sayfadaki kelimeyi aynen kullan (sayfa "logoul dumneavoastră" diyorsa "Logo-ul Tău" yazma).
- Görselde ürünün fotoğrafta olmayan bir parçası, rengi, kapağı, aksesuarı, içeriği olmaz; satılmayan bir
  şey ürünün parçasıymış gibi gösterilmez (AB haksız ticari uygulamalar kuralı: yanıltıcı görsel yasak).
- Arka plan sadece ortamı gösterir (tezgâh, bulanık mekân); sahne ürün sayfasındaki kullanım amacından
  çıkmaz (sayfa "pentru pizza" diyorsa bulanık bir pizzeria arka planı olur, başka sektör olmaz).
- Sayfa bilgisinde çelişki/hata görürsen (ör. set fiyatının "/ buc" yazılması) o bilgiyi kullanma, raporda
  patrona bildir.
- Her taslağın `ozet` kısmına "Kaynak: <ürün sayfası linki>" yaz.

## Görseldeki yazı kuralları (HATA OLMASIN)
- Görsele yazılan her bilgi ürün sayfasından doğrulanmış olmalı: ölçü, renk, adet, malzeme, set içeriği.
  Ürün sayfasında yazmayan özellik (ör. "Sigur pentru Alimente", "Păstrează prospețimea", "Rezistent la
  grăsime") KONMAZ. Emin değilsen o ikonu genel ve doğru bir mesajla değiştir (ör. "Livrare în toată România").
- FİYAT: sitede ürün sayfasında o gün görünen fiyat AYNEN (site fiyatları "TVA inclus"). Format: "104,71 lei"
  (virgül ondalık), yanında set adedi. Feed ile site farklıysa fiyat koyma, raporda belirt.
  Üstü çizili eski fiyat / "-33%" gibi indirimleri sadece sitede o gün gerçekten görünüyorsa kullan.
- Romence harfler doğru olmalı: ă â î ș ț (ș ve ț ALTI VİRGÜLLÜ). Görsel geldiğinde her kelimeyi tek tek
  kontrol et; tek harf hatası varsa görsel yeniden ürettirilir.
- SAHTE YORUM / REFERANS YASAK: görsele uydurma müşteri yorumu, isim, yıldız puanı konmaz (AB ve Romanya
  tüketici hukuku ile Meta kuralları sahte yorumu yasaklar; ayrıca anayasada kırmızı çizgi). Sadece patronun
  verdiği GERÇEK bir yorum, müşterinin izniyle kullanılabilir.
- "En ucuz", "Nr. 1", "Cel mai bun preț" gibi kanıtlanamayan üstünlük iddiası yok. Onaylı mesaj:
  "aproximativ 30% mai avantajos".
- Şirket adı (Novapak) görselde yok; sadece marka logosu.
- Meta yapay zekâ görsellerine "AI içeriği / AI info" etiketi ekleyebilir; bu normaldir, gizlemeye çalışma.

## ChatGPT istem kalıbı (Şablon A, İngilizce, tek paragraf)
Patron ChatGPT'ye 2 görsel yükler: (1) şablon referansı = patronun tiramisu görseli, (2) ürünün sitedeki
gerçek fotoğrafı. İstem:

"Create a new vertical 4:5 (1080x1350) promotional social media post in exactly the same design style as the
first image: same logo panel top-left, red ribbon title, dark green small italic word, big brown script word with
gold light rays and a thin gold chef-hat line icon, gold ribbon badge with a diamond icon, light marble countertop
with warm soft daylight and blurred props, row of 4 benefit icons in gold rings with dark green text and thin
gold dividers, red pill CTA button with a white cart icon and a cursor hand. The product is the one in the second
image — keep it EXACTLY as it is (same shape, color, print, text and angle); do not redraw or restyle it.
<Sahne cümlesi: sadece arka plan; ürünün fotoğrafında olmayan yiyecek/aksesuar ekleme>. Use exactly these Romanian texts with correct diacritics (ă, â, î, ș, ț) and nothing else:
ribbon: "<...>"; small word: "pentru"; script word: "<...>"; badge: "<...>" / "<...>"; icons: "<...>", "<...>",
"<...>", "<...>"; button: "Comandă Acum" / "pe ambalajshop.ro". No other text, no prices, no reviews, no people."

## Kontrol listesi (görsel patrona gitmeden önce)
1. Ürün fotoğraftakiyle aynı mı? (şekil, renk, baskı, yazı) Fotoğrafta olmayan bir şey eklenmiş mi?
2. Logo doğru ve okunaklı mı?
3. Görseldeki her Romence kelime doğru mu (harf harf)? Fazladan/uydurma yazı var mı?
4. Her iddia ürün sayfasında var mı? Fiyat sitedekiyle aynı mı?
5. Sahte yorum, kişi adı, yıldız puanı yok mu?
6. 4:5 dikey mi, yazılar telefonda okunuyor mu?
7. İLK BAKIŞ TESTİ (saha-bilgisi.md §11): görseli küçültüp 1-2 saniye bak. "Ne satılıyor, kime, neden
   şimdi, nereden" anlaşılıyor mu? Anlaşılmıyorsa yazıyı azalt, ürünü büyüt.
