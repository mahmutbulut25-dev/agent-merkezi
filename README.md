# 🧭 Agent Merkezi — NOVAPAK AMBALAJE SRL

AmbalajShop.ro, Emmar.ro ve Ferroshop.ro'yu yöneten yapay zekâ agent ekibinin merkezi.
Patron telefondan (Telegram) yönetir; bilgisayar kapalıyken de 7/24 çalışır; ücretsiz altyapı.

## Organizasyon

```
👤 PATRON (Telegram, telefon)
   │   mesaj · onay düğmeleri · DUR/DEVAM
   ▼
🚪 KONTROL KAPISI (Cloudflare Worker, 7/24)
   │   saat (15 dk'da bir takvim) · nöbetçi (geciken iş alarmı) · onay kuyruğu · DUR bayrağı
   ▼
⚙️ ÇALIŞTIRICI (GitHub Actions)
   │   veri toplar → Claude'u çalıştırır → denetler → onaya sunar / uygular → raporlar → kaydeder
   ▼
🤖 AGENT'LAR (Claude, aboneliğinle)
   🧭 Yönetici · 🩺 Site Sağlığı · 📱 Sosyal Medya · 📈 SEO Analisti · 🔍 Rakip Takip · ✍️ Blog Yazarı
   │
🗂️ ORTAK HAFIZA (bu depo)
   CLAUDE.md (anayasa) · agents/*/EGITIM.md · config/ · hafiza/ (günlükler, öğrenilenler, geri bildirim)
```

## Güvenlik modeli — "Agent düşünür, çalıştırıcı uygular"
1. **Claude'un elinde hiçbir gizli anahtar yok.** Sadece dosya okur/yazar. Telegram, Meta, GitHub
   anahtarları yalnızca çalıştırıcıda ve kapıdadır.
2. **Dış dünyaya dokunan tek yer `araclar/uygula.py`.** İzin listesindeki eylem türleri dışında hiçbir
   şey yapılamaz. Onaylanan içerik birebir uygulanır; yapay zekâ onaydan sonra metni değiştiremez.
3. **Yetki seviyeleri kodla zorlanır:** seviye 0 onay sunamaz, seviye 1 doğrudan uygulayamaz.
4. **Her agent sadece kendi hafıza klasörüne yazabilir.** Başka bir dosyaya dokunursa geri alınır ve bildirilir.
5. **Yönetici yetki yükseltemez**; sadece patron Telegram'dan açıkça isterse olur ve her değişiklik bildirilir.
6. **Kapıya ulaşılamazsa iş yapılmaz** (güvenli tarafta kalma). DUR yazınca her şey anında durur.
7. **Nöbetçi:** takvimli bir iş 90 dakikada bitmezse alarm gelir. Çöken iş için anında alarm gelir.
8. **Öğrenme döngüsü:** patronun her onay/ret/düzeltmesi agent'ın `geri-bildirim.jsonl` dosyasına yazılır,
   agent bir sonraki çalışmada bunu okur.

## Klasörler
| Yol | İçerik |
|---|---|
| `CLAUDE.md` | Anayasa — bütün agent'ların uyduğu kurallar |
| `config/agents.json` | Ekip: kim, hangi seviye, ne zaman çalışır |
| `config/markalar.json` | Markalar, siteler, ürün feed'i, Search Console mülkü |
| `config/rakipler.json` | Takip edilen rakipler |
| `agents/<ad>/EGITIM.md` | Her agent'ın eğitim dosyası (görev tanımı) |
| `araclar/` | Çalıştırıcı ve veri toplama araçları |
| `hafiza/` | Günlükler, agent hafızaları, patron geri bildirimleri |
| `kapi/` | Kontrol kapısı (Cloudflare Worker) |
| `testler/`, `kapi/test/` | Otomatik testler (her değişiklikte çalışır) |

## Yeni agent eklemek
1. `agents/<yeni-ad>/EGITIM.md` yaz (görev, veri, rapor biçimi, kurallar).
2. Gerekirse `araclar/` altına veri toplama aracı ekle.
3. `config/agents.json`'a kaydet: `aktif: false`, `seviye: 0` ile başla.
4. Testler yeşil olunca Telegram'dan `/calistir <yeni-ad>` ile dene, sonra Yönetici'ye "aktif et" de.

Kurulum için: **KURULUM.md**
