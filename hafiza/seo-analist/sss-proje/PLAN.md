# Ürün Soru-Cevap (SSS) projesi — AmbalajShop (başlangıç 29.12.2026)
Patron (29.12 00:39): "hemen acil uygulamayalım. bütün ürünleri çok iyi inceleyip ürünleri çok iyi anlamamız gerekiyor. sonra sorulacak
soruları ve verilebilecek en iyi cevapları organize edelim. çok önemli bu. yanlış bir bilgi ürünün alınmasını engeller."
→ ACELE YOK. Sıra: 1) ürün dosyaları (tanıma) 2) soru bankası 3) cevaplar 4) bağımsız kontrol 5) patrona örnek 6) yazılımcı listesi.

## Kapsam
Feed (rehber/ambalajshop/chatgpt-feed.jsonl, 23.12): 1.071 varyant, 416 ürün sayfası (hepsi stokta).

## Aşama 1 — Ürün dosyası (her ürün sayfası için)
- ne olduğu, kim kullanır; ölçü / hacim (ml, oz) / malzeme / renk / paket adedi / varyantlar — SADECE veriden
- uyum: hangi kapak hangi bardağa/kaba uyar — sadece sitede açıkça yazıyorsa
- BİLİNMEYENLER listesi (mikrodalga, fırın, sıcaklık, gıda teması belgesi vb.) → bu sorular cevaplanmaz
- aile grupları: bardak+kapak, caserola+kapak, pizza kutusu+aksesuar, pasta/tatlı kutuları, peçete+dispenser, tuvalet kâğıdı/havlu+dispenser
- Başka firma markası geçen ürünlerde (ör. "Lavazza" varyantı) SSS metninde marka adı kullanılmaz.

## Aşama 2 — Soru bankası kaynakları
- Semrush KMT (RO): soru kalıplı aramalar ~0 hacim → Romenler ürün kelimesiyle arıyor, soruyu yapay zekâya soruyor.
  Arama ekleri = müşteri kaygısı (bkz. semrush/2026-12-29/kmt-kategori-talep.md).
- Semrush AI prompt örnekleri (2026-12-22/blok7 + 2026-12-29/ai-visibility-rakipler.md)
- Search Console sorguları (gsc/ambalajshop.json)
- Rakip ürün sayfalarındaki SSS konuları (salt okuma, kopya yok)
- Müşteri soruları (çalışanların notu — gelirse)

## Aşama 3–5 — Cevap ve kontrol
- İlk cümle doğrudan cevap; fiyat/stok yok; her sayı veriyle eşleşir (otomatik betik)
- Bağımsız ikinci kontrol (ayrı ajan, sadece veri + cevap)
- Ortak sorular (teslimat, fatura, ödeme) kategori sayfasına; ürüne özel olanlar ürün sayfasına

## Açık karar (patron)
- Feed açıklamaları kısa; ürün sayfalarındaki tam açıklama gerekirse 416 sayfanın yavaş okunması patronun "canlı siteye fazladan istek yok" kuralına takılır → patron kararı.

## Patron 29.12.2026 01:20
"benden habersiz kesinlikle siteye müdahale etme" · "bilgiler toparlandıktan sonra beraber yürüteceğiz canlıya almayı" → yazılımcı listesine de taslak/çelişki YAZILMAZ; canlıya alma patronla birlikte.
Sıra: en çok satan/aranan ürünlerden başla (hafiza/talep/populer-ambalajshop.json, 99 ürün).
