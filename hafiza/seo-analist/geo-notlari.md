# GEO (yapay zekâ görünürlüğü) notları

## 2026-12-13 — Madde 2 (varlık tutarlılığı) — marka değişimi sonrası dış bloglar
11.12 ürün değişiminden önce yazılan dış blog yazıları yapay zekâya YANLIŞ marka-ürün eşleşmesi öğretiyor: "Ce robinet pentru mașina de spălat?" (ghid-instalatii.blogspot) "catalogul FerroShop" diyor (tesisat artık Emmar); "Baloane din folie… Revelion" (ideidecadouri-ro.blogspot) ve Tumblr "Odorizant…" "Emmar.ro" diyor (artık Ferroshop). Doğru örnekler: WP sifon rehberi "echipa Emmar.ro" (doğru), Blogger brad rehberi "FerroShop.ro" (doğru). Yapılacak: Blog Yazarı bu yazılarda marka adını düzeltsin; o zamana kadar Telegram'da paylaşılmaz. Bir sonraki adım (madde 3): Emmar ve Ferroshop Organization/llms.txt açıklamaları yeni ürün alanıyla güncel mi → yarın tek sayfa kontrol.

## 2026-12-01 — Madde 5 (kategori rehber + SSS) devam: Emmar Baloane
- Emmar Baloane ana kategorisine 5 SSS (paket fiyatı, cifre ölçüleri 35/70/100, arcade, Revelion, jumbo) onayda. Soru E7 ("ce mărime de balon cu cifră aleg 70 sau 100 cm") için site tarafında alıntılanabilir cevap → blog E7 yazısı ile birlikte 07.12 testinde izlenecek.
- Ferroshop Baterii sanitare birleştirme onayda → F5 ("baterii sanitare ieftine pentru baie") için tek güçlü sayfa.
- Madde 5 sayacı: onaylanan/onayda kategori SSS'leri = cutii tort, Crăciun, Tacâmuri, Caserole, Globuri, Pungi cadou, Cutii pizza, Baloane (8). Uygulandığı teyit edilen: doğrulanamadı (yazılımcıdan "uygulandı" bilgisi gelmedi) → madde 6 (SSS sayfası) uygulama teyidi gelince.

## 2026-11-30 — Haftalık GEO testi kuruldu + madde 7 (Bing/IndexNow) öne alındı
- geo-olcum.md: 30 sabit soru, taban 0/30. Hornbach (Ferroshop 9/10), Action (Emmar 9/10), Altex/eMAG baskın.
- Bloglarda bu soruların 6'sına birebir cevap var ama görünmüyor → madde 7 (Bing Webmaster + IndexNow / site haritası gönderimi) dış bloglar için de ŞART; madde 9 (dış bloglar) bulunurluk olmadan işe yaramaz. Deney #1 (deneyler.md).
- Tumblr robots.txt google-extended, claudebot, ccbot, applebot-extended'i kapatıyor (platform ayarı, bizim değil) → Tumblr yazıları Gemini/Claude/Apple yapay zekâ kullanımına kapalı olabilir; Google/Bing aramasına açık. GEO için uzun ve alıntılanacak içerik Blogger/WordPress'e.
- Madde 8 (Google İşletme Profili) + 10 (dizinler): haftalık link onayında (link-firsatlari-hafta1).
GEO listesi: 1 ☑ · 2 ◐ · 3 ◐ · 4 ◐ · 5 ◐ · 7 ◐ (öneri) · 8 ◐ (onayda) · 6, 9, 10 ☐. Sıradaki: madde 6 (SSS sayfası) onaylanan kategori SSS'leri uygulanınca.
GEO listesi ilerlemesi: 1 ☑ · 2-10 ☐

## 2026-11-24 — Madde 1: Cloudflare'de yapay zekâ okuyucuları
Durum: Ön denetime göre AmbalajShop ve Emmar'da RO/MD dışındaki insan ziyaretçilere doğrulama (challenge) var; doğrulanmış botlar istisna. Risk: ChatGPT/Perplexity/Claude "kullanıcı adına" canlı okumaları (ChatGPT-User, Perplexity-User, Claude-User) çoğunlukla ABD/AB IP'lerinden gelir ve "doğrulanmış arama botu" sayılmayabilir → sayfa yerine doğrulama ekranı okurlar → bizi kaynak gösteremezler.
Gözlem: bugün WebSearch'te "site:ambalajshop.ro" ve "site:emmar.ro" sorguları sonuç döndürmedi (araç Google değil; dizin durumu doğrulanamadı — ama Bing/diğer dizinlerde zayıf görünürlük sinyali olabilir).
Patronun/yazılımcının yapacağı kontrol (para gerektirmez):
1. Cloudflare → Security → Events: son 7 gün, filtre User-Agent içerir "GPTBot | OAI-SearchBot | ChatGPT-User | PerplexityBot | Perplexity-User | ClaudeBot | Claude-User | bingbot". Eylem "Managed Challenge/Block" olan var mı?
2. Varsa: coğrafi doğrulama kuralına istisna ekle → "Verified Bot" kategorisi + yukarıdaki user-agent'lar (Cloudflare "AI Crawlers / AI Assistants" bot kategorileri varsa onları "Allow"). Ferroshop'ta bu kural yok → karşılaştırma için referans.
3. Cloudflare "AI Scrape Shield / Block AI bots" ayarı açıksa KAPAT (robots.txt'teki izinle çelişir).
Sıradaki GEO adımı (yarın): Madde 2 — llms.txt tutarlılığı (AmbalajShop 503 ürün ↔ "1.000 variante").

## 2026-11-24 (2. tur) — Madde 1 KANIT + Madde 2 başladı
- WebFetch (yurt dışı, doğrulanmamış otomatik okuyucu): ambalajshop.ro/llms.txt → 403, emmar.ro/llms.txt → 403, ferroshop.ro/llms.txt → 200. Fark = RO/MD dışı doğrulama kuralı. Kullanıcı adına okuyan yapay zekâ ajanları da büyük olasılıkla aynı engele takılıyor (Cloudflare Events ile kesinleşecek).
- Onaya sunuldu: calisma/cikti/onaylar/cloudflare-yapay-zeka-istisnasi.json (WAF Skip kuralı). Durum: madde 1 ◐ (onay bekliyor).
- Madde 2 llms.txt — Ferroshop: 2568 aktif ürün (katalog 2566 ✓ tutarlı), 67 kategori, NOVAPAK AMBALAJE S.R.L., CUI RO50775666, Șos. Afumați 96, 077190 Voluntari, Ilfov, tel +40 749 245 152 / +40 745 305 935, office@ferroshop.ro, L-V 08:00-17:30. → Bu bilgiler Organization şeması (madde 3) için referans; Google İşletme Profili ve Facebook ile aynı olmalı.
- AmbalajShop/Emmar llms.txt okunamadı → istisna uygulanınca tekrar kontrol (AmbalajShop "503 produse" ↔ meta "1.000 variante").
GEO listesi ilerlemesi: 1 ◐ (onayda) · 2 ◐ (Ferroshop ☑, diğer ikisi engelde) · 3-10 ☐

## 2026-11-25 — Madde 3: Organization şeması (Ferroshop) ◐
- Ferroshop llms.txt bilgileriyle (24.11) OnlineStore JSON-LD hazırlandı → onay: calisma/cikti/onaylar/ferroshop-organization-semasi.json. sameAs linkleri bekleniyor (patron).
- AmbalajShop/Emmar: llms.txt bilgileri bu agent'tan okunamıyor (veri merkezi IP'si, sorun DEĞİL) → aynı şema için adres/telefon/CUI yönetim sohbetinde teyit edilsin. Madde 2 (AmbalajShop "503 produse" ↔ meta "1.000 variante") site-duzeltmeleri P2'de açık.
- Yerel sinyal: "depozit suruburi bucuresti", "lacat bucuresti" → Voluntari deposu her yerde aynı ifadeyle geçmeli (site, llms.txt, GİP).
GEO listesi: 1 ☑ · 2 ◐ · 3 ◐ · 4-10 ☐. Sıradaki: madde 4 (ürün şemasına brand/gtin — Ferroshop'ta GTIN %49 dolu, önce onları şemaya bas).

## 2026-11-24 (yönetim sohbeti) — Madde 1 KAPANDI: yapay zekâ erişimi açık
Yapay zekâ asistanının ABD'den canlı okuması: ambalajshop.ro ve emmar.ro llms.txt, robots.txt, ana sayfa, ürün sayfası → hepsi gerçek içerik, engel yok. Emmar robots.txt 18 yapay zekâ tarayıcısını açıkça davet ediyor. GitHub'dan görülen 403 veri merkezi IP'si yüzünden (yanlış alarm). GEO listesi: 1 ☑. Not: Emmar ana sayfasında H1 yok (ana sayfa önerisi bunu kapsıyor).

## 2026-11-26 — Madde 4: ürün şemasına brand/gtin ◐
- Ferroshop: katalogda ürünlerin ~%49'unda gtin + mpn dolu (ör. GS-AL25 → 6421000018354), marka %100 boş. Product JSON-LD'ye gtin13/mpn/sku (+brand sadece doluysa; "Ferroshop" marka diye YAZILMAZ, satıcıdır) → onay: calisma/cikti/onaylar/ferroshop-urun-semasi-gtin.json.
- AmbalajShop/Emmar GTIN %100 yok → üreticiden barkod gelmeden ilerlemez.
GEO listesi: 1 ☑ · 2 ◐ · 3 ◐ · 4 ◐ · 5-10 ☐. Sıradaki: madde 5

## 2026-11-27 — Madde 5: kategori rehber + SSS ◐
- Onaya sunuldu: Emmar Crăciun ana kategori (SSS: en-gros/paket, exterior IP44, geam, masă) ve AmbalajShop Tacâmuri (SSS: AB plastik yasağı 2019/904, set adetleri, livrare seti, pungi). Öncekiler: AmbalajShop cutii tort ☑ onaylandı, personalizate ☑ onaylandı.
- Alıntılanabilirlik ilkesi: her SSS cevabı ilk cümlede net + sayı/birim (buc, cm, IP44); fiyat yok (değişken).
- Kalan madde 5 işleri: Ferroshop "Sisteme fixare" (dübel duvar tipi verisi bekleniyor), AmbalajShop "Pahare" (oz↔ml tablosu), Emmar "Lumânări cu cifre".
## 2026-12-02 — Madde 5 devam: 2 yeni kategori SSS onayda
- Emmar "Lumânări și decor pentru tort" (eğitimdeki "Lumânări cu cifre" bekleyen işi kapandı; SSS: preț pe pachet, aynı cifră/paket, boylar 4,8–19 cm, suport) ve AmbalajShop "Boluri" (SSS: çorba için hangi kâse, kapak dahil mi, set adedi, salata).
- GEO testinde Emmar #4 "unde găsesc lumânări cu cifre pentru tort" 30.11'de 0 (shein, sezamo) → 07.12 pazartesi testinde ilk karşılaştırma (sayfa uygulanmış olursa).
- Kalan madde 5: Ferroshop "Sisteme fixare", AmbalajShop "Pahare" (oz↔ml).
## 2026-12-03 — Madde 5: Emmar "Decor și masă de petrecere" SSS onayda (9. kategori SSS); madde 6 hazırlık
- Madde 6 planı (SSS sayfası, marka başına "Întrebări frecvente"): sadece CANLIYA ALINMIŞ kategori SSS'leri toplanır (sayfada görünmeyen soruya FAQPage şeması yasak). Kaynak onaylar: AmbalajShop → cutii tort, personalizate, caserole, tacâmuri, cutii pizza, boluri; Emmar → Crăciun, globuri, pungi cadou, baloane, lumânări tort, decor petrecere. Engel: hiçbirinin canlıya alındığı teyit edilmedi (katalog başlıkları değişmemiş). Uygulama teyidi gelince taslak onaya.
GEO listesi: 1 ☑ · 2 ◐ · 3 ◐ · 4 ◐ · 5 ◐ · 6 ◐ (hazırlık) · 7-10 ☐.
## 2026-12-05 — Madde 5: AmbalajShop "Cutii pentru prăjituri" SSS onayda (13. kategori SSS)
- 4 soru (H45/H80 seçimi, kapak dahil mi, set adedi, tek pastalık kutu); her cevap ilk cümlede net + mm/buc. Fiyat yok.
- Engel aynı: önceki 12 kategori SSS'nin hiçbiri canlıda teyitli değil → madde 6 (SSS sayfası) ve 07.12 GEO testi karşılaştırması uygulama teyidine bağlı. Yeni SSS üretimini yavaşlat, uygulamayı takip et.
## 2026-12-06 — Madde 5: AmbalajShop "Pahare" oz→ml tablosu + 5 SSS onayda (14. kategori SSS; 24.11'den beri bekleyen iş kapandı)
- Alıntılanabilir öğe: oz→ml tablosu (4/6–7/8/12/16 oz, "aprox.", 1 oz ≈ 29,6 ml) + "kapak dahil mi" net cevabı. GEO soru #6 (pahare carton 8/12 oz en gros) 30.11'de 0 → sayfa canlıya alınınca karşılaştır.
- Kalan madde 5: Ferroshop "Sisteme fixare". Engel aynı: önceki 13 SSS canlıda teyitsiz.
## 2026-12-08 — Madde 2: llms.txt sayı tutarlılığı ◐
- Denetim 08.12 ürün sayıları: AmbalajShop 494 (llms.txt "503 produse", ana sayfa meta "1.000 variante"), Emmar 2181 (Kasım 2649), Ferroshop 2543 (Kasım 2566). Katalog sürekli değişiyor → llms.txt ve meta'da SABİT sayı eskiyor; yapay zekâ çelişkili sayıyı "güvenilmez" sayar.
- Öneri (yazılımcı, site-duzeltmeleri 08.12): llms.txt'teki sayıyı ya feed'den günlük otomatik üret ya da yuvarlak/kalıcı ifade kullan ("peste 450 de produse" / "sute de produse"). Yeni site metni onayı DEĞİL (uygulama kuralı) → not olarak.
- Yeni SSS üretimi durduruldu (14 kategori SSS onaylı, 0 canlıda teyitli) → madde 6 uygulama teyidini bekliyor.
## 2026-12-09 — Madde 5 (kategori SSS): "ce robinet trebuie la masina de spalat"
- Bu soruda rehber yok; cevap kaynağı Hornbach ürün sayfaları. "Robineți apă" metni (bekletilen) SSS'ine bu soru + net cevap ("1/2" × 3/4"; chiuvetă + mașină → combinat 1/2 × 3/8 × 3/4") eklenecek; Blogger rehberi (brief 09.12) alıntılanabilir ilk 2 cümleyle.
## 2026-12-22 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "robinet tur sau retur", "ce înseamnă cc la o formă de copt", "câte tunuri de confetti". Yazılardan mevcut 4 blog yazımıza iç bağ (dizine girme sinyali).
- AEO 22.12: ambalajshop 58/70, emmar 54/70, ferroshop 58/70 (değişmedi); emmar feronerie/index.md hâlâ 51K token (T18).
## 2026-12-23 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce pungă pentru baghetă", "termostat cu fir sau fără fir", "ce inscripție din baloane aleg". 3 iç bağ (kraft poşet, calorifer vanası, lateks balon).
- AEO 23.12: ambalajshop 59/70 (+1), emmar 54/70, ferroshop 58/70. Emmar feronerie/index.md 51.305 token, hâlâ sınırın üstünde (T18).
## 2026-12-24 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce înseamnă K2/K8/K35 la cutii", "ce vas de expansiune să aleg", "câte baloane inimă îmi trebuie". 6 iç bağ mevcut blog yazılarımıza.
- AEO 24.12: ambalajshop 59/70, emmar 54/70, ferroshop 58/70 (değişmedi); T18 açık.
## 2026-12-25 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "câți macarons încap într-o cutie", "ce înseamnă 1,4–2,8 bar la presostat", "câte seturi pentru un majorat cu 20 de invitați". 6 iç bağ mevcut blog yazılarımıza.
- AEO 25.12: ambalajshop 59/70, emmar 54/70, ferroshop 58/70 (değişmedi); emmar feronerie/index.md 51.305 token, T18 açık.
## 2026-12-26 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce felie de tort intră în cutie", "ce rol are supapa de sens", "ce decor pentru 1 an". 6 iç bağ mevcut blog yazılarımıza.
- AEO 26.12: ambalajshop 59/70, emmar 54/70, ferroshop 58/70 (değişmedi); T18 açık.
## 2026-12-27 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce suport pentru monoporții", "sorb simplu sau cu supapă", "câte pungi cadou pentru 20 de copii". 7 iç bağ mevcut blog yazılarımıza.
- AEO 27.12: ambalajshop 59/70, emmar 54/70, ferroshop 58/70 (değişmedi); T18 açık. Semrush panosu 26.12: AI Visibility 20 (-1), anılma 8 (+1).
## 2027-01-02 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce șervețele intră în dispenser / câte pachete pe lună", "ce înseamnă FFM, MFM, MMM", "câte dulciuri pun în piñata". 5 iç bağ mevcut blog yazılarımıza.
- AEO 02.01: 59/54/58 (değişmedi); T18 açık. 30 soru testi pazartesi 04.01.
## 2027-01-01 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce mărime de doner box", "ventil de lavoar cu sau fără preaplin", "ce pregătesc la o zi de naștere cu tema fotbal". 5 iç bağ mevcut blog yazılarımıza.
- AEO 01.01: 59/54/58 (değişmedi); T18 açık. Blogger ghidulambalajelor site haritası 28 adres (31.12: 27).
## 2026-12-31 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce mărime de sosieră", "ce lungime de furtun la mașina de spălat / de ce picură racordul", "ce pregătesc la o petrecere curcubeu". 6 iç bağ mevcut blog yazılarımıza.
- AEO 31.12: 59/54/58 (değişmedi); T18 açık. Blogger ghidulambalajelor site haritası 27 adres (30.12: 26).
## 2026-12-30 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "câte porții intră într-o tavă de aluminiu", "flotor lateral sau de jos", "ce pregătesc la o petrecere cu astronauți". 6 iç bağ mevcut blog yazılarımıza.
- AEO 30.12: 59/54/58 (değişmedi); T18 açık. Blogger site haritaları: ghidulambalajelor 26, ghid-instalatii 15 adres (28.12: 24 ve 13).
## 2026-12-29 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "ce bol pentru salată la pachet", "ce rol are filtrul antimagnetită", "ce îmi trebuie la o petrecere cu unicorn". 6 iç bağ mevcut blog yazılarımıza.
- Semrush AI Visibility (veri 27.12): ambalajshop 20 puan, 8 anılma (7 ChatGPT, 1 AI Mode; Google AI Overview ve Gemini 0); sanito 32/81, e-ambalaj 23/30. Boşluk Google tarafında → önce blogların Google dizinine girmesi.
## 2026-12-28 — Madde 5/9: 3 rehber (ilk cümle net cevap + tablo + SSS)
- Karşılanan sorular: "câte compartimente pentru meniul zilei", "ce cartuș de filtru aleg / ce mărime am", "ce decor pe tortul copilului". 6 iç bağ mevcut blog yazılarımıza.
- AEO 28.12: ambalajshop 59/70, emmar 54/70, ferroshop 58/70 (değişmedi); emmar feronerie/index.md 51.305 token, T18 açık.
- Blog tanısı 28.12: Blogger site haritalarında 24 (ghidulambalajelor), 13 (ghid-instalatii), 18 (ideidecadouri) adres; WordPress bulut IP'sine 403 (engel kanıtı değil).
(eski) Sıradaki: madde 6 (SSS sayfası) — onaylanan kategori SSS'lerini tek sayfada toplamak. (kategori rehber + SSS; tort ve personalizate onayları buna da sayılır; sırada Ferroshop "Sisteme fixare").
