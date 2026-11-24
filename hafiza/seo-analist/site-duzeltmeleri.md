# Site düzeltmeleri (öncelik · sayfa · mevcut → önerilen · neden · durum)
Başlangıç listesi: 24.11.2026 ön denetimi (Claude, Chrome ile canlı). SEO Uzmanı Romence metinleri hazırlayıp günceller.
Durum: [ ] bekliyor · [o] onaya sunuldu (tarih) · [x] uygulandı

## P1
- [o 2026-11-24] Emmar ana sayfa title/meta/H1 → onay: calisma/cikti/onaylar/emmar-ana-sayfa-title-meta-h1.json
    Title (57 kr.): Decorațiuni Crăciun, articole party și cadouri | Emmar.ro
    Meta (≈148 kr.): Decorațiuni de Crăciun, baloane, lumânări pentru tort, pungi cadou și articole de petrecere, en-gros și en-detail. Livrare rapidă în toată România.
    H1: Decorațiuni de Crăciun, articole de petrecere și cadouri
    Not: Crăciun sonrası (ocak) title'daki "Crăciun" yerine sezona göre güncellenecek (ör. "Mărțișor"); H1 sabit kalabilir.
- [o 2026-11-24] Ferroshop ana sayfa title/meta/H1 → onay: calisma/cikti/onaylar/ferroshop-ana-sayfa-title-meta-h1.json
    Title (≈55 kr.): Instalații sanitare, feronerie și scule | Ferroshop.ro
    Meta (≈150 kr.): Robinete, fitinguri, țeavă PPR, feronerie, dibluri și scule. Stoc real, actualizat zilnic, facturare pentru firme, livrare rapidă în toată România.
    H1: Instalații sanitare, feronerie și scule pentru meseriași și casă
- [ ] Cloudflare (AmbalajShop, Emmar): yapay zekâ asistanlarının kullanıcı adına okuma yapan ajanları (ChatGPT-User, OAI-SearchBot, PerplexityBot/Perplexity-User, Claude-User, Bingbot) doğrulamaya takılıyor mu? → geo-notlari.md'de kontrol adımları; patrona rapor ile soruldu (2026-11-24).
## P2
- [ ] Ferroshop ürün açıklamaları KALIP ve yer yer YANLIŞ: ör. "Lacat 25mm" açıklaması "Se folosește la montajul și fixarea elementelor de mobilier, tâmplărie și construcții" (asma kilit için anlamsız). Tüm "Sisteme fixare/Feronerie" ürünlerine aynı cümle basılmış. → Kategoriye özel şablon (lacăt: "Lacăt din oțel/alamă, cu X chei…" sadece feed'deki özelliklerle). Neden: yapay zekâ ve Google yanlış/tekrar eden içeriği alıntılamaz; "thin content".
- [ ] Ferroshop başlıkları: 683 ürün (%26,6) kısa başlık (ör. "Lacat 25mm (GS-AL25)") → şablon: "Lacăt oțel 25 mm, 3 chei – GS-AL25" (sadece katalogdaki özelliklerle). 158 başlıkta Romence harf eksik (Lacat→Lacăt, Surub→Șurub, pana→până, si→și). 37 BÜYÜK HARF başlık (colțar ürünleri).
- [ ] Ferroshop marka alanı %100 boş (2566 ürün), GTIN %51 eksik. Emmar marka %94 boş, GTIN %100 eksik. AmbalajShop GTIN %100 eksik (marka "AmbalajShop" dolu). → feed + Product şemasına brand/gtin (varsa üreticiden).
- [ ] AmbalajShop ürün başlıkları ikiye katlanmış (ürün adı + "—" + varyant adı): "Pahare din Carton, 8 oz, 5 Modele – 50 buc/set — Pahare Carton 8 OZ Alb - 50 Buc". → Feed/title'da sadece ana ad: "Pahare din carton 8 oz (≈240 ml), 5 modele – 50 buc/set". Neden: SERP'te kesiliyor, anahtar kelime tekrarı.
- [ ] AmbalajShop tutarsızlıklar (müşteri güveni + yapay zekâ): 
    • https://ambalajshop.ro/urun/pahar-transparent-pentru-sampanie-250-ml-yg0B8 → URL "250 ml", başlık "120 ml". Doğru değer teyit edilip başlık/açıklama düzeltilmeli (URL değişirse 301).
    • https://ambalajshop.ro/urun/pahar-carton-perete-dublu-8-oz-design-coffee-time-cOXBS → açıklama "100 buc/set", varyantlar "20 buc/set"; ayrıca 12 oz (7,35 RON) 8 oz'dan (7,55 RON) ucuz → fiyat/adet teyit.
- [ ] AmbalajShop açıklama %91 eksik/kısa (459/503), Emmar %58 (1538/2649). İlk iş: satan kategorilerin (pahare, cutii pizza, caserole) ilk 20 ürünü.
- [ ] Ek foto yok: AmbalajShop %64, Emmar %51, Ferroshop %53.
- [ ] AmbalajShop görsellerin ~%57'sinde, Emmar ~%47'sinde alt metin yok.
- [ ] AmbalajShop H1'ler BÜYÜK HARF → normal yazım.
- [ ] AmbalajShop meta "Peste 1.000 de variante" ↔ llms.txt "503 produse" → tek doğru sayı (katalog bugün 503 ürün).
- [ ] Ferroshop ürün meta açıklamaları kalıp ve >155 karakter → kısa, ürüne özel.
## P3
- [ ] AmbalajShop/Ferroshop "/urun/", "/kategori" → Romence; SADECE 301 planıyla, patron + yazılımcı kararıyla.
- [ ] Kategori sayfalarına kısa rehber + SSS (FAQPage): öncelik AmbalajShop "Pahare" (oz↔ml tablosu), Emmar "Lumânări cu cifre" (12'li paket farkı), Ferroshop "Sisteme fixare".

## Yazılımcıya (veri hattı)
- [ ] seo-anahtar betiğinde "urunumuz_var" eşleştirmesi hatalı: Ferroshop'ta "dibluri", "suruburi", "feronerie", Emmar'da "lumanari cifre" için "yok" diyor; katalogda yüzlerce ürün var (ör. "Diblu…", "Surub autoforant…", kategori "Feronerie și fixare", "Lumânări cu cifre"). Muhtemel sebep: çoğul/tekil (dibluri↔diblu, suruburi↔surub) ve aksan (ș/ă) normalizasyonu yok; kategori adı aranmıyor. Düzeltme: aksansızlaştır + kök eşleştirme + kategori alanını da ara.
- [ ] AmbalajShop tohumları bugün "Pahare" gibi genel kelimelerden geldi → kristal bardak, düğün bardağı gürültüsü. Tohumlara ürün tipi ekle ("pahare carton", "pahare plastic", "pahare unica folosinta").
