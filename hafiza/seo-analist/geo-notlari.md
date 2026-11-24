# GEO (yapay zekâ görünürlüğü) notları
GEO listesi ilerlemesi: 1 ◐ · 2-10 ☐

## 2026-11-24 — Madde 1: Cloudflare'de yapay zekâ okuyucuları
Durum: Ön denetime göre AmbalajShop ve Emmar'da RO/MD dışındaki insan ziyaretçilere doğrulama (challenge) var; doğrulanmış botlar istisna. Risk: ChatGPT/Perplexity/Claude "kullanıcı adına" canlı okumaları (ChatGPT-User, Perplexity-User, Claude-User) çoğunlukla ABD/AB IP'lerinden gelir ve "doğrulanmış arama botu" sayılmayabilir → sayfa yerine doğrulama ekranı okurlar → bizi kaynak gösteremezler.
Gözlem: bugün WebSearch'te "site:ambalajshop.ro" ve "site:emmar.ro" sorguları sonuç döndürmedi (araç Google değil; dizin durumu doğrulanamadı — ama Bing/diğer dizinlerde zayıf görünürlük sinyali olabilir).
Patronun/yazılımcının yapacağı kontrol (para gerektirmez):
1. Cloudflare → Security → Events: son 7 gün, filtre User-Agent içerir "GPTBot | OAI-SearchBot | ChatGPT-User | PerplexityBot | Perplexity-User | ClaudeBot | Claude-User | bingbot". Eylem "Managed Challenge/Block" olan var mı?
2. Varsa: coğrafi doğrulama kuralına istisna ekle → "Verified Bot" kategorisi + yukarıdaki user-agent'lar (Cloudflare "AI Crawlers / AI Assistants" bot kategorileri varsa onları "Allow"). Ferroshop'ta bu kural yok → karşılaştırma için referans.
3. Cloudflare "AI Scrape Shield / Block AI bots" ayarı açıksa KAPAT (robots.txt'teki izinle çelişir).
Sıradaki GEO adımı (yarın): Madde 2 — llms.txt tutarlılığı (AmbalajShop 503 ürün ↔ "1.000 variante").
