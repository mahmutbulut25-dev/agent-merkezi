# Kurulum sırası (patron 19.12.2026: "kurulumu sıraya al" → "hepsi gitupa kurulacak", canlı siteye dokunmadan)
Kural: hepsi ücretsiz, canlı sitelerimize (ambalajshop.ro, emmar.ro, ferroshop.ro) dokunmaz.
| # | iş | durum |
|---|---|---|
| 1 | Rakip izleme | ZATEN VAR: rakip-takip agent'ı (araclar/rakip_takip.py, sitemap + sayfa farkı) |
| 2 | claude-seo (MIT) 10 beceri → agents/seo-analist/beceriler/claude-seo (bilgi kaynağı) | KURULDU 19.12 |
| 3 | Romence kalite kapısı araclar/ro_kalite.py (ș/ț otomatik, diakritik + LanguageTool raporu) | KURULDU 19.12 |
| 4 | IndexNow (rehber siteler) | ZATEN VAR (rehber-site.yml) |
| 4b | agentic-seo denetimi → araclar/aeo_denetim.py (seo-analist hazırlığı); rehber puanı %50 → %77–83 | KURULDU 19.12 |
| 5 | Rehber sitesi iyileştirme: AI botlarına robots izni, <main>/<article>, her kategoriye index.md | KURULDU 19.12 |
| 6 | Google Trends mevsim takvimi (trends-takvim.yml, pazar) → hafiza/seo-analist/trends/TAKVIM.md | KURULDU 19.12 |
| 7 | Ortak marka bağlam belgesi hafiza/marka-baglam.md (CLAUDE.md'den bağlı) | KURULDU 19.12 |
| 0 | ChatGPT ürün feed'i: rehber/<marka>/chatgpt-feed.jsonl (her gece; 1080/3078/1968 satır) | DOSYA HAZIR — başvuru (chatgpt.com/merchants) patron kararı |
| 8 | Postiz (resmi API ile paylaşım; sunucu/anahtar gerekir) | patron kararı |
Patron kararı bekleyenler: GSC servis hesabı + Bing API anahtarı (patron GitHub secret'a koyar), ChatGPT başvurusu, Postiz.
