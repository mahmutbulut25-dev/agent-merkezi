# Ürün Mühendisi hafızası
- stil/stil-ham.jsonl — Stil Ambalaj 1.047 ürün sayfasının ham metni (29.12.2026, sitemap vshop_product-sitemap*.xml, ~1,5 sn aralıkla tarayıcıdan okundu)
- stil/stil-urunler.jsonl — ayrıştırılmış: Cod Produs, Baxare, Ambalare, Dimensiune, Material, Culoare, Brand, kategori (araclar/stil_ayristir.py)
  Stil'de ürün açıklaması YOK; sadece yapılandırılmış alanlar var. 87 sayfada kod yok (pasif ürün olabilir).
- eslesme.jsonl / eslesme-ozet.md — feed ↔ Stil (araclar/stil_eslestir.py). item_id = Stil kodu → "kesin-kod".
- celiskiler.md — araclar/urun_tutarlilik.py; her satır insan kontrolü ister.
- Sıradaki: zayif/yok eşleşmeleri elle doğrula → ürün dosyaları (dosyalar/<aile>/) → uyum tabloları.
