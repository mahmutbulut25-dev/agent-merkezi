"""Fiyat etiketi: yapay zekânın bozduğu fiyat rakamlarını gerçek yazı tipiyle görselin üstüne basar.
Kullanım: python3 araclar/fiyat_etiketi.py GIRIS.png CIKIS.png --fiyat "600,00" --alt "set 500 buc." \
          --merkez 733 433 --yaricap 193
"""
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('giris'); ap.add_argument('cikis')
ap.add_argument('--fiyat', required=True); ap.add_argument('--para', default='RON')
ap.add_argument('--ust', default='De la'); ap.add_argument('--alt', default='')
ap.add_argument('--serit', default='TVA inclus')
ap.add_argument('--merkez', nargs=2, type=int, required=True); ap.add_argument('--yaricap', type=int, required=True)
A = ap.parse_args()
BASE, OUT = A.giris, A.cikis
(CX, CY), R = A.merkez, A.yaricap
K = 4                               # süper örnekleme
F = '/usr/share/fonts/truetype/google-fonts/Poppins-BoldItalic.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-MediumItalic.ttf'

S = (2*R + 60) * K
c = S // 2
lay = Image.new('RGBA', (S, S), (0, 0, 0, 0))

def radial(r_out, inner_rgb, outer_rgb):
    y, x = np.mgrid[0:S, 0:S]
    # ışık sol üstten
    d = np.sqrt((x - c + 0.35*r_out)**2 + (y - c + 0.35*r_out)**2) / (1.6*r_out)
    d = np.clip(d, 0, 1)[..., None]
    col = np.array(inner_rgb)*(1-d) + np.array(outer_rgb)*d
    img = Image.fromarray(np.concatenate([col, np.full((S, S, 1), 255)], 2).astype('uint8'), 'RGBA')
    m = Image.new('L', (S, S), 0)
    ImageDraw.Draw(m).ellipse((c-r_out, c-r_out, c+r_out, c+r_out), fill=255)
    img.putalpha(m)
    return img

Rk = R*K
# gölge
sh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse((c-Rk+6*K, c-Rk+12*K, c+Rk+6*K, c+Rk+12*K), fill=(60, 20, 0, 140))
sh = sh.filter(ImageFilter.GaussianBlur(10*K))
lay = Image.alpha_composite(lay, sh)
# altın halka
lay = Image.alpha_composite(lay, radial(Rk, (255, 236, 150), (196, 132, 20)))
# ince koyu altın çizgi + kırmızı iç
ring = int(15*K)
ImageDraw.Draw(lay).ellipse((c-Rk+ring-2*K, c-Rk+ring-2*K, c+Rk-ring+2*K, c+Rk-ring+2*K), fill=(150, 95, 10, 255))
lay = Image.alpha_composite(lay, radial(Rk-ring, (232, 30, 36), (150, 6, 14)))

d = ImageDraw.Draw(lay)
def yaz(t, y, size, font=F, fill=(255, 255, 255, 255), stroke=0):
    f = ImageFont.truetype(font, size*K)
    w = d.textlength(t, font=f)
    # gölge
    d.text((c - w/2 + 2*K, y*K + 3*K), t, font=f, fill=(90, 0, 0, 160), anchor='la')
    d.text((c - w/2, y*K), t, font=f, fill=fill, anchor='la')
    return f

oy = c//K - R                       # etiketin üst kenarı (yerel)
s_ = R/193
yaz(A.ust, oy + int(50*s_), int(38*s_))
yaz(A.fiyat, oy + int(92*s_), int(84*s_))
yaz(A.para, oy + int(190*s_), int(60*s_))
if A.alt: yaz(A.alt, oy + int(262*s_), int(30*s_), font=FM)

# altın kurdele "TVA inclus"
rw, rh, ry = int(250*s_)*K, int(46*s_)*K, (oy + int(312*s_))*K
x0, x1 = c - rw//2, c + rw//2
rib = Image.new('RGBA', (S, S), (0, 0, 0, 0))
rd = ImageDraw.Draw(rib)
tail = 22*K
rd.polygon([(x0-tail, ry+8*K), (x0+6*K, ry+8*K), (x0+6*K, ry+rh+8*K), (x0-tail, ry+rh+8*K), (x0-tail+14*K, ry+rh//2+8*K)], fill=(170, 110, 15, 255))
rd.polygon([(x1+tail, ry+8*K), (x1-6*K, ry+8*K), (x1-6*K, ry+rh+8*K), (x1+tail, ry+rh+8*K), (x1+tail-14*K, ry+rh//2+8*K)], fill=(170, 110, 15, 255))
rd.rounded_rectangle((x0, ry, x1, ry+rh), radius=6*K, fill=(245, 196, 70, 255), outline=(190, 130, 20, 255), width=2*K)
lay = Image.alpha_composite(lay, rib)
d = ImageDraw.Draw(lay)
f = ImageFont.truetype(F, 30*K)
t = A.serit
w = d.textlength(t, font=f)
d.text((c - w/2, ry + 4*K), t, font=f, fill=(70, 30, 10, 255))

lay = lay.rotate(8, resample=Image.BICUBIC, center=(c, c))
lay = lay.resize((S//K, S//K), Image.LANCZOS)

base = Image.open(BASE).convert('RGBA')
s = S//K
base.alpha_composite(lay, (CX - s//2, CY - s//2))
base.convert('RGB').save(OUT, quality=95)
print('ok', OUT)
