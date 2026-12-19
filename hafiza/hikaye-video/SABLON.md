# AmbalajShop Hikâye Videosu — Şablon v1 (patron onaylı, 17.12.2026)

Günde 1 adet, sadece AmbalajShop. Diğer 6 Shorts üretimi aynen devam eder; hikâye videosu bunlara EK'tir.
Araç: Google Flow (flow.google.com), ücretsiz günlük 50 kredi. Resim (Nano Banana) = 0 kredi,
Veo 3.1 Lite 8 sn klip (Kareler, 9:16, x1) = 10 kredi. Bir video = 2 klip = 20 kredi.

## KESİN KURALLAR (patron)
1. KUTU BOŞ GÖSTERİLİR. "Biz pasta değil, kutu satıyoruz." Kutu/ambalaj açıldığında içinde pasta, pizza,
   yiyecek OLMAZ. Ürün = ambalajın kendisi. Bu kural ASLA atlanmaz. Klipte kutunun içinde yiyecek görünürse
   o klip kullanılmaz (yeniden üret).
2. Hikâyede AmbalajShop'un hızı, ürün çeşitliliği, sağlamlığı ve ekonomik olması anlatılır.
   Sayı/süre/fiyat VERİLMEZ ("24 saatte", "%30 ucuz" yok); genel ifade: rapid, de toate, solide, la preț bun.
3. Kargo dışarıdan AmbalajShop'tan gelir, ürünler tertemiz çıkar. Hiçbir ürün/firma kötülenmez;
   sorun "kutu yok / bitti / yetmedi" gibi bir durumdur, çözüm AmbalajShop'tur (tavsiye eden bir karakter).
4. İlk 3 sn: yakın plan yüz + tek cümlelik sorun (soru/şaşkınlık). AmbalajShop adı 5. sn'den önce geçer.
5. Diyalog ROMENCE, dudak senkronlu, karakterin kendi sesi. Altyazıyı biz ekleriz (Veo'da yazı yok).
6. Başka firmanın logosu/markası/ticari adı yok; kurye kıyafetinde, kutuda, tabelada yazı yok.
7. Video yapay zekâ ile üretildiği belirtilerek yayınlanır (açıklamada "Animație realizată cu inteligență
   artificială."; TikTok/Pinterest AI etiketi). Gerçek müşteri yorumu gibi SUNULMAZ.
8. Aynı ürün art arda kullanılmaz (hafiza/hikaye-video/yapilanlar.md).

## Kalıcı oyuncular
- AmbalajShop kuryesi: genç, güler yüzlü, lacivert ceket, düz sarı şapka (yazısız/logosuz).
- Sektörün kahramanı (ürüne göre): pastacı (kırmızı kazaklı kadın), pizzacı şef, kafe sahibi, büfeci, garson…
- Tavsiye eden arkadaş (ör. sakallı adam, telefonla).
Stil: sıcak, parlak 3D çizgi film; dikey 9:16.

## Yapı (20 sn)
- Klip 1 (0–8 sn) başlangıç karesi = "sorun" resmi: kahraman şaşkın ("…și nicio cutie?!"),
  arkadaş telefonu gösterir: "Liniște! Pe ambalajshop punct ro găsești de toate, rapid și ieftin!",
  kahraman: "Comand acum!"
- Klip 2 (8–16 sn) başlangıç karesi = "teslimat" resmi (kolide çeşitli BOŞ ambalajlar): kurye
  "Livrare rapidă de la AmbalajShop!"; kahraman ürünü çıkarır, içini kameraya gösterir (BOŞ), kapatıp
  üstüne bastırır (sağlam), koliyi gösterir: "Solide, variate și la preț bun!" + göz kırpma.
- 16–20 sn: günün kuyruğundaki o ürün videosunun son kartı (gerçek ürün fotoğrafı + logo + ambalajshop.ro).
Replikler ürüne/sektöre göre değişir ama kurallar aynı kalır.

## Teknik
- Bileştirme: `python3 araclar/hikaye_video.py` (önce `--ses-profili` ile konuşma aralıklarını bul,
  altyazıyı konuşmaya göre zamanla; altyazı kısa, en fazla ~40 karakter).
- Kuyruğa ekleme: shorts-kuyruk dalında sıradaki klasör (07…), urun_link sonuna
  `?utm_source=shorts&utm_campaign=hikaye` (aynı ürünün normal videosuyla karışmasın).
- Yükleme saatlik Mac görevi ile olur (YouTube + TikTok + Pinterest; FB/IG GitHub'dan).

## BAŞLIK KURALI (patron 19.12.2026 — görev metnindeki başlık biçiminin yerine geçer)
YouTube başlığı: "<Romence kanca, ≤60 karakter> | AmbalajShop.ro #Shorts". Marka adı başlıkta olmalı (yapay zekâ aramalarında
YouTube'da marka anılması başlıktan sayılıyor). Toplam ≤ 100 karakter.
