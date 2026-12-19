# GitHub'daki SEO / yapay zekâ araçları — değerlendirme (19.12.2026)
| araç | ne yapar | bize uyar mı | maliyet / gereken |
|---|---|---|---|
| bojieyang/indexnow-action (66★) | GitHub Actions ile URL'leri IndexNow'a (Bing, Yandex…) bildirir | EVET: rehber siteler (Cloudflare Pages) her gece; Bing → ChatGPT/Copilot | ücretsiz; anahtar dosyası rehber sitede (bizim) |
| eliasdabbas/advertools (1.5K★) | Python: tarama, sitemap/robots analizi, SERP, metin analizi | EVET: kendi blog/rehber sitelerimizin denetimi, rakip sitemap analizi (hafif) | ücretsiz |
| surendranb / FlorianBruniaux google-search-console-mcp | GSC verisi, URL denetimi, sitemap gönderme (dizin isteği YOK) | KISMEN: günlük GSC verisi + blog dizin durumu otomatik | Google service account JSON → patron kendisi GitHub secret'a koyar (Claude anahtar görmez) |
| towfiqi/serpbear (2.2K★) | kendi sunucunda sıra takibi + GSC | Semrush bitince sıra takibi için | ücretli SERP API (ör. serper.dev 1$/1000 sorgu) → patron kararı |
| elmohq/elmo (MIT) | ChatGPT, AI Overviews, Perplexity, Copilot'ta marka görünürlüğü takibi | yapay zekâ görünürlük ölçümü | sağlayıcı API anahtarları + değerlendirme ücreti → patron kararı |
| onvoyage-ai/gtm-engineer-skills (1.4K★) | AEO/GEO denetim + kod düzeltme becerisi | denetim: sadece kendi rehber sitelerimizde; canlı siteyi taramaz | ücretsiz |
| Google Indexing API toplu gönderim araçları | toplu dizin isteği | HAYIR: Google API'si resmi olarak sadece iş ilanı/canlı yayın sayfaları için | — |

## 2. tur (19.12.2026, "daha farklı araçlar")
| araç | kategori | bize nasıl yarar | not |
|---|---|---|---|
| dgtlmoon/changedetection.io (36K★, Apache-2.0) | rakip izleme | e-ambalaj/evamar/profipacking fiyat, yeni ürün, kampanya, sayfa değişikliği → Telegram uyarısı | ücretsiz, Docker veya GitHub Actions'ta hafif sürüm |
| puneetindersingh/open-seo-crawler (MIT) | teknik + YAPAY ZEKÂ BOT denetimi | siteyi GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot, Bingbot, Googlebot gibi açıp CDN engeli/fark arar → "yapay zekâ trafiği düştü" teşhisi | canlı siteye ~10 sayfa istek → patron izni; Mac'ten (RO IP) çalıştırılmalı |
| StJudeWasHere/seonaut (891★, MIT) | teknik denetim | kırık link, yönlendirme, eksik/çift meta, başlık sırası — bloglar ve rehber siteler | ücretsiz, Docker |
| harlan-zw/unlighthouse (5K★) | hız / Core Web Vitals | tüm sitede Lighthouse; rehber siteler | ücretsiz |
| treosh/lighthouse-ci-action (1.3K★) | hız takibi | GitHub Actions'ta her gece rehber sitelerin hız puanı | ücretsiz |
| JustinBeckwith/linkinator (1.3K★) | kırık link | blog/rehber kırık link taraması (Actions) | ücretsiz |
| meka-im/google-trends-for-agent (700★, MIT) | trend/mevsim | Romanya için göreli ilgi (geo=RO): cozonac, tort, pizza kutusu mevsimleri → içerik takvimi; RO için günlük hacim tahmini yok | ücretsiz, MCP/CLI |
| GeneralMills/pytrends (3.7K★) | trend | eski kütüphane (arşivlendi) — yukarıdaki yerine geçti | — |
| octopusOn/seo-keyword-research, FassihFayyaz/SEO-Clustering-Tool | kelime kümeleme | 332 boşluk kelimesini SERP benzerliğine göre kümelere ayırma | SERP verisi gerekir (ücretli API ya da Semrush) |
| adobe/structured-data-validator | şema doğrulama | rehber sitelerdeki JSON-LD'yi Google zengin sonuç kurallarına göre test | ücretsiz |
| koray-semantic-seo-factory, nipun-arora/semantic-seo-geek | konu haritası | "Ambalaj 101" 150 konu ağacı için yöntem | Claude becerisi |

## KARAR (patron 19.12.2026): changedetection.io mantığıyla RAKİP İZLEME → GitHub'da kurulacak, canlı sitelerimize dokunmadan; rapor Telegram'a.
Plan: Actions'ta günlük çalışan hafif izleyici (rakip site haritası + seçili ürün/kategori sayfaları: e-ambalaj, evamar, profipacking, sanito, snick),
anlık görüntüler `hafiza/rakip-takip/izleme/` altında, fark varsa (fiyat, yeni ürün, kampanya, sayfa metni) Telegram özeti. Rakip başına günde en fazla ~20 istek.

## 3. tur — Search Console / Bing derin analiz
| araç | ne yapar | gereken |
|---|---|---|
| spcaeo/seo-audit-workbook | trafik düşüşü teşhisi: site haritası taraması + GSC (düşüş öncesi/sonrası) + canlı kontroller → kanibalizasyon, dizine girmeme, zayıf içerik, yönlendirme "düzeltme listesi" (Excel) | GSC salt-okuma (servis hesabı/OAuth); siteyi "nazik" tarar → canlı site için patron izni; bloglarda serbest |
| Suganthan-Mohanadasan/Suganthans-GSC-MCP (207★) | Claude'a GSC verisi hakkında soru sorma (içerik çürümesi vb.) | GSC yetkisi (README okunamadı — GitHub sayfa sınırı) |
| publicusdijital-ai/queryloom | GSC'den düşük CTR'li sorgular, 4–20. sıra (yakın) kelimeler | GSC verisi (bizde UI'dan okunan JSON var) |
| izzipizzy/gsc-hub | çok site/hesaplı GSC paneli (3 marka + bloglar tek yerde) | GSC yetkisi |
| NmadeleiDev/bing_webmaster_cli | Bing Webmaster API (veri + URL gönderimi), agent'lar için | Bing API anahtarı → patron GitHub secret'a koyar |
| ugo-anums/log-file-analyzer | sunucu loglarından bot davranışı, LLM tarayıcı (GPTBot vb.) etkinliği, tarama bütçesi israfı | sunucu/Cloudflare logu (sunucudaki Claude dışa aktarabilir) |
| SeoToolkit/web-analytics-agent-skill (52★) | trafik teşhisi, platformlar arası (GSC/Bing/GA) agent becerisi | ilgili API yetkileri |
| NicoSKOOL/seo-mods, allanreda/SEO-Keyword-Cannibalization-Detector | kelime kanibalizasyonu (aynı kelimede yarışan sayfalar) | GSC verisi |

## 4. tur (19.12.2026)
| araç | ne yapar | bize nasıl | not |
|---|---|---|---|
| AgriciDaniel/claude-seo (36K★, MIT) | Claude Code için 30 alt beceri + 20 alt agent: teknik, içerik/E-E-A-T, kelime kümeleme, şema, GEO, yerel/GBP, backlink, e-ticaret, drift izleme | SEO agent'ımızın beyni: bloglar, rehber siteler, GSC verisi; rapor üretir, siteyi kendisi değiştirmez | temel kullanım anahtarsız; Google API'leri ücretsiz opsiyonel; DataForSEO ücretli opsiyonel. Canlı site denetimi = tarama → patron izni |
| languagetool-org/languagetool (15K★) | 25+ dilde dilbilgisi/yazım denetimi (Romence dahil) | yayından önce Romence metin kalite kapısı ("yanlış paylaşma") | ücretsiz, Docker/CLI |
| AndyTheFactory/RO-Diacritics | Romence diakritik (ă, â, î, ș, ț) düzeltme | blog/LinkedIn/Pinterest metinlerinde diakritik kontrolü | ücretsiz Python |
| AnswerDotAI/llms-txt (2.7K★) | llms.txt standardı | rehber sitelerimizin llms.txt'sini standarda göre denetle | ücretsiz |
| nuhmanpk/YoutubeTags | YouTube video etiketlerini API'siz çıkarır | rakip/sektör videolarının etiketleri → Shorts başlık/etiketleri | ücretsiz |
| Google Suggest scraper'ları | Google otomatik tamamlama | Romence soru/kelime fikirleri (28.11'de bir kez yapıldı) → ayda 1 | Google'a hafif istek |
| Alegzandra/Romanian-NLP-tools, AndyTheFactory/romanian-nlp-datasets | Romence NLP araç/veri listeleri | Romence metin analizi | — |
| searxng/searxng (40K★) | meta arama motoru | sıra takibi için UYGUN DEĞİL (README sıra takibinden söz etmiyor) | — |

## 5. tur (19.12.2026) — EN ÖNEMLİ BULGU: ChatGPT ürün feed'i
- OpenAI Product Feed Spec (developers.openai.com/commerce): ChatGPT'de ürünlerin görünmesi için yapılandırılmış ürün feed'i. Başvuru: chatgpt.com/merchants (onaylı ortaklar).
  Google uyumlu ürün verisi biçimi kabul ediliyor → mevcut Google Merchant feed'imiz (markalar.json urun_feed) kullanılabilir. Zorunlu: 9 temel alan + target_countries/store_country.
  Yapay zekâ trafiği düşüşüyle ilgili olabilir (ChatGPT ürün kartları). Başvuru formu = patron onayı.
- GitHub örnekleri: arzzen/openai-product-feed (PHP üretici), rajkdas/feedship-ai-catalog-feeds (WooCommerce), angeo-dev Magento modülü — bizde gerek yok, feed GitHub Actions'ta Python ile dönüştürülebilir (canlı siteye dokunmadan, mevcut feed'den).
- MarcinZmuda/darn-content-gap-analyzer: içerik boşluğu analizi (Claude becerisi) → DataForSEO ücretli (min. 50 $ yatırım) → patron kararı.
- AntonioBlago/peec-ai-skills, staksoft/geo-seo-aeo-skill: GEO becerileri; piotrv1001/brand-mention-monitor: Reddit/Threads/Google News marka anılma takibi (Apify ücretli).
- saizul/robots-txt-lab: robots.txt test/lint (Google davranışı) → rehber sitelerimiz için.
