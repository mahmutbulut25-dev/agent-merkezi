#!/usr/bin/env python3
"""Sezon / gündem diyezleri + dikkat çeken başlık ön eki (patron, 29.12.2026: "şuan ne popüler bunu bul ve o diyezi yaz.
örnek yılbaşı", "bunu bütün sosyal medya platformları için yap ... yoksa videolar izlenmiyor", "insanların dikkatini
çekecek başlıklar seç").

Ölçüm (29.12.2026, TikTok /api/challenge/detail, toplam izlenme): revelion 1,67 mlr · anulnou 337 mn · revelion2027
65 mn (yeni, hızla büyüyor) · craciun 5,9 mlr · sarbatori 1,33 mlr · iarna 2,17 mlr · ianuarie 189 mn ·
ziuaindragostitilor 236 mn · valentinesday 172 mlr · dragobete 184 mn · martisor 301 mn · 8martie 843 mn ·
primavara 649 mn · 1iunie 246 mn · vara 3,7 mlr · scoala 6,0 mlr · toamna 684 mn · halloween 583 mlr ·
blackfriday 119 mlr · blackfridayromania 156 mn. Romanya keşif: pentrutine 58,8 mlr · romania 250 mlr ·
tiktokromania 50,7 mlr. (TikTok Creative Center'da Romanya bölgesi yok; bu yüzden doğrudan sayıldı.)
Konu: horeca 2,3 mlr · takeaway 8,9 mlr · macarons 4,7 mlr · tort 3,5 mlr · patiserie 329 mn · cofetarie 259 mn ·
cafenea 280 mn · pizza 188 mlr · umor 18,7 mlr · amuzant 13,8 mlr · animatie 498 mn.

KURALLAR: dini sembol/ritüel diyezi yok (Paște vb. EKLENMEDİ; Crăciun/Revelion bayram selamı sayılır, CLAUDE.md).
Sezon diyezi konu dışı tek başına kullanılmaz; her zaman marka + ürün diyeziyle birlikte gelir.
Kullanım:  python3 araclar/sezon_diyez.py            → bugünün sezon diyezleri + başlık ön eki
           python3 araclar/sezon_diyez.py tiktok     → TikTok açıklamasının sonuna eklenecek sezon+keşif diyezleri
           python3 araclar/sezon_diyez.py youtube emmar → marka özel (Emmar kışın #iarna)
"""
from __future__ import annotations

import datetime as dt
import re
import sys

# (başlangıç AA-GG, bitiş AA-GG, [diyezler en güçlüden], başlık ön eki) — ilk eşleşen kullanılır, sıra önemli.
SEZONLAR = [
    ("12-26", "12-31", ["#revelion", "#anulnou", "#revelion{yil1}"], "🎆 De Revelion:"),
    ("01-01", "01-02", ["#anulnou", "#revelion", "#lamultiani"], "🎆 La mulți ani!"),
    ("01-03", "01-31", ["#iarna", "#ianuarie"], "❄️"),
    ("02-01", "02-14", ["#valentinesday", "#ziuaindragostitilor"], "❤️ De Valentine's Day:"),
    ("02-15", "02-24", ["#dragobete", "#iarna"], "❤️ De Dragobete:"),
    ("02-25", "03-08", ["#8martie", "#martisor"], "🌷 De 8 Martie:"),
    ("03-09", "05-24", ["#primavara"], "🌷"),
    ("05-25", "06-01", ["#1iunie", "#vara"], "🎈 De 1 Iunie:"),
    ("06-02", "08-31", ["#vara"], "☀️"),
    ("09-01", "09-20", ["#scoala", "#toamna"], "🍂"),
    ("10-20", "10-31", ["#halloween", "#toamna"], "🎃 De Halloween:"),
    ("09-21", "11-10", ["#toamna"], "🍂"),
    ("11-11", "11-30", ["#blackfriday", "#blackfridayromania"], "🔥 Black Friday:"),
    ("12-01", "12-25", ["#craciun", "#sarbatori"], "🎄 De Crăciun:"),
]

# Romanya keşif diyezleri (platform başına; ölçülen en büyük, konuyla çelişmeyen).
KESIF = {"tiktok": ["#pentrutine", "#romania"], "youtube": ["#romania"], "instagram": [], "facebook": ["#romania"]}


def bugun() -> dt.date:
    """Bükreş tarihi (UTC+2; kış saatine göre yeterli)."""
    return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=2)).date()


# Doğum günü / aile kutlaması ürünü (ör. "Baloane cifra 3", "La mulți ani" banner): bayram ön eki çelişir
# ("De Revelion: petrecere de 3 ani?") → ön ek "🎈", diyezler önce #petrecere (2,19 mlr) #lamultiani (1,6 mlr).
DOGUM_GUNU = re.compile(r"cifr|aniversar|zi de na|ziua de na|happy birthday|la mul|majorat|botez|nunt|\b\d+ ani\b", re.I)


def sezon(tarih: dt.date | None = None, marka: str | None = None, konu: str = "") -> tuple[list[str], str]:
    t = tarih or bugun()
    ag = t.strftime("%m-%d")
    for bas, bit, diyez, on_ek in SEZONLAR:
        if bas <= ag <= bit:
            yil1 = t.year + 1 if t.month == 12 else t.year
            s, e = [d.format(yil1=yil1) for d in diyez], on_ek
            break
    else:
        s, e = [], ""
    # Emmar (tesisat/hırdavat): bayram ön eki ürüne zorlama durur → kışın "❄️ Iarna:" + #iarna (2,17 mlr, ısıtma/tesisatla
    # gerçekten ilgili), bayram diyezi ikinci sırada kalır. Diğer aylarda ön ek yok, sezon diyezi aynen.
    if konu and DOGUM_GUNU.search(konu):
        return birlestir(["#petrecere", "#lamultiani"], [x for x in s if x not in ("#craciun", "#sarbatori")]), "🎈"
    if marka == "emmar":
        if t.month in (12, 1, 2):
            return birlestir(["#iarna"], s), "❄️ Iarna:"
        return s, ""
    return s, e


def diyezler(platform: str = "youtube", tarih: dt.date | None = None, adet: int = 2, marka: str | None = None,
             konu: str = "") -> list[str]:
    s, _ = sezon(tarih, marka, konu)
    return s[:adet] + KESIF.get(platform, [])


def baslik_on_ek(baslik: str, sinir: int, tarih: dt.date | None = None, marka: str | None = None,
                 konu: str = "") -> str:
    """Başlığın başına sezon ön ekini koyar (sığarsa). Ön ek iddia içermez, sadece dönemi söyler."""
    _, on_ek = sezon(tarih, marka, konu or baslik)
    if not on_ek or baslik.startswith(on_ek):
        return baslik
    yeni = f"{on_ek} {baslik}"
    return yeni if len(yeni) <= sinir else baslik


def birlestir(*gruplar: list[str], sinir: int | None = None) -> list[str]:
    """Sırayı koruyarak tekrarsız birleştir (büyük/küçük harf duyarsız), isteğe bağlı üst sınır."""
    out, gor = [], set()
    for g in gruplar:
        for d in g:
            k = d.lower()
            if d and k not in gor:
                gor.add(k)
                out.append(d)
    return out[:sinir] if sinir else out


if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else ""
    mk = sys.argv[2] if len(sys.argv) > 2 else None
    if p:
        print(" ".join(diyezler(p, marka=mk)))
    else:
        s, e = sezon(marka=mk)
        print(f"{bugun()} sezon diyezleri: {' '.join(s) or '-'} | başlık ön eki: {e or '-'}")
