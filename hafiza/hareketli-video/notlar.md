# Nea Ursuz yapım notları (öğrenilen dersler)

## 26.12.2026
- Stil v2 servis kareleri Nano Banana 3'te ÇOK iyi çıktı: tek üretim + "Edit the reference image…" düzenlemeleriyle aynı mekân/yüz/kıyafet korunuyor
  (k03 → k18 bel plan → k10 lift → k11 yakın plan). Kare başına 1 düzenleme genelde yetiyor.
- Düzenleme bazen HİÇ değişmeden aynı resmi döndürüyor (k10 ilk düzeltme); talimatı "Change X only: …" diye tek değişikliğe indir.
- Fotogerçekçi arka planda Nano Banana sobaya/levhaya kendiliğinden dökme harf yazıyor → her kareyi yakınlaştır; küçük harfler OpenCV inpaint ile silinebilir (0 kredi).
- Veo, elde tutulan nesneyi klibin sonunda ÇOĞALTABİLİYOR (k11 7,5 sn'de ikinci fener) → son 1 sn'ye mutlaka bak, gerekirse kurguda kes.
- Bu ortamda konuşmayı yazıya döken araç yok (Hugging Face model indirme engelli) → söz kontrolü silencedetect + ağız açıklığı kareleriyle yapılır.
- ⚠️ "Olağan dışı etkinlik": JS kanca + yükleme yapılan sayfa oturumunda Veo başlatma; aynı Chrome'da iki Flow görevi aynı anda çalışmasın (HESAPLAR.md 26.12 dersi).
