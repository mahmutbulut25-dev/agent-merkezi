# Video Üretici (Shorts) — eğitim

> **24.12.2026 PATRON KARARI — AZ VE ÖZ:** "az ve öz video olsun. hareketli videoya öncelik verelim." Ürün Shorts'u
> her marka için günde 6'dan **2'ye** indi (config/markalar.json youtube.gunluk = 2; sadece en iyi 2 ürün). Hareketli
> video önceliği: AmbalajShop'ta günlük "Nea Ursuz" dizisi (hafiza/hareketli-video/).

> **21.12.2026 PATRON KARARI — YILBAŞI/NOEL GÜNDEMDEN ÇIKTI:** "ferro için yılbaşı artık bitti, bundan sonraki paylaşımlar parti kutlama ve yaş günleri için olsun. yılbaşını gündemden düşürüyoruz." FerroShop'ta bundan sonra TÜM paylaşım, video, blog ve LinkedIn/X içerikleri: PARTİ, KUTLAMA, DOĞUM GÜNÜ (balon cifra/litera, lumânări tort, coif, ghirlandă, decor tort, pungi/cutii cadou, masa de petrecere, botez/aniversare). Crăciun/Revelion/brad/glob/Moș/beteală/instalație ürün ve konuları KULLANILMAZ (config: ferroshop.sezon_disi_kelimeler, ürün seçiminde otomatik çıkar). Görsel sahne: doğum günü masası, balonlu salon, çocuk/yetişkin parti — Noel ağacı/kar YOK. Bu not, dosyadaki eski Noel ifadelerinin önüne geçer.

Bu bir Claude ajanı değil, takvim kancasıdır. Kapı (Cloudflare) her gece 03:00'te bu "agent"ı başlatır; aynı olay
`.github/workflows/shorts-gece.yml` iş akışını tetikler. GitHub'ın kendi zamanlayıcısı bu depoda çok geç/atlayarak
çalıştığı için (10–12 Aralık 2026) gece video üretimi buraya bağlandı.

Yaptığı iş (iş akışı):
- Üç marka için günde 6'şar Shorts videosu (config/markalar.json → youtube.gunluk), kontrol ajanından geçenler.
- AmbalajShop: `shorts-kuyruk` dalına; Mac açılınca YouTube + TikTok + Pinterest'e, ardından Facebook + Instagram'a.
- Emmar / FerroShop (12.12.2026'dan beri YouTube kanalları var: Emmar România, FerroShop România): gece hemen kendi Facebook + Instagram'ına; ayrıca `shorts-kuyruk` dalında `emmar/`, `ferroshop/` alt klasörlerine → Mac açılınca kendi YouTube kanallarına.
- Emmar ve FerroShop (YouTube kanalı yok): doğrudan kendi Facebook + Instagram hesaplarına Reel olarak, onaysız
  (patron, 11.12.2026: "bunları bana sormadan yayınla ... kendi hesaplarından paylaş").
- Bugünün kuyruğu zaten varsa hiçbir şey yapmaz.
