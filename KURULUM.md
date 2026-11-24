# KURULUM REHBERİ — Agent Merkezi

Toplam süre: yaklaşık 45 dakika, bir kez yapılır. Takıldığın her adımı Claude ile birlikte yapabiliriz.
Aşağıda "KAYDET" yazan her değeri bir not dosyasına geçici olarak yaz (kurulum bitince sil).

---

## 1. Telegram botu (5 dk) — telefondan
1. Telegram'da **@BotFather**'ı aç → `/newbot` yaz.
2. Ad: `Novapak Merkez` · Kullanıcı adı: `novapak_merkez_bot` (alınmışsa sonuna rakam ekle).
3. BotFather'ın verdiği jetonu **KAYDET → TELEGRAM_BOT_TOKEN** (ör. `7123456789:AAF...`).

## 2. Ortak parola (1 dk) — Mac Terminal
```
openssl rand -hex 24
```
Çıkan değeri **KAYDET → KAPI_SECRET**.

## 3. Claude jetonu (3 dk) — Mac Terminal
Claude Code kurulu değilse önce: `npm install -g @anthropic-ai/claude-code`
```
claude setup-token
```
Tarayıcıda onayla. Verilen `sk-ant-oat...` jetonunu **KAYDET → CLAUDE_CODE_OAUTH_TOKEN**.
> Agent çalışmaları Claude aboneliğinin kullanım hakkından düşer; ayrı ödeme yoktur.

## 4. GitHub deposu (10 dk)
1. github.com'da hesap aç (yoksa).
2. Sağ üst **+ → New repository** · Ad: `agent-merkezi` · **Private** · başka bir şey işaretleme → Create.
3. Dosyaları yükle — iki yol:
   - **Kolay yol (önerilen):** Claude sohbetinde "depoyu açtım: KULLANICIADI/agent-merkezi" yaz.
     Claude GitHub bağlantısı üzerinden dosyaları kendisi yükler.
   - **Elle:** Zip'i aç. Finder'da gizli dosyaları göstermek için `Cmd + Shift + .` bas
     (`.github` klasörü görünmeli). Depo sayfasında **uploading an existing file**'a tıkla,
     klasörün İÇİNDEKİ her şeyi sürükle-bırak → Commit.

### 4a. Depo şifre kasası (Secrets)
Depo → **Settings → Secrets and variables → Actions → New repository secret**. Şunları ekle:

| Ad | Değer |
|---|---|
| `CLAUDE_CODE_OAUTH_TOKEN` | Adım 3 |
| `TELEGRAM_BOT_TOKEN` | Adım 1 |
| `KAPI_SECRET` | Adım 2 |
| `KAPI_URL` | Adım 5'te öğreneceksin |
| `TELEGRAM_CHAT_ID` | Adım 6'da öğreneceksin |

### 4b. Kapı için GitHub jetonu
Profil fotoğrafı → **Settings → Developer settings → Personal access tokens → Fine-grained tokens →
Generate new token**
- Ad: `agent-merkezi-kapi` · Süre: 1 yıl (takvime yenileme hatırlatması koy)
- Repository access: **Only select repositories → agent-merkezi**
- Permissions → Repository permissions → **Contents: Read and write**
- Oluştur → **KAYDET → GITHUB_TOKEN (kapı için)**

## 5. Kontrol kapısı — Cloudflare (10 dk)
1. dash.cloudflare.com → **Storage & Databases → KV → Create** · Ad: `agent-merkezi`.
2. **Workers & Pages → Create → Worker** · Ad: `agent-merkezi-kapi` → Deploy.
3. **Edit code** → içeriğin tamamını sil → `kapi/src/index.js` dosyasının içeriğini yapıştır → **Deploy**.
4. Worker → **Settings → Bindings → Add → KV namespace** · Variable name: `KV` · namespace: `agent-merkezi`.
5. Worker → **Settings → Variables and Secrets → Add**:
   - Text: `GITHUB_REPO` = `KULLANICIADI/agent-merkezi`
   - Text: `TELEGRAM_CHAT_ID` = (şimdilik boş bırak; Adım 6)
   - Secret: `TELEGRAM_BOT_TOKEN`, `KAPI_SECRET`, `GITHUB_TOKEN` (4b'deki jeton)
6. Worker → **Settings → Triggers → Cron Triggers → Add** · `*/15 * * * *`
7. Worker adresini kopyala (ör. `https://agent-merkezi-kapi.HESAP.workers.dev`) →
   GitHub Secrets'a **`KAPI_URL`** olarak ekle.

> Terminal sevenler için: `cd kapi && npx wrangler deploy` (wrangler.toml hazır; KV id'sini yazman yeterli).

## 6. Telegram'ı bağla (3 dk)
1. Tarayıcıda aç: `https://<WORKER-ADRESİ>/kurulum?anahtar=<KAPI_SECRET>`
   Ekranda `"ok": true` görmelisin.
2. Telegram'da botuna `/start` yaz → bot sana **Chat ID**'ni söyler.
3. Bu sayıyı iki yere gir:
   - Cloudflare Worker → Variables → `TELEGRAM_CHAT_ID`
   - GitHub Secrets → `TELEGRAM_CHAT_ID`
4. Bota tekrar `/start` yaz → yardım menüsü gelirse bağlantı tamam. ✅
   (Bundan sonra bot SADECE senin mesajlarına cevap verir.)

## 7. İlk test (5 dk)
1. Telegram: `/calistir site-sagligi` → 1–3 dakika içinde site raporu gelir.
2. Telegram: `merhaba, ekipte kimler var?` → Yönetici cevap verir.
3. Telegram: `/durum` → son çalışmalar listelenir.
4. GitHub → **Actions** sekmesi: işler yeşil ✓ olmalı. "Kalite Kontrol" da yeşil olmalı.

Bundan sonra her sabah **08:30**'da brifing, pazartesi **09:00**'da haftalık karne gelir.
Site Sağlığı günde iki kez kontrol eder ve **sadece sorun olursa** yazar.

---

## Günlük kullanım — kısa kılavuz
| Ne istiyorsun | Ne yaz |
|---|---|
| Sistem nasıl? | `/durum` |
| Onay bekleyenler | `/onaylar` |
| Ekip ve saatler | `/agentlar` |
| Bir agent'ı hemen çalıştır | `/calistir site-sagligi` |
| Her şeyi acil durdur | `DUR` |
| Yeniden başlat | `DEVAM` |
| Soru / istek / ayar | Normal cümleyle yaz: "sosyal medyayı 12:00'ye al", "dün ne oldu?" |

Onay mesajlarında: **✅ Onayla** (birebir uygulanır) · **✏️ Düzelt** (sonraki mesajın not olur) · **❌ İptal**

---

## Sonraki bağlantılar (agent'ları açarken)

### Sosyal Medya → Meta jetonu (`META_HESAPLAR`)
Kendi sayfaların için uygulama incelemesi (App Review) gerekmez; uygulamada yönetici olman yeterli.
Business Settings → Users → **System users** → Add (Admin) → sayfaları ve Instagram hesaplarını ata →
**Generate token** (uygulamanı seç; izinler: `pages_show_list`, `pages_read_engagement`,
`pages_manage_posts`, `instagram_basic`, `instagram_content_publish`; süre: **Never**).
GitHub Secret `META_HESAPLAR`:
```json
{
  "ambalajshop": {"token": "EAA...", "fb_sayfa_id": "...", "ig_hesap_id": "..."},
  "emmar":       {"token": "EAA...", "fb_sayfa_id": "...", "ig_hesap_id": "..."},
  "ferroshop":   {"token": "EAA...", "fb_sayfa_id": "...", "ig_hesap_id": ""}
}
```
Ürünler için `config/markalar.json` → `urun_feed` alanına Google Merchant feed adresini yaz.

### SEO Analisti → Search Console (`GSC_HESAP_JSON`)
console.cloud.google.com → yeni proje → **Google Search Console API**'yi etkinleştir →
IAM → **Service accounts** → oluştur → Keys → **JSON** indir.
Search Console → her mülk → Ayarlar → Kullanıcılar → hizmet hesabının e-postasını **Kısıtlı** ekle.
GitHub Secret `GSC_HESAP_JSON` = JSON dosyasının tüm içeriği.
`config/markalar.json` → `gsc_mulk`: ör. `sc-domain:ambalajshop.ro`.

### Rakip Takip
`config/rakipler.json` dosyasını rakiplerin siteleriyle doldur.

---

## Maliyet
- GitHub (gizli depo): ayda 2.000 dakika ücretsiz. Tahmini kullanım: ~800–1.200 dk/ay.
- Cloudflare Worker + KV: ücretsiz katman yeterli.
- Telegram: ücretsiz.
- Claude: mevcut aboneliğin (kullanım limitinden düşer).

## Sorun giderme
- **Bot cevap vermiyor** → Adım 6.1'deki kurulum adresini tekrar aç; `TELEGRAM_CHAT_ID` doğru mu?
- **"Yönetici'ye iletildi" geliyor ama cevap gelmiyor** → GitHub → Actions'ta son işe bak.
  `CLAUDE_CODE_OAUTH_TOKEN` veya `KAPI_URL` eksik olabilir.
- **"GitHub'a ulaşılamadı"** → 4b'deki jetonun süresi dolmuş veya izni eksik.
- **Kalite Kontrol kırmızı** → son değişiklik bir şeyi bozmuş; Claude sohbetinde "kalite kontrol kırmızı" yaz.

## Görsel üretimi — kendi ChatGPT hesabınla (EK ÜCRET YOK)
Sosyal medya görselleri bilgisayar kapalıyken de bulutta, senin ChatGPT hesabınla üretilir. OpenAI'nin resmî
Codex aracı kullanılır: ayrı ücret yok, ChatGPT planının Codex kullanım hakkından düşer (ücretsiz planda görsel yok;
Plus ve üstünde var). Bir kere bağlanır:
1. (Gerekirse) ChatGPT → Ayarlar → Güvenlik → "Codex için cihaz kodu ile giriş" seçeneğini aç.
2. Telegram'a /chatgpt_bagla yaz. 1-2 dakika içinde bir link ve kod gelir.
3. Linki aç, kendi ChatGPT hesabınla gir, kodu yaz. "✅ ChatGPT hesabın bağlandı" mesajı gelir.
Oturum bilgisi şifreli olarak kontrol kapısında durur; depoya, loglara, Claude'a gitmez. Oturum düşerse
(şifre değişikliği, çıkış vb.) sistem haber verir, tekrar /chatgpt_bagla yazman yeterli.
Günlük görsel sınırı: GitHub → Variables → OPENAI_GORSEL_GUNLUK (varsayılan 9).

İsteğe bağlı, ÜCRETLİ yedek yol: OPENAI_API_KEY secret'ı eklenirse ve hesap bağlı değilse API kullanılır.
Hesap bağlıyken API anahtarı hiç kullanılmaz.
