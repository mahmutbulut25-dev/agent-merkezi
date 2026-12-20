# Semrush günlük çekim günlüğü (deneme süresi; veritabanı RO, masaüstü)
Rotasyon blokları: 1 KMT · 2 Positions+Pages (e-ambalaj, profipacking) · 3 aynı (sanito, evamar, snick) · 4 Backlinks (e-ambalaj, profipacking) ·
5 Backlinks (evamar, sanito, ambalajshop) · 6 Keyword Gap · 7 AI Visibility · 8 Topic Research · 9 emmar/ferroshop · 10 sonra 2 ve 4 tekrar.
Yöntem: tablo DOM'dan sayfa sayfa okunur (role=row). Ham tam JSON Mac'e indirilir (Downloads/semrush-<tarih>-<blok>.json);
Downloads klasörüne erişim yoksa depoya filtrelenmiş CSV taşınır.

| tarih | yapılan bloklar | dosyalar | not |
|---|---|---|---|
| 2026-12-20 | A (Position Tracking projesi kuruldu: 93 kelime, 5 rakip, e-posta kapalı), B, 1, 2 | 2026-12-20/*.csv, *.json, B-organic-genel-ve-degisim.md | KMT 3.546 satır okundu → depoda hacim≥20 olan 655 satır (platouri'de restoran/şehir gürültüsü ayıklandı). Positions e-ambalaj 498 / profipacking 497 okundu → depoda ambalaj satırları (183) ve trafik≥2 (164). Pages e-ambalaj 425 / profipacking 276 tekil. Ham tam veri Mac Downloads'ta; Downloads klasörü bu oturuma bağlı değildi (masaüstü uygulaması kapalı) → staging yapılamadı. |
