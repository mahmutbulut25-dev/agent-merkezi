# Uygulama listesi — onaylı ama sitede teyitsiz metinler (eğitim güncellemesi 07.12, onay c539759f)
Kural: onaylı-uygulanmamış > 10 → yeni site metni onayı YOK (istisna: Noel sezon acili + pizza). Bu liste yazılımcıya gider.
Teyit kaynağı: calisma/veri/uygulanan-onaylar.json (henüz YOK). Yazılımcı her uyguladığını tarihle buraya bildirsin → deney ölçümü o tarihten başlar.
Son güncelleme: 2026-12-08 — onaylı 20 site metni, teyitli 0.

## 🔧 TEKNİK — HİBRİT SEO temeli (13.12.2026 teşhis; araclar/ai_erisim.py, her pazartesi yenilenir) — EN ÖNCE BUNLAR
| sıra | iş | site | neden | teyit |
|---|---|---|---|---|
| T1 | Cloudflare: Security Events + AI Crawl Control'de OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot, Googlebot engellenmiyor mu bak; AI bot politikasında "Search" = Allow olsun | ambalajshop.ro, emmar.ro | iki site de bulut/veri merkezi adreslerinden gelen HER isteği 403 ile engelliyor (normal tarayıcı dahil); ferroshop.ro açık. OpenAI botları bulut adreslerinden gelir; Google'a göre robots.txt VE CDN izin vermeli | ☐ |
| T2 | Ürün sayfası şablonuna "Caracteristici principale / Întrebări și răspunsuri" bölümleri (metinler: hafiza/seo-analist/urun-zenginlestirme/) | 3 site | ürün sayfaları ince (lacăt ≈37 kelime, cutie cartofi ≈75 kelime, SSS yok); Hornbach bu yapıyla PPR aramalarında önde | ☐ |
| T3 | JSON-LD kontrol/ekle: Product + Offer (fiyat, stok) + BreadcrumbList; site geneli Organization/OnlineStore + MerchantReturnPolicy + ShippingService | ambalajshop.ro, emmar.ro (ferroshop'ta Product/Offer/Kargo VAR, iade politikası yok) | Google merchant listing + AI alışveriş cevapları; dışarıdan test edilemedi (403) | ☐ |
| T4 | Bing Webmaster Tools: Search Console'dan içe aktar + 3 site haritası + IndexNow (ürün/fiyat değişince bildirim) | 3 site | ChatGPT araması Bing dizinini kullanır; Bing "AI Performance" raporu AI alıntılarını gösterir | ☐ |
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

## Onay bekletilen (kural nedeniyle yazılmadı, uygulama açılınca sırayla)
- 08.12 Ferroshop "Racorduri flexibile pentru apă" (site-duzeltmeleri 07.12 metni hazır)
- 08.12 Ferroshop "Robineți apă" alt kategori (82 ürün) — metin taslağı serp-notlari 08.12
- AmbalajShop logolu poşet ürün sayfası (pungi hârtie personalizate) — serp-notlari 08.12
- 10.12 Ferroshop "Baterie lavoar cu senzor SWAN" title + Baterii sanitare "cu senzor / instant" filtresi (site-duzeltmeleri 10.12)
- 09.12 Ferroshop robinet colțar başlıkları + "pentru mașina de spălat" (site-duzeltmeleri 09.12)
