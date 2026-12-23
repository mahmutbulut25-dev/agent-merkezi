# Sosyal paylaşım link rotasyonu (patron 21.12.2026: "paylaşım kuyruğuna al, bize ek backlink kaynağı olsun")
Amaç: her kanal markanın sitesine ve kendi içerik ağımıza DÜZENLİ ve ÇEŞİTLİ bağlantı versin (aynı adres tekrar tekrar değil).

## Kurallar
- Her gönderide TEK link. Aynı URL aynı kanalda 14 gün içinde tekrar edilmez (kayıt: paylasilanlar.md).
- Karışım (haftalık, kanal başına): %60 sitenin KATEGORİ/ÜRÜN sayfası · %25 kendi blog yazımız (Blogger/WordPress/Tumblr,
  hafiza/dagitim/yayinlar.jsonl) · %15 yapay zekâ rehber sitemiz (rehber/<marka>/ — Cloudflare Pages adresi config'de).
- AmbalajShop'ta rehber payının içinde haftada 1 kez hesaplayıcı: https://ghid-ambalaje-horeca.pages.dev/calculator/
  (kural ve metin: hafiza/hesaplayici/PAYLASIM.md).
- Linkler SADECE depodan: feed/katalog (calisma/veri/katalog-<marka>.json veya rehber/<marka>/chatgpt-feed.jsonl "url"),
  yayinlar.jsonl, rehber/<marka>/sitemap.xml. Canlı siteye istek atılmaz, link uydurulmaz. UTM ekleme (temiz adres).
- Marka eşleşmesi: AmbalajShop gönderisi → ambalajshop.ro; Emmar → emmar.ro; FerroShop → ferroshop.ro (11.12 takası: Emmar=tesisat/hırdavat,
  FerroShop=parti/kutlama/doğum günü; 21.12'den beri Crăciun/yılbaşı linki YOK).
- Konu sırası: hafiza/seo-analist/sezon-plani.md (önce oradaki kategoriler) — paylaşım, blogda yazılan konunun aynı kategori sayfasına
  link verirse Google'a "konu + sayfa" sinyali güçlenir.

## Kanallar ve tempo (DENGELİ)
| kanal | marka | günlük | nasıl |
| LinkedIn sayfası | AmbalajShop, Emmar, FerroShop | 1'er | Mac görevi (tarayıcı) |
| X @ambalajshop | AmbalajShop | 1 | Mac görevi (tarayıcı) |
| Bluesky | AmbalajShop (+ diğerleri açılınca) | 1–3 | GitHub dağıtım ajanı (API), BLUESKY_SIFRE_<MARKA> secret'ı eklenince |
| Telegram kanalları | 3 marka | ≤3 | GitHub dağıtım ajanı |
| Pinterest | AmbalajShop (Emmar/FerroShop açılınca) | 3 + video pinleri | Mac görevleri |
| Reddit | — | 0 | tarayıcıda engelli, ATLANIR |
