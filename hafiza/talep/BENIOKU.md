# Talep sinyali (videolar için ürün seçimi)

Patron talimatı (10 Aralık 2026): "reklamlara ve sepetlere baksınlar, en çok ne tercih ediliyorsa onu video yapsınlar".

Shorts üreticisi (araclar/shorts_uret.py) ürün seçerken önce `populer-<marka>.json` dosyasındaki sıraya bakar:

    {"kaynak": "Merchant Center tıklama + sipariş", "tarih": "2026-12-11", "urunler": ["https://ambalajshop.ro/urun/...", ...]}

Dosya yoksa eski sıra (öncelik kelimeleri) kullanılır. Veri kaynağı bağlanınca bu dosyayı günlük bir iş günceller.
