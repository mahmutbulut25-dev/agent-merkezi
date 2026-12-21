# MARKA BAĞLAM BELGESİ (bütün agent'lar için ortak, 19.12.2026)

Amaç: Bütün agent'lar müşteriye dönük içerikte AYNI doğrulanmış bilgiyle yazsın (patron: "sakın yanlış birşey paylaşma").
Bu belgede olmayan bir bilgiyi (fiyat, stok, süre, ölçü, sertifika, "üretici" iddiası) içerikte YAZMA;
ürün bilgisi sadece günlük feed'den/katalogdan gelir (calisma/veri/katalog-<marka>.json). Emin değilsen "doğrulanamadı".
Kaynaklar: config/markalar.json (onaylı metinler ve sayılar), CLAUDE.md, patron talimatları.
Bu belgeyi sadece patron kararıyla veya config/markalar.json değişince güncelle.

## Şirket (müşteriye görünen yerde şirket adı değil MARKA adı kullanılır)
- NOVAPAK AMBALAJE S.R.L. — CUI/TVA RO50775666 — Șos. Afumați 96, Voluntari, Ilfov 077190, România.
- Sadece online satış; fiziksel mağaza yok. Hedef pazar sadece Romanya. Müşteri içeriği Romence.

## AmbalajShop.ro — https://ambalajshop.ro (ana marka)
- Kim için: B2B — pizzerii, fast-food, restaurante, cofetării, cafenele, catering, hoteluri.
- Ne satıyoruz: AMBALAJ (cutii pizza, cutii burger, caserole, pahare, pungi hârtie, boluri, tacâmuri, cutii tort…).
  Görselde ambalaj HER ZAMAN BOŞ gösterilir: "biz pasta değil kutu satıyoruz".
- Onaylı mesajlar (sadece bunlar): "Livrare în toată România" · "Comenzile primite până la ora 10:00 (luni–vineri)
  pleacă în aceeași zi" · "Expediere în aceeași zi".
- Telefon (Google işletme profilinde görünen): +40 745 305 935.
- Kişiye özel baskı (cutii pizza personalizate, pungi cu logo) konu olarak çalışılır; baskı alanı boş veya "Logo-ul tău";
  baskı süresi/renk/min. adet sadece sitede yazıyorsa.
- "Producător / fabricăm" iddiası patron onayı olmadan YAZILMAZ.

## Emmar.ro — https://emmar.ro
- Kim için: ustalar, firmalar ve bireysel müşteriler — tesisat (instalații), hırdavat (feronerie), el aletleri (scule), bahçe.
- Onaylı mesajlar: "Livrare gratuită de la 500 lei" · "Facturare pentru firme" · "Stoc real, actualizat zilnic" ·
  "Plătiți la primirea coletului" · "Consultanță tehnică" · "Scule și materiale, livrate în toată România".

## FerroShop.ro — https://ferroshop.ro
- Kim için: B2C — PETRECERI, ANIVERSĂRI, ZILE DE NAȘTERE (baloane, lumânări tort, coifuri, decor tort, pungi/cutii cadou) + casă; en-gros și en-detail.
- 21.12.2026 patron: yılbaşı/Crăciun gündemden ÇIKTI — Crăciun/Revelion ürün ve konusu paylaşılmaz (config ferroshop.sezon_disi_kelimeler).
- Onaylı mesajlar: "Livrare gratuită de la 250 lei" · "Plata ramburs la curier" · "Livrare rapidă în toată România" ·
  "en-gros și en-detail" · "Retur în 14 zile".
- Telefon: +40 749 245 152 / +40 745 305 935 · office@ferroshop.ro · L–V 08:00–17:30 (sitenin llms.txt'sinden, 12.2026).

## Ses ve üslup (müşteri içeriği, Romence)
- Net, pratik, işletme sahibine yardım eden dil; abartı ve "cel mai bun din România" gibi kanıtsız üstünlük iddiası yok.
- Fiyat yazılmaz (değişir); "vezi prețul actual pe site" denir.
- Rakip adı anılmaz, karalama yok; başka firmanın logosu/markası görselde yok.
- Romence diakritik doğru: ș ț ă â î (virgüllü ș/ț — çengelli ş/ţ değil). araclar/ro_kalite.py denetler.

## Kanallar (kendi hesaplarımız)
- LinkedIn: SADECE AmbalajShop.ro şirket sayfası (patronun kişisel hesabı değil).
- Telegram kanalları: @ambalajshop_ro, @emmar_ro, @ferroshop_ro.
- Gerçek kişilere (gazeteci, blog sahibi, firma) DM/e-posta/yorum cevabı YOK.
