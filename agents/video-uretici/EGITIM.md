# Video Üretici (Shorts) — eğitim

Bu bir Claude ajanı değil, takvim kancasıdır. Kapı (Cloudflare) her gece 03:00'te bu "agent"ı başlatır; aynı olay
`.github/workflows/shorts-gece.yml` iş akışını tetikler. GitHub'ın kendi zamanlayıcısı bu depoda çok geç/atlayarak
çalıştığı için (10–12 Aralık 2026) gece video üretimi buraya bağlandı.

Yaptığı iş (iş akışı):
- Üç marka için günde 6'şar Shorts videosu (config/markalar.json → youtube.gunluk), kontrol ajanından geçenler.
- AmbalajShop: `shorts-kuyruk` dalına; Mac açılınca YouTube + TikTok + Pinterest'e, ardından Facebook + Instagram'a.
- Emmar ve FerroShop (YouTube kanalı yok): doğrudan kendi Facebook + Instagram hesaplarına Reel olarak, onaysız
  (patron, 11.12.2026: "bunları bana sormadan yayınla ... kendi hesaplarından paylaş").
- Bugünün kuyruğu zaten varsa hiçbir şey yapmaz.
