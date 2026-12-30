"""Hareketli hikâye videosu: N Veo klibi (8'er sn, Google Flow) + altyazı + gerçek ürün son kartı → tek Shorts.

Kullanım:
  python3 araclar/hikaye_video.py --ses-profili klip1.mp4 klip2.mp4 ...
      → her klibin 0,1 sn'lik ses yoğunluğunu yazar (konuşma aralıklarını bulup altyazı zamanlamak için)
  python3 araclar/hikaye_video.py --klipler k1.mp4 k2.mp4 k3.mp4 --plan plan.json \
      --son-kart <günün kuyruk mp4'ü> [--son-kart-bas 16.27] [--tema nea-ursuz] --cikti hikaye.mp4
  (eski biçim --klip1 k1 --klip2 k2 de çalışır)

plan.json: [[bas, bit, "Romence altyazı"], ...] — 0'dan klip toplam süresine kadar BOŞLUKSUZ.
Klip başlangıçları gerçek klip sürelerinden hesaplanır (8 sn'lik kliplerde 0, 8, 16, 24...).
--tema: serinin sabit müziği (aynı tohum → her bölümde aynı melodi), konuşma varken kendiliğinden kısılır.
Son kart: kuyruktaki ürün videosunun son ~4 sn'si (gerçek ürün fotoğrafı + logo + ambalajshop.ro).
--son-kart-bas verilmezse son 4,16 sn alınır.
Şablon ve kurallar: hafiza/hikaye-video/SABLON.md
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shorts_video as sv  # noqa: E402

SON_KART_SURE = 4.16
DIZI_KART_SURE = 3.0
SHORTS_SINIR = 179.0  # YouTube Shorts en fazla 3 dk; güvenli üst sınır


def kareler(yol: str):
    cap = cv2.VideoCapture(yol)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2RGB), (sv.W, sv.H), interpolation=cv2.INTER_CUBIC))
    cap.release()
    return out, fps


class KlipOkuyucu:
    """Klipleri sırayla, kare kare okur (bütün kareleri belleğe almaz: 4–40 klipte de az bellek)."""

    def __init__(self, klipler: list[str], baslar: list[float]):
        self.klipler, self.baslar = klipler, baslar
        self.aktif, self.cap, self.fps, self.idx, self.son = -1, None, 24.0, -1, None

    def _ac(self, k: int):
        if self.cap is not None:
            self.cap.release()
        self.cap = cv2.VideoCapture(self.klipler[k])
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 24
        self.aktif, self.idx, self.son = k, -1, None

    def kare(self, g: float) -> np.ndarray:
        k = max(i for i, b in enumerate(self.baslar) if b <= g + 1e-6)
        hedef = int((g - self.baslar[k]) * self.fps)
        if k != self.aktif or hedef < self.idx:
            self._ac(k)
        while self.idx < hedef:
            ok, f = self.cap.read()
            if not ok:
                break
            self.idx += 1
            self.son = f
        if self.son is None:  # klip bitti / okunamadı: son kareyi koru
            ok, f = self.cap.read()
            self.son = f if ok else np.zeros((sv.H, sv.W, 3), np.uint8)
            self.idx = max(self.idx, 0)
        return cv2.resize(cv2.cvtColor(self.son, cv2.COLOR_BGR2RGB), (sv.W, sv.H), interpolation=cv2.INTER_CUBIC)


class VideoKaynak:
    """Sahnenin zemini tek parça video (KlipOkuyucu'dan)."""

    surekli = True  # shorts_video: sahne geçişinde kaydırma (whip) yapılmaz

    def __init__(self, okuyucu: KlipOkuyucu, sahne_bas: float):
        self.ok, self.bas = okuyucu, sahne_bas
        self.karart = sv._karartma(sv.H)

    def kare(self, t, sure):
        return np.clip(self.ok.kare(self.bas + t).astype(np.float32) * self.karart, 0, 255).astype(np.uint8)


def ses_profili(yol: str) -> str:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(float)
    w = 800
    r = [int(np.sqrt((a[k:k + w] ** 2).mean())) // 100 for k in range(0, len(a) - w, w)]
    return " ".join(f"{i / 10:.1f}:{x}" for i, x in enumerate(r))


def sure(yol: str) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
                                capture_output=True, text=True).stdout.strip())


def klip_baslangiclari(klipler: list[str]) -> tuple[list[float], float]:
    bas, t = [], 0.0
    for k in klipler:
        bas.append(round(t, 3))
        t += sure(k)
    return bas, round(t, 3)


def plan_kontrol(plan: list, toplam: float) -> None:
    """Aralıklar 0'dan başlayıp boşluksuz/çakışmasız toplam süreye kadar gitmeli (yoksa görüntü kısalır, ses kayar)."""
    if not plan:
        raise SystemExit("plan boş")
    t = 0.0
    for bas, bit, _ in plan:
        if abs(bas - t) > 0.05 or bit <= bas:
            raise SystemExit(f"plan aralığı hatalı: {bas}-{bit} (beklenen başlangıç {t:.2f})")
        t = bit
    if abs(t - toplam) > 0.3:
        raise SystemExit(f"plan {t:.2f} sn'de bitiyor, klipler {toplam:.2f} sn")


def tema_muzik(sure_sn: float, tema: str, yol: str) -> str:
    """Serinin kendi müziği: sabit tohumla sentezlenir (telifsiz, her bölümde aynı)."""
    import wave
    m = sv.muzik(sure_sn, random.Random(tema))
    m = m / (np.abs(m).max() + 1e-9) * 0.9
    pcm = (np.clip(m, -1, 1) * 32767).astype(np.int16)
    with wave.open(yol, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sv.SR)
        w.writeframes(pcm.tobytes())
    return yol


def dizi_karti(baslik: str, alt: str, yol: str, cta: str | None = None) -> str:
    """Faz A bitiş kartı: reklamsız dizi kartı (koyu sıcak zemin, dizi adı, yarının bölümü)."""
    from PIL import ImageDraw
    W, H = sv.W, sv.H
    y = np.linspace(0, 1, H)[:, None]
    ust, alt_renk = np.array([58, 32, 24]), np.array([20, 12, 10])
    zemin = (ust * (1 - y) + alt_renk * y)[:, None, :].repeat(W, axis=1).astype(np.uint8).reshape(H, W, 3)
    im = Image.fromarray(zemin)
    d = ImageDraw.Draw(im)

    def ortala(metin, boyut, yy, renk, kalin=True):
        f = sv.font(boyut, kalin)
        satirlar, satir = [], ""
        for k in metin.split():
            deneme = (satir + " " + k).strip()
            if d.textlength(deneme, font=f) > W * 0.84 and satir:
                satirlar.append(satir)
                satir = k
            else:
                satir = deneme
        satirlar.append(satir)
        for i, s_ in enumerate(satirlar):
            d.text(((W - d.textlength(s_, font=f)) / 2, yy + i * boyut * 1.25), s_, font=f, fill=renk)
        return yy + len(satirlar) * boyut * 1.25

    yy = ortala(baslik, int(W * 0.11), H * 0.38, (255, 214, 120))
    d.line([(W * 0.3, yy + 30), (W * 0.7, yy + 30)], fill=(255, 214, 120), width=4)
    yy += 70
    for i, parca in enumerate(p.strip() for p in alt.split("|")):  # "Episodul următor:|Salata de boeuf"
        yy = ortala(parca, int(W * (0.05 if i == 0 else 0.07)), yy, (245, 238, 228) if i == 0 else (255, 255, 255),
                    kalin=i > 0) + 10
    if cta:  # patron 25.12.2026: her videonun sonunda abone ol / paylaş çağrısı
        ortala(cta, int(W * 0.055), H * 0.74, (255, 214, 120))
    im.save(yol)
    return yol


KAPANIS_CTA = "Abonează-te și dă mai departe!"


def kapanis_katmani(cta: str, alt: str, yol: str) -> str:
    """Kapanış klibinin (Nea Ursuz abone/paylaş çağrısı) üstüne: altta CTA altyazısı, onun altında dizi kartı bandı
    (patron 30.12.2026: "sadece altta yazı olsun" — üstte yazı yok)."""
    from PIL import ImageDraw
    W, H = sv.W, sv.H
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = sv.font(int(W * 0.05), True)
    tw = d.textlength(cta, font=f)
    x, y = (W - tw) / 2, H * 0.80 - W * 0.05 * 1.35 - 40
    d.rounded_rectangle([x - 30, y - 18, x + tw + 30, y + W * 0.05 * 1.35], 22, fill=(20, 12, 10, 200))
    d.text((x, y), cta, font=f, fill=(255, 255, 255))
    d.rectangle([0, H * 0.80, W, H], fill=(30, 18, 14, 225))
    fb, fa = sv.font(int(W * 0.075), True), sv.font(int(W * 0.045), False)
    d.text(((W - d.textlength("NEA URSUZ", font=fb)) / 2, H * 0.825), "NEA URSUZ", font=fb, fill=(255, 214, 120))
    alt_metin = " ".join(p.strip() for p in alt.split("|"))
    d.text(((W - d.textlength(alt_metin, font=fa)) / 2, H * 0.905), alt_metin, font=fa, fill=(245, 238, 228))
    im.save(yol)
    return yol


def birlestir(klipler: list[str], plan: list, son_kart: str | None, son_kart_bas: float | None, cikti: str,
              tema: str | None = None, dizi_kart: str | None = None, dizi_adi: str = "NEA URSUZ",
              kapanis_klip: str | None = None, kapanis_cta: str = "") -> None:
    gecici = cikti + ".goruntu.mp4"
    kart = cikti + ".kart.mp4"
    baslar, klip_toplam = klip_baslangiclari(klipler)
    plan_kontrol(plan, klip_toplam)
    okuyucu = KlipOkuyucu(klipler, baslar)
    ilk = KlipOkuyucu(klipler, baslar).kare(0.0)
    kart_sure = SON_KART_SURE if son_kart else float(os.environ.get("KART_SURE", DIZI_KART_SURE))
    toplam = klip_toplam + kart_sure
    if toplam > SHORTS_SINIR and not os.environ.get("UZUN_VIDEO"):
        raise SystemExit(f"toplam {toplam:.1f} sn > {SHORTS_SINIR} sn: Shorts sınırı aşılır (klip çıkar ya da kırp; "
                         "uzun film için UZUN_VIDEO=1)")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{sv.W}x{sv.H}", "-r", str(sv.FPS), "-i", "-", "-c:v", "libx264", "-preset",
                          "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", gecici], stdin=subprocess.PIPE)
    for bas, bit, metin in plan:
        etiket = "AmbalajShop.ro" if son_kart else dizi_adi.title()  # Faz A dizi: ekranda marka yok, dizi adı var
        s = sv.Sahne("tam", Image.fromarray(ilk), metin, sure=bit - bas, marka_ad=etiket)
        sv.sahne_hazirla(s)
        s.canli = VideoKaynak(okuyucu, bas)
        for k in range(round(bit * sv.FPS) - round(bas * sv.FPS)):
            t = k / sv.FPS
            p.stdin.write(sv.kare_ciz(s, t, bas + t, toplam).tobytes())
    p.stdin.close()
    p.wait()
    if son_kart:
        bas = son_kart_bas if son_kart_bas is not None else max(0.0, sure(son_kart) - SON_KART_SURE)
        giris = ["-ss", str(bas), "-i", son_kart]
    elif kapanis_klip:
        png = kapanis_katmani(kapanis_cta or KAPANIS_CTA, dizi_kart or "", cikti + ".kart.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", kapanis_klip, "-i", png, "-t", str(kart_sure), "-an",
                        "-filter_complex", f"[0:v]scale={sv.W}:{sv.H},setsar=1[b];[b][1:v]overlay=0:0,format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-r", str(sv.FPS), kart], check=True)
    else:
        png = dizi_karti(dizi_adi, dizi_kart or "", cikti + ".kart.png", cta=KAPANIS_CTA)
        giris = ["-loop", "1", "-i", png]
    if son_kart or not kapanis_klip:
        subprocess.run(["ffmpeg", "-v", "error", "-y", *giris, "-t", str(kart_sure), "-an",
                        "-vf", f"scale={sv.W}:{sv.H},fade=t=in:st=0:d=0.3", "-c:v", "libx264", "-preset",
                        "veryfast", "-crf", "19", "-r", str(sv.FPS), "-pix_fmt", "yuv420p", kart], check=True)
    zil = ("aevalsrc=0.35*sin(2*PI*1046.5*t)*exp(-3*t)+0.25*sin(2*PI*1568*t)*exp(-3*(t-0.15))*gt(t\\,0.15)"
           ":s=48000:c=stereo")
    n = len(klipler)
    girdiler = ["-i", gecici, "-i", kart]
    for k in klipler:
        girdiler += ["-i", k]
    if kapanis_klip and not son_kart:  # kapanışta zil yerine Nea Ursuz'un kendi sesi
        girdiler += ["-t", str(kart_sure), "-i", kapanis_klip]
    else:
        girdiler += ["-f", "lavfi", "-t", str(kart_sure), "-i", zil]
    zil_i = 2 + n
    fc = "[0:v][1:v]concat=n=2:v=1:a=0[v];"
    for i in range(n):
        fc += f"[{2 + i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];"
    fc += f"[{zil_i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{kart_sure},apad=whole_dur={kart_sure}[az];"
    fc += "".join(f"[a{i}]" for i in range(n)) + "[az]" + f"concat=n={n + 1}:v=0:a=1[konusma];"
    muz = None
    if tema:
        muz = tema_muzik(toplam, tema, cikti + ".tema.wav")
        girdiler += ["-i", muz]
        fc += ("[konusma]asplit=2[k1][kyan];"
               f"[{zil_i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22[m];"
               "[m][kyan]sidechaincompress=threshold=0.03:ratio=10:attack=15:release=350[md];"
               "[k1][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    else:
        fc += "[konusma]loudnorm=I=-14:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *girdiler, "-filter_complex", fc,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", cikti], check=True)
    for f in (gecici, kart, muz, cikti + ".kart.png"):
        if f and os.path.exists(f):
            os.remove(f)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ses-profili", nargs="+")
    ap.add_argument("--klipler", nargs="+")
    ap.add_argument("--klip1")
    ap.add_argument("--klip2")
    ap.add_argument("--tema", help="seri müziği tohumu, ör. nea-ursuz")
    ap.add_argument("--dizi-kart", help="ürün kartı yerine reklamsız dizi kartı alt yazısı, ör. 'Episodul următor: Liftul'")
    ap.add_argument("--dizi-adi", default="NEA URSUZ")
    ap.add_argument("--kapanis-klip", help="dizi kapanışı: Nea Ursuz'un abone/paylaş çağrısı klibi (ilk 3 sn kullanılır)")
    ap.add_argument("--kapanis-cta", default="", help="kapanış klibinde söylenen sözün altyazısı")
    ap.add_argument("--plan")
    ap.add_argument("--son-kart")
    ap.add_argument("--son-kart-bas", type=float)
    ap.add_argument("--cikti", default="hikaye.mp4")
    a = ap.parse_args()
    if a.ses_profili:
        for y in a.ses_profili:
            print(y, ses_profili(y))
        return 0
    plan = json.load(open(a.plan, encoding="utf-8"))
    klipler = a.klipler or [k for k in (a.klip1, a.klip2) if k]
    if not a.son_kart and not a.dizi_kart:
        ap.error("--son-kart veya --dizi-kart gerekli")
    birlestir(klipler, plan, a.son_kart, a.son_kart_bas, a.cikti, a.tema, a.dizi_kart, a.dizi_adi,
              a.kapanis_klip, a.kapanis_cta)
    print(a.cikti, f"{sure(a.cikti):.2f} sn")
    return 0


if __name__ == "__main__":
    sys.exit(main())
