"""AmbalajShop hikâye videosu: 2 Veo klibi (8'er sn, Google Flow) + altyazı + gerçek ürün son kartı → tek Shorts.

Kullanım:
  python3 araclar/hikaye_video.py --ses-profili klip1.mp4 klip2.mp4
      → her klibin 0,1 sn'lik ses yoğunluğunu yazar (konuşma aralıklarını bulup altyazı zamanlamak için)
  python3 araclar/hikaye_video.py --klip1 k1.mp4 --klip2 k2.mp4 --plan plan.json \
      --son-kart <günün kuyruk mp4'ü> [--son-kart-bas 16.27] --cikti hikaye.mp4

plan.json: [[bas, bit, "Romence altyazı"], ...]  (0–16 sn arası, klip1 = 0–8, klip2 = 8–16)
Son kart: kuyruktaki ürün videosunun son ~4 sn'si (gerçek ürün fotoğrafı + logo + ambalajshop.ro).
--son-kart-bas verilmezse son 4,16 sn alınır.
Şablon ve kurallar: hafiza/hikaye-video/SABLON.md
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shorts_video as sv  # noqa: E402

SON_KART_SURE = 4.16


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


class VideoKaynak:
    """Sahnenin zemini tek parça video: parçalar [(global_baslangic, kareler, fps, ofset)]."""

    surekli = True  # shorts_video: sahne geçişinde kaydırma (whip) yapılmaz

    def __init__(self, parcalar, sahne_bas):
        self.parcalar, self.bas = parcalar, sahne_bas
        self.karart = sv._karartma(sv.H)

    def kare(self, t, sure):
        g = self.bas + t
        bas, kar, fps, ofs = [p for p in self.parcalar if p[0] <= g + 1e-6][-1]
        i = min(int((g - bas + ofs) * fps), len(kar) - 1)
        return np.clip(kar[i].astype(np.float32) * self.karart, 0, 255).astype(np.uint8)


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


def birlestir(k1: str, k2: str, plan: list, son_kart: str, son_kart_bas: float | None, cikti: str) -> None:
    gecici = cikti + ".goruntu.mp4"
    kart = cikti + ".kart.mp4"
    a1, f1 = kareler(k1)
    a2, f2 = kareler(k2)
    parcalar = [(0.0, a1, f1, 0.0), (8.0, a2, f2, 0.0)]
    toplam = 16.0 + SON_KART_SURE
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{sv.W}x{sv.H}", "-r", str(sv.FPS), "-i", "-", "-c:v", "libx264", "-preset",
                          "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", gecici], stdin=subprocess.PIPE)
    for bas, bit, metin in plan:
        s = sv.Sahne("tam", Image.fromarray(a1[0]), metin, sure=bit - bas, marka_ad="AmbalajShop.ro")
        sv.sahne_hazirla(s)
        s.canli = VideoKaynak(parcalar, bas)
        for k in range(round(bit * sv.FPS) - round(bas * sv.FPS)):
            t = k / sv.FPS
            p.stdin.write(sv.kare_ciz(s, t, bas + t, toplam).tobytes())
    p.stdin.close()
    p.wait()
    bas = son_kart_bas if son_kart_bas is not None else max(0.0, sure(son_kart) - SON_KART_SURE)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(bas), "-i", son_kart, "-t", str(SON_KART_SURE), "-an",
                    "-vf", f"scale={sv.W}:{sv.H}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                    "-r", str(sv.FPS), "-pix_fmt", "yuv420p", kart], check=True)
    zil = ("aevalsrc=0.35*sin(2*PI*1046.5*t)*exp(-3*t)+0.25*sin(2*PI*1568*t)*exp(-3*(t-0.15))*gt(t\\,0.15)"
           ":s=48000:c=stereo")
    fc = ("[0:v][1:v]concat=n=2:v=1:a=0[v];"
          "[2:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
          "[3:a]aresample=48000,aformat=channel_layouts=stereo[a2];"
          "[4:a]aformat=channel_layouts=stereo[a3];"
          "[a1][a2][a3]concat=n=3:v=0:a=1,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", gecici, "-i", kart, "-i", k1, "-i", k2,
                    "-f", "lavfi", "-t", str(SON_KART_SURE), "-i", zil, "-filter_complex", fc,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", cikti], check=True)
    for f in (gecici, kart):
        os.remove(f)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ses-profili", nargs="+")
    ap.add_argument("--klip1")
    ap.add_argument("--klip2")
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
    birlestir(a.klip1, a.klip2, plan, a.son_kart, a.son_kart_bas, a.cikti)
    print(a.cikti, f"{sure(a.cikti):.2f} sn")
    return 0


if __name__ == "__main__":
    sys.exit(main())
