# "INTRĂ ÎN SERIAL" — İZLEYİCİ ÇEKİLİŞİ (patron 26.12.2026 00:55)
Patron: "izleyiciyi de içeri almak için yoruma 'evet' yani 'da' yazıp ismini bırakanlardan çekiliş yapıp misafir oyuncu alınacak
ve ismi de yorumlardan birisinden seçilecek."

## Nasıl işler
- Çağrı: bölüm kapanışında Nea Ursuz kendi sesiyle söyler (KAPANIŞ ÇEKİLİŞ KLİBİ, aşağıda) + açıklamada kurallar.
- Katılım: @neaursuz YouTube veya TikTok videolarının altına "DA" + SADECE MİK ADI (prenume) yazmak. Ücretsiz, satın alma yok.
- Çekiliş: her PAZAR (ilk: 3.01.2027) o haftanın yorumları OKUNUR (sadece okuma; yorumlara cevap/DM YOK — CLAUDE.md gerçek kişi kuralı).
  Geçerli yorumlar listelenir (aynı hesap 1 kez; "DA" + ad içeren; uygunsuz/yanıltıcı ad elenir), python ile rastgele seçilir
  (random.seed = çekiliş tarihi, liste + seçim `hafiza/hareketli-video/cekilis/<tarih>.json`'a kaydedilir → şeffaf, tekrar üretilebilir).
- Ödül: kazananın ADI, sonraki haftanın bir bölümünde MİSAFİR KARAKTERE verilir (ör. sanayiye gelen müşteri "Domnul Andrei").
  Karakterin YÜZÜ kurgusaldır, kazanana benzetilmez; soyadı, fotoğraf, şehir, hesap adı KULLANILMAZ.
  Bölüm açıklamasında: "Personaj invitat: <Prenume> — mulțumim pentru comentariu!" (yalnız ad).
- Ad uygunluk: din/siyaset/marka/ünlü adı, küfür, başka kişiyi hedef alan ad SEÇİLMEZ; tekrar çekilir.

## Açıklamaya eklenecek kısa kurallar (RO) + Türkçesi
RO: "🎬 Intră în serial! Scrie «DA» și prenumele tău în comentarii. În fiecare duminică alegem aleatoriu un comentariu, iar
prenumele câștigătorului devine numele unui personaj invitat într-un episod viitor. Participarea este gratuită, fără premii în
bani sau obiecte; doar pentru persoane de peste 18 ani. Folosim doar prenumele scris în comentariu; personajul este fictiv și nu
seamănă cu participantul. Concursul nu este sponsorizat sau administrat de YouTube/TikTok."
TR: "🎬 Diziye gir! Yorumlara «DA» ve adını yaz. Her pazar rastgele bir yorum seçilir; kazananın adı ilerideki bir bölümde misafir
bir karaktere verilir. Katılım ücretsiz, para veya eşya ödülü yok; 18 yaş üstü. Sadece yorumdaki ad kullanılır; karakter kurgusaldır,
katılımcıya benzemez. Çekiliş YouTube/TikTok tarafından desteklenmez veya yönetilmez."

## KAPANIŞ ÇEKİLİŞ KLİBİ (bir kez üretilir, çekiliş sürdükçe kapanış olarak kullanılır)
- Dosya: hafiza/hareketli-video/kanal/kapanis-cekilis.mp4 · 1 Veo klibi, Nea Ursuz (Algenib), başlangıç karesi Flow'daki k03-0.3.png (iç mekânda kar YOK uyarısı).
- Söz (≤5 sn): "Scrie «DA» și numele tău: poate intri în serial! Abonează-te!" (TR: "«DA» ve adını yaz: belki diziye girersin! Abone ol!")
- Kurgu: --kapanis-klip hafiza/hareketli-video/kanal/kapanis-cekilis.mp4 --kapanis-cta "Scrie «DA» și numele tău – poate intri în serial!" ve
  KART_SURE = gerçek söz süresi + 0,4 sn (ses profili). Toplam ≤179 sn için söz bitimindeki boş kuyruklardan kısalt.
- Hazır olana kadar: standart kapanis-cta.mp4 + açıklamadaki kurallar.

## Hukuk notu (patron kararı gereken tek satır)
Ödül maddi değil (sadece ad), ama yine de bir "kampanya" sayılabilir; yukarıdaki kısa kurallar açıklamada her zaman yer alır.
Emin olmak isterse şirketin avukatı/muhasebecisi tek cümleyle teyit edebilir.
