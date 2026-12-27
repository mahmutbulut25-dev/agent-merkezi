# Uygulama listesi — onaylı ama sitede teyitsiz metinler (eğitim güncellemesi 07.12, onay c539759f)
Kural: onaylı-uygulanmamış > 10 → yeni site metni onayı YOK (istisna: Noel sezon acili + pizza). Bu liste yazılımcıya gider.
Teyit kaynağı: calisma/veri/uygulanan-onaylar.json (henüz YOK). Yazılımcı her uyguladığını tarihle buraya bildirsin → deney ölçümü o tarihten başlar.
Son güncelleme: 2026-12-14 — onaylı 21 site metni, teyitli 0. 13.12 patron: "canlı sitelere dokunma" → bu liste sadece KAYIT; içerik blog ağı/rehberlerde yayınlanır.
14.12 erişim (ai_erisim): ambalajshop.ro + emmar.ro bulut IP'lerinden hâlâ 403 (Bingbot UA hariç), ambalajshop robots.txt + sitemap 403; ferroshop.ro tamamen açık. Not: test GitHub IP'sinden, gerçek botlar doğrulanmış IP'den gelir (24.11 canlı kontrol açık) → kesin engel kanıtı değil; T1 kayıtta 1. sırada kalır.

## 🔧 TEKNİK — HİBRİT SEO temeli (13.12.2026 teşhis; araclar/ai_erisim.py, her pazartesi yenilenir) — EN ÖNCE BUNLAR
| sıra | iş | site | neden | teyit |
|---|---|---|---|---|
| T1 | Cloudflare: Security Events + AI Crawl Control'de OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot, Googlebot engellenmiyor mu bak; AI bot politikasında "Search" = Allow olsun | ambalajshop.ro, emmar.ro | iki site de bulut/veri merkezi adreslerinden gelen HER isteği 403 ile engelliyor (normal tarayıcı dahil); ferroshop.ro açık. OpenAI botları bulut adreslerinden gelir; Google'a göre robots.txt VE CDN izin vermeli | ☐ |
| T2 | Ürün sayfası şablonuna "Caracteristici principale / Întrebări și răspunsuri" bölümleri (metinler: hafiza/seo-analist/urun-zenginlestirme/) | 3 site | ürün sayfaları ince (lacăt ≈37 kelime, cutie cartofi ≈75 kelime, SSS yok); Hornbach bu yapıyla PPR aramalarında önde | ☐ |
| T3 | JSON-LD kontrol/ekle: Product + Offer (fiyat, stok) + BreadcrumbList; site geneli Organization/OnlineStore + MerchantReturnPolicy + ShippingService | ambalajshop.ro, emmar.ro (ferroshop'ta Product/Offer/Kargo VAR, iade politikası yok) | Google merchant listing + AI alışveriş cevapları; dışarıdan test edilemedi (403) | ☐ |
| T4 | Bing Webmaster Tools: Search Console'dan içe aktar + 3 site haritası + IndexNow (ürün/fiyat değişince bildirim) | 3 site | ChatGPT araması Bing dizinini kullanır; Bing "AI Performance" raporu AI alıntılarını gösterir | ☐ |
| T2a | Ürün zenginleştirme metinleri hazır (14.12): emmar-robinet-trecere-fonta.md, ambalajshop-cutii-tort-urban.md, ferroshop-punga-cadou-sticla.md | 3 site | aynı içerik Tumblr'da yayına verildi (14.12); canlı site 13.12 talimatıyla dokunulmaz → sadece kayıt | ☐ |
| T2b | Ürün zenginleştirme metinleri (16.12): emmar-robinet-sferic-alama.md, ferroshop-perdea-luminoasa.md, ambalajshop-cutie-alba-fereastra.md | 3 site | aynı içerik Tumblr'a verildi (16.12); sadece kayıt | ☐ |
| T7 | Emmar veri: robinet sferic başlıkları (" işareti/DN yok, "3/4 3/4\"MF" tekrar), MF açıklamalarında PN/sıcaklık yok, GTIN eksik (1" FF, 1"/1-1/4"/2" MF); Robinet fluture gaz açıklamasında sıcaklık "-20°+20°C" (muhtemel yazım hatası, doğrulanamadı) | emmar | feed/şema kalitesi, yanlış teknik bilgi riski | ☐ |
| T6 | GTIN çakışması: emmar.ro/produs/robinet-de-trecere-fonta-1-14-2721 (1-1/4", ION-RS114) GTIN 6421000019290 = robinet-trecere-fonta-1-2720 (1") ile AYNI; başlık "1-1/4 1-1/4\"" tekrarlı | emmar | Merchant feed'de aynı GTIN iki ürün → ürün reddi/karışma riski | ☐ |
| T2c | Ürün zenginleştirme metinleri (17.12): emmar-holender-racord-olandez.md, ambalajshop-cutie-pizza-urban-30cm.md, ferroshop-ghirlanda-la-multi-ani.md | 3 site | aynı içerik Tumblr'a verildi (17.12); sadece kayıt | ☐ |
| T8 | Emmar "Holender" ürün adlarına müşteri kelimesi: "Racord olandez (holender) …" (öneriler zenginleştirme dosyasında); holender-pentru-apometru-…-2900 2. varyantı (1"×3/4") ana başlıkla çelişkili; "Holender 2" → 2"; CW617N holenderlerde GTIN yok | emmar | "racord olandez" 15 öneri, SERP 18/18 Hornbach — bizim ürün başlıklarında kelime yok | ☐ |
| T9 | Ferroshop "La multi ani"/"LA MULTI ANI" başlıklarında ț + normal harf ("Ghirlandă „La mulți ani” …") | ferroshop | doğru Romence + tutarlılık (5 üründen sadece 1'i doğru) | ☐ |
| T2d | Ürün zenginleştirme metinleri (18.12): ambalajshop-caserola-prajituri-capac.md, emmar-robinet-coltar-masina-spalat.md, ferroshop-baloane-botez.md | 3 site | aynı içerik Tumblr'a verildi (18.12); sadece kayıt | ☐ |
| T10 | Emmar colțar başlıkları: "Robinet colțar 1/2\" × 3/4\" pentru mașina de spălat, cartuș ceramic" + combinat'a "pentru chiuvetă și mașina de spălat"; combinat (RB-CW12) GTIN yok. AmbalajShop: 2 caserolă prăjituri ürününü (H45/H80) tek ürün + varyant yap, çift başlık eki kaldır | emmar, ambalajshop | müşteri kelimesi başlıkta yok; SERP ~%95 Hornbach | ☐ |
| T11 | Ferroshop "Decorațiuni botez" etiketi/filtresi (12 botez balon seti) | ferroshop | "decoratiuni botez" 17 öneri; ürünler sadece "Baloane din latex" altında | ☐ |
| T5 | Search Console: SEO Uzmanı'na salt okuma erişimi (servis hesabı) → "Generative AI" raporu + sorgular | 3 site | ölçüm olmadan neyin işe yaradığı bilinmiyor | ☐ |

## Sıra (etki × aciliyet) — dosyalar: calisma/cikti/onaylar/<ad>.json (onay geçmişi: geri-bildirim.jsonl)
| sıra | onay (tarih) | marka | neden şimdi | teyit |
|---|---|---|---|---|
| 1 | Cutii pizza merkez sayfa: title/meta/H1/tablo/SSS (29.11) | ambalajshop | patron önceliği 1 | ☐ |
| 2 | Pizza ürün başlıkları + başlık şablonu (varyant eki kaldır) + Constanța 301 (30.11) | ambalajshop | şablon TÜM ürünlerin çift başlığını düzeltir (pahare, caserole, pungi dahil) | ☐ katalog 08.12 hâlâ çift |
| 3 | Masă și textile de Crăciun (07.12) | emmar | Crăciun'a 17 gün; 25.12 sonrası değer düşer | ☐ |
| 4 | Instalații luminoase (04.12) | emmar | sezon | ☐ |
| 5 | Globuri și ornamente pentru brad (28.11) | emmar | sezon | ☐ |
| 6 | Crăciun ana kategori (27.11) | emmar | sezon | ☐ |
| 7 | Pungi cadou (29.11) | emmar | sezon | ☐ |
| 8 | Baloane (01.12) + Decor și masă de petrecere (03.12) | emmar | Revelion 31.12 | ☐ |
| 9 | Pahare (06.12) | ambalajshop | kalıcı talep, oz→ml tablosu | ☐ |
| 10 | Sacoșe și pungi (07.12) | ambalajshop | 32+21 yeni öneri | ☐ |
| 11 | Ferroshop Organization şeması (25.11) + Product GTIN/mpn şeması (26.11) | ferroshop | bir kerelik şablon işi, 2543 ürün | ☐ |
| 12 | Baterii sanitare birleştirme + title/meta (01.12) | ferroshop | | ☐ |
| 13 | Caserole (28.11), Cutii pentru prăjituri (05.12), Cutii burger (04.12) | ambalajshop | | ☐ |
| 14 | Cutii tort (25.11), Personalizate (26.11), Tacâmuri (27.11) | ambalajshop | | ☐ |
Karar kaydı olmayanlar: Emmar ana sayfa + Ferroshop ana sayfa title/meta/H1 (24.11), Emmar lumânări tort + AmbalajShop boluri (02.12).

| T12 (19.12) | emmar "Robinet dublu serviciu fonta 1*3/4" (emmar.ro/produs/robinet-dublu-serviciu-fonta-134-2711): başlık 1"×3/4" diyor, açıklama "alimentare 3/4\", ștuț 1\"" → biri yanlış; kardeş ürün "1/2*3/4" = intrare 1/2 / ștuț 3/4 → başlık muhtemelen "3/4*1" olmalı (doğrulanamadı, ürün elde kontrol). Ayrıca dublu serviciu başlıklarında Romence harf yok ("alama", "doua iesiri", "anti-inghet"), RB-RA11 / RZ-RA11 aynı adla iki ürün ("Robinet dublu serviciu 1") → malzeme farkı başlığa ("alamă" / "ECO alamă-zinc"). | emmar | kayıt | ☐ |
| T13 (19.12) | ambalajshop Urban pizza: "Albă" varyantı düz beyaz değil, Urban baskılı → ürün açıklamasına "carton alb cu imprimeu Urban" netliği (müşteri "cutii pizza albe" = baskısız sanıyor, iade/yanlış beklenti riski) | ambalajshop | kayıt | ☐ |
| T14 (20.12) | emmar "Teava multistrat PEX-AL-PEX 20mm*100m" (5,89 RON) ve "26mm*100m" (10,69 RON): başlıkta 100 m, fiyat ise piyasa metre fiyatı düzeyinde → fiyat birimi belirsiz. Ürün sayfasına "Preț / metru" (veya rulo fiyatı) netliği + Merchant feed'de unit_pricing_measure. Açıklamada kalınlık, max. presiune/temperatură yok; Romence harf yok ("Teava" → "Țeavă"). | emmar | kayıt (yanlış beklenti / feed reddi riski) | ☐ |
| T15 (20.12) | ambalajshop "Hârtie cu PP pentru Pizza 30 × 30 cm" (/urun/hartie-cu-pp-pentru-pizza-30x30-cm-1000-buccutie-0pQc5): kategori "Cutii" → "Hârtie pentru ambalat și tavă" (+ cutii pizza sayfasından iç bağ); çift başlık "— Hartie / 30x30 - 1000 Buc" (madde 2 şablonu); URL'de "1000-buccutie" yazım hatası. | ambalajshop | kayıt | ☐ |
| T16 (21.12) | ambalajshop "Pahare Transparente pentru Vin, 160 ml – 50 buc/set" (/urun/pahar-transparent-pentru-vin-210-ml-set-100-buc-PaJ8G): URL "210 ml / 100 buc" ↔ başlık "160 ml / 50 buc"; açıklama "din sticlă alimentară" (cam) diyor ama kategori tek kullanımlık plastik bardaklar → malzeme + hacim + adet teyit (yanlış beklenti / iade riski). Şampanya 120 ml (URL 250 ml) uyuşmazlığı site-duzeltmeleri 13.12'de açık, aynı iş. Revelion 10 gün. | ambalajshop | kayıt (sezon) | ☐ |
| T17 (21.12) | emmar "Distribuitor modular 3/4x 1/2" fiyatları: 2 căi 31,99 / 3 căi 83,79 / 6 căi 82,59 RON → 6 yollu 3 yolludan ucuz, 2 yollu orantısız ucuz → fiyat girişi kontrol. Ayrıca "Distribuitor pexal 16mm /5cai-albastru" ana ürünü 1/1" görünüyor (3/4" varyantı yok; diğer 2–4 căi + 5 căi roșu'da var) → eksik varyant mı teyit. Açıklamalar kalıp ("tip Distribuitor"), roșu/albastru = tur/retur bilgisi yok. | emmar | kayıt (fiyat hatası şüphesi) | ☐ |
| T18 (21.12) | REHBER SİTE (canlı değil, rehber_site.py): emmar feronerie/index.md 51.015 token (>50K → yapay zekâ ajanları keser/atlar); accesorii-instalatii-termice 31K, ferroshop baloane-cu-cifre-si-litere 37K, pungi-cadou 32K → kategori index.md'leri ~25K token'lık sayfalara böl. AEO puanı emmar 54/70. | rehber | yazılımcı | ☐ |
| T19 (22.12) | emmar cap termostatic (ER-CTA 9059, ER-CTR 9060) açıklamasında "tip Cap de duș" (duş başlığı) yazıyor → "cap termostatic" olmalı; iki kapağın farkı ve bağlantı ölçüsü yok. "Set termostaic" (9170) yazım hatası. Müşteri "calorifer" arıyor, vana başlıkları "radiator" diyor. | emmar | kayıt (yanlış ürün bilgisi) | ☐ |
| T20 (22.12) | ambalajshop ahşap cozonac tepsileri: "Mic" 190×120×60 mm, "Mare" 185×105×65 mm → küçük olan büyükten geniş; URL'ler 32x32 cm ve 100x50 cm diyor → ölçüler elde kontrol. | ambalajshop | kayıt (yanlış ölçü şüphesi) | ☐ |
| T21 (23.12) | ambalajshop "Pungi din Hârtie cu Fereastră" (/urun/pungi-cu-fereastra-din-hartie-kraft-100-buc-ZByQl): URL "100 buc" ↔ başlık "1000 buc/set"; ölçülerde "cm" yok; çift başlık. Öneri: "Pungi hârtie cu fereastră pentru pâine, 8 dimensiuni, 1000 buc". | ambalajshop | kayıt (26. sıradaki kelime) | ☐ |
| T22 (23.12) | emmar oda termostatları: programsız model programlıdan pahalı (cu fir 113,99 ↔ 106,99; fără fir 207,99 ↔ 206,99 RON) → fiyat girişi kontrol. TA-WT11 WiFi'siz modelde "Distanta WiFi 120m" yazıyor (RF olmalı, doğrulanamadı); TA-WT11W GTIN yok; mekanik EVP-XF685 açıklaması kalıp. | emmar | kayıt (fiyat/veri şüphesi) | ☐ |
| T23 (24.12) | ambalajshop "Cutii din Carton pentru Felie de Tort, 12 × 16 × 7,5 cm – 50 buc/set" (/urun/cutii-felie-tort-30x30-cm-100-buc-LgMwO): URL "30x30 cm, 100 buc" ↔ başlık ve açıklama 12 × 16 × 7,5 cm / 50 buc → URL düzelt + 301. K2–K35 kutularında çift başlık ve setteki yaklaşık adet yok. | ambalajshop | kayıt | ☐ |
| T24 (25.12) | ⚠️ emmar emniyet ventilleri: 2,5 bar (8643) ve 3 bar (7512) ürünlerinin açıklaması "Presiune 6 bar" diyor; 2964 başlığında basınç yok, ürün kodu "/3", açıklama 6 bar. Metin de bozuk ("3 din din alamă. alamă"). Basınç değeri güvenlik bilgisidir → ürün üstündeki değerle düzelt. | emmar | kayıt (yanlış güvenlik bilgisi) — önce bu | ☐ |
| T25 (25.12) | ambalajshop makaron kutuları: URL "aurii-10-buc" ve "negre-100-buc" ↔ ikisi de 50 buc/set; negre "Cutii pentru prăjituri", albe/aurii "Ambalaje cofetărie patiserie" kategorisinde → aynı kategori + 301. | ambalajshop | kayıt (37. sıradaki kelime) | ☐ |
| T26 (25.12) | emmar "XX Presostat cu olandez" (5650): başlıkta "XX" kalıntısı, teknik veri yok; 1/4" mekanik presostatlarda (3105, 3106) basınç aralığı yazmıyor. | emmar | kayıt | ☐ |
| T27 (26.12) | emmar çekvalfler: 2985 başlığında iki ölçü birden ("1.1/4\"(ventil alama) 3/4\""), açıklama 1-1/4 diyor, ana varyant 3/4"; 9075 açıklaması boş, GTIN yok; 1" ve 2" ürünlerde inç işareti yok ("Supapa de sens 1"); 2979 ve 2982'de tip (arc/clapetă) yazmıyor. Reductor 7268 başlığı da iki ölçülü ("G 3/4 1/2\""). | emmar | kayıt (yanlış ölçü siparişi riski) | ☐ |
| T28 (27.12) | ambalajshop monoporție altlıkları (gHbaw, mSR0k): başlıklar çift ve "aurii/negri" yazım hatalı (→ aurii/negre), "Ø 5" yanında cm yok, müşteri kelimesi "suport monoporții" geçmiyor. Öneri: "Suport monoporții rotund, auriu/negru, cu mâner, Ø 5 / 8 / 10 cm, 200 buc". | ambalajshop | kayıt (390/ay kelime) | ☐ |
| T29 (27.12) | ambalajshop siyah kaplar: "caserole negre" için 3 ürün sayfası birbiriyle yarışıyor (24., 37., 43. — Semrush 25.12) → tek kategori/filtre sayfası hedef olsun, ürünlerden oraya iç bağ. | ambalajshop | kayıt (KD 3, kolay kelime) | ☐ |

## Onay bekletilen (kural nedeniyle yazılmadı, uygulama açılınca sırayla)
- 08.12 Ferroshop "Racorduri flexibile pentru apă" (site-duzeltmeleri 07.12 metni hazır)
- 08.12 Ferroshop "Robineți apă" alt kategori (82 ürün) — metin taslağı serp-notlari 08.12
- AmbalajShop logolu poşet ürün sayfası (pungi hârtie personalizate) — serp-notlari 08.12
- 10.12 Ferroshop "Baterie lavoar cu senzor SWAN" title + Baterii sanitare "cu senzor / instant" filtresi (site-duzeltmeleri 10.12)
- 09.12 Ferroshop robinet colțar başlıkları + "pentru mașina de spălat" (site-duzeltmeleri 09.12)
