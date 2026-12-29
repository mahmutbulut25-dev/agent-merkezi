# Shorts yükleme standardı (YouTube 3 marka + TikTok + Pinterest)

Patron, 28.12.2026: "bunları bir standarta oturtalım. ve hata olmasın artık."
Saatlik yükleme görevi her çalışmada bu dosyayı okur ve harfiyen uygular. Görev istemiyle çelişirse bu dosya geçerlidir.
Her adım 28.12.2026'da canlı denendi ve çalıştı.

## 0. Hesap tablosu (değişmez)
| İş | Hesap / giriş | Doğrulama |
|---|---|---|
| AmbalajShop YouTube | office@ambalajshop.ro, kanal "ambalajshop shop" (UCxw_eFTnJ_n-PLd3N89EGeQ) | JS: `document.querySelector('ytcp-navigation-drawer #entity-name, .entity-name')?.innerText` = "ambalajshop shop" |
| Emmar YouTube | emmarromania@gmail.com, kanal UCFzWeSSrlSuBmUPaygDGhCQ | aynı JS = "Emmar România" |
| FerroShop YouTube | novapakro@gmail.com, marka kanalı UC7SS5M5GktY9q-Ix92E57gg | aynı JS = "FerroShop România" |
| TikTok AmbalajShop | @ambalajshop.ro, TikTok'ta "Google ile devam et" → **novapakro@gmail.com** | JS fetch (aşağıda) → username = "ambalajshop.ro" |
| TikTok Nea Ursuz | @neaursuz, Google → matiskutu@gmail.com (yerleşik tarayıcı) | username = "neaursuz" |
| Pinterest | AmbalajShop.ro | sağ üstte "AmbalajShop.ro" |

YASAK hesap: **@ambalajshopshop** ("ambalajshop shop", office@ ile Google girişiyle açılmış boş hesap). Bu hesaba ASLA yükleme yapılmaz.

## 1. Dosyalar
- `file_upload` SADECE `/mnt/user-data/outputs/` altındaki dosyaları yükler (/home/claude ve /tmp REDDEDİLİR).
- Kopyala: `mkdir -p /mnt/user-data/outputs/yukle` → `a1.mp4, a2.mp4` (AmbalajShop), `e1/e2` (Emmar), `f1/f2` (FerroShop).
- 3,8 MB'tan büyükse önce ffmpeg ile küçült, sonra buraya kopyala.
- İş bitince `rm -rf /mnt/user-data/outputs/yukle`.

## 1b. Diyez ve başlık (patron, 29.12.2026: "en popüleri bul ve diyezlere onu da kat, yoksa videolar izlenmiyor", "dikkat çekecek başlıklar")
- Gündem/sezon diyezleri `araclar/sezon_diyez.py` içindedir (29.12.2026'da TikTok'ta gerçek izlenme sayılarıyla ölçüldü; ör. #revelion 1,67 mlr,
  #pentrutine 58,8 mlr, #romania 250 mlr). Gece üretim (shorts_uret.py) bunları YouTube açıklamasına ve FB/IG Reels metnine kendisi koyar,
  başlığın başına sezon ön ekini ekler (ör. "🎆 De Revelion: Cum ambalezi macarons pentru la pachet? | AmbalajShop.ro #Shorts").
- Yüklemede başlık/açıklama JSON'dan AYNEN alınır. Eski bir JSON'da (29.12.2026 öncesi üretim) sezon diyezi yoksa: YouTube açıklamasının son satırında
  #Shorts'tan hemen sonra `sezon_diyez.py youtube` çıktısının ilk diyezini ekle (toplam 12'yi geçmesin). TikTok için 3. bölümdeki formül.
- Sezon diyezi tek başına değil, her zaman marka + ürün diyeziyle birlikte kullanılır. Dini diyez yok (CLAUDE.md).

## 2. YouTube Studio (her video)
1. Markanın upload adresini aç (authuser şart) → 3 sn bekle → kanal adını JS ile doğrula (tablo). Yanlışsa YÜKLEME YAPMA.
2. `find "file input for video upload"` → `file_upload` → 5 sn bekle.
3. Başlık: başlık kutusuna tıkla → cmd+a → `baslik` yaz.
4. **Etiket önerisi penceresini kapat** (başlıktaki #Shorts yüzünden açılır, açıklama kutusunu örter ve tıklamaları çalar):
   `document.querySelectorAll('ytcp-social-suggestions-dropdown tp-yt-paper-dialog').forEach(p=>{try{p.close()}catch(e){}})`
5. Ekran görüntüsü al, açıklama kutusunun YERİNİ ekrandan bul (başlık uzunsa ve etiket önerisi kutusu varsa aşağı kayar), tıkla, `aciklama` yaz. Açıklama yazdıktan sonra 4. adımdaki JS'i tekrar çalıştır.
6. **Doğrula (zorunlu):** `[...document.querySelectorAll('ytcp-uploads-dialog #textbox')].map(e=>e.innerText)` → [0] = baslik, [1] = aciklama (sonda \n olabilir). Uymuyorsa düzelt; uymadan İleri'ye BASMA.
7. "Hayır, çocuklara özel değil" / "No, it's not made for kids" → `find` ile ref al → scroll_to → tıkla → ekranda seçili olduğunu gör.
8. İleri x3 (aralarda 2 sn). Görünürlük ekranında "Herkese açık" seç → yakınlaştırarak seçili olduğunu gör → Yayınla.
9. 4 sn sonra ekran görüntüsü: "Video yayınlandı" ya da "Video işleniyor" (ikisi de yayın tamam) → `find "youtube.com/shorts video link"` ile adresi al (?feature=share kısmını at).
   Yayınla tıklaması bazen tutmaz: ekranda hâlâ Görünürlük sayfası varsa Yayınla'ya bir kez daha bas.
10. Hemen kayıt satırı + commit + push (reddedilirse `git pull --rebase`).
"Tanıt/Promote" düğmesine ASLA dokunma.

## 3. TikTok (AmbalajShop)
1. `https://www.tiktok.com/tiktokstudio/upload` aç → 4 sn bekle.
2. **Hesap kontrolü (zorunlu, ekran görüntüsüne güvenme):**
   `await fetch('https://www.tiktok.com/passport/web/account/info/',{credentials:'include'}).then(r=>r.json()).then(j=>j.data&&j.data.username)`
   - "ambalajshop.ro" → devam.
   - Başka bir şey ("neaursuz", "ambalajshopshop" vb.) → TikTok'u ATLA. Çıkış yapma, hesap değiştirme. Raporun en üstüne yaz:
     "⚠️ Chrome'da TikTok yanlış hesapta (@<kullanıcı adı>). Çıkış yapıp 'Google ile devam et' → novapakro@gmail.com ile girmen yeterli."
3. "Düzenlemekte olduğunuz bir video kaydedilmedi" bandına dokunma (Sil/Devam yok).
4. `find "input type=file video upload"` → `file_upload` → 6 sn bekle.
5. Açıklama kutusuna tıkla → cmd+a → Delete → yaz → Escape.
   Önce bugünün sezon diyezlerini al: `python3 /home/claude/agent-merkezi/araclar/sezon_diyez.py tiktok`
   (29.12.2026 çıktısı: `#revelion #anulnou #pentrutine #romania`). Bunları ASLA atlama (patron 29.12.2026: "şuan ne popüler bunu bul ve o diyezi yaz").
   Normal ürün videosu: `<baslik, #Shorts olmadan> <aciklama ilk satırı>. Detalii pe ambalajshop.ro <sezon diyezi 1> <sezon diyezi 2> #AmbalajShop #ambalaje #horeca #<konu> #pentrutine #romania `
   (toplam 8 = TikTok üst sınırı. Sezon yoksa araç sadece `#pentrutine #romania` verir; boşalan yere #fyp koy.
   Konu: macarons → #macarons, tort/pastane/kek/kutu → #patiserie, pizza → #pizza, kap/caserolă/alüminyum → #caserole, bardak/kahve → #cafenea, take-away → #takeaway.)
   Dizi ("dizi" alanlı) videoda: `aciklama` metni, #Shorts çıkarılmış.
6. `find` ile "Daha fazla göster", "Gönderi içeriğini açıklayın", "AI ile oluşturulmuş içerik", "Paylaş" ref'lerini al.
   "Daha fazla göster" → "Gönderi içeriğini açıklayın" AÇ → ekran görüntüsünde "Markanız" kutusunu işaretle → "AI ile oluşturulmuş içerik" AÇ (pencere çıkarsa "Aç") → ekran görüntüsüyle üçünün de açık olduğunu gör.
7. "Paylaş" → ("Paylaşmaya devam edilsin mi?" çıkarsa "Hemen paylaş") → Gönderiler sayfasında videonun en üstte ve "İçerik inceleniyor" olduğunu gör.
8. Kayıt + commit + push.

## 4. Pinterest (AmbalajShop, "dizi" alanlı videolar hariç)
1. `https://ro.pinterest.com/pin-creation-tool/` → 6 sn bekle (ilk açılışta yükleme kutusu geç gelir; gelmezse 2 sn daha bekle) → sağ üstte "AmbalajShop.ro".
2. `find "input type=file media upload"` → `file_upload` → 6 sn bekle.
3. Başlık, açıklama, bağlantı kutularına sırayla tıkla-yaz (istemdeki biçim).
4. Pano: "Pano" kutusuna tıkla → listeden konuya uyanı seç → yakınlaştırarak doğrula.
5. `find "Yapay zeka ile değiştirildi olarak işaretle"` → scroll_to → tıkla → mavi/açık olduğunu gör.
6. Sağ üstte "Yayınla" kırmızı olunca tıkla (gri "Kaydediliyor…" iken bekle).
7. Yayın 30–90 sn sürer (sol listede "Yayınlanıyor… %50"). Bitti sayılır: taslak listesi boşalır, form sıfırlanır ve/veya "Bul. Beğen. Kaydedin." tanıtım penceresi çıkar. Tanıtım penceresine DOKUNMA; sonraki pin için sayfayı yeniden aç.
8. Kayıt + commit + push.

## 5. Bitiriş
- Açtığın sekmeyi kapat, `/mnt/user-data/outputs/yukle` klasörünü sil.
- Rapor: ⚠️ olan her şey en üstte, yoksa tek cümle.
