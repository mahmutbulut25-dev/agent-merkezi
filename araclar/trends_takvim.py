"""Google Trends (Romanya) mevsim takvimi → içerik planı. Haftada bir GitHub Actions'ta çalışır.

Kaynak: Google Trends (trends.google.com, pytrends). Canlı sitelerimize hiçbir istek atılmaz.
Kelimeler: config/markalar.json → seo_tohumlar (her kelime AYRI sorgulanır; mevsim şekli doğru çıksın).
Her kelime için son 5 yılın haftalık ilgisi → ay ortalamaları → zirve ve dip aylar, "şimdi yükselişte mi".
Çıktı: hafiza/seo-analist/trends/takvim.json + TAKVIM.md (SEO Uzmanı ve Blog Yazarı okur: yazıyı zirveden
4–8 hafta önce yayınla). Google sınırlarsa (429) o kelime atlanır, akış durmaz; sonuç dosyası eski kalır.
"""
from __future__ import annotations

import json
import sys
import time
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "hafiza" / "seo-analist" / "trends"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def kelimeler(sinir: int = 40) -> list[tuple[str, str]]:
    m = json.loads((KOK / "config" / "markalar.json").read_text(encoding="utf-8"))["markalar"]
    out, gorulen = [], set()
    for marka, a in m.items():
        if not a.get("aktif", True):
            continue
        for k in a.get("seo_tohumlar") or []:
            if k not in gorulen:
                gorulen.add(k)
                out.append((marka, k))
    return out[:sinir]


def mevsim(seri: list[tuple[date, int]]) -> dict | None:
    """Haftalık seri → ay ortalamaları (0–100), zirve/dip aylar, son 8 hafta eğilimi."""
    if not seri or max(v for _, v in seri) == 0:
        return None
    toplam, adet = [0.0] * 12, [0] * 12
    for g, v in seri:
        toplam[g.month - 1] += v
        adet[g.month - 1] += 1
    ort = [round(toplam[i] / adet[i], 1) if adet[i] else 0.0 for i in range(12)]
    en = max(ort) or 1
    ort = [round(100 * x / en) for x in ort]
    sirali = sorted(range(12), key=lambda i: -ort[i])
    son8 = [v for _, v in seri[-8:]]
    once8 = [v for _, v in seri[-16:-8]]
    egilim = None
    if once8 and sum(once8):
        egilim = round(100 * (sum(son8) - sum(once8)) / sum(once8))
    return {"ay_endeksi": ort, "zirve_aylar": [AYLAR[i] for i in sirali[:2]], "dip_ay": AYLAR[sirali[-1]],
            "son8_hafta_degisim_yuzde": egilim, "son_deger": seri[-1][1]}


def main() -> int:
    from pytrends.request import TrendReq
    t = TrendReq(hl="ro-RO", tz=-120, timeout=(10, 30))  # retries verme: pytrends+urllib3 2 TypeError
    sonuc, atlanan, ardisik = {}, [], 0
    for marka, k in kelimeler():
        if ardisik >= 3:  # Google bu IP'yi sınırlıyor: kalanları sonraki haftaya bırak
            atlanan.append(f"{k}: sınır (atlandı)")
            continue
        for deneme in range(2):
            try:
                t.build_payload([k], geo="RO", timeframe="today 5-y")
                df = t.interest_over_time()
                seri = [(i.date(), int(df.loc[i, k])) for i in df.index] if not df.empty else []
                m = mevsim(seri)
                sonuc[k] = {"marka": marka, **m} if m else {"marka": marka, "veri": "yetersiz arama hacmi"}
                ardisik = 0
                break
            except Exception as e:
                if deneme:
                    atlanan.append(f"{k}: {e.__class__.__name__}")
                    ardisik += 1
                else:
                    time.sleep(45)
        time.sleep(8)
    CIKTI.mkdir(parents=True, exist_ok=True)
    eski = {}
    yol = CIKTI / "takvim.json"
    if yol.exists():
        eski = json.loads(yol.read_text(encoding="utf-8")).get("kelimeler", {})
    birlesik = {**eski, **sonuc}  # sınırlanan kelimelerin eski verisi korunur
    yol.write_text(json.dumps({"guncelleme": date.today().isoformat(), "kaynak": "Google Trends, Romanya, son 5 yıl",
                               "kelimeler": birlesik, "atlanan": atlanan}, ensure_ascii=False, indent=1), encoding="utf-8")
    satir = [f"# Google Trends mevsim takvimi (Romanya) — {date.today().isoformat()}",
             "Kural: yazıyı/paylaşımı zirve ayından 4–8 hafta ÖNCE yayınla. Endeks 0–100 (kelimenin kendi en yüksek ayı=100).", ""]
    for ay_i, ay in enumerate(AYLAR):
        zirvede = [k for k, v in birlesik.items() if ay in (v.get("zirve_aylar") or [])]
        if zirvede:
            satir.append(f"- {ay} zirvesi: " + ", ".join(zirvede))
    satir += ["", "Son 8 hafta yükselenler: " + (", ".join(
        f"{k} (+%{v['son8_hafta_degisim_yuzde']})" for k, v in birlesik.items()
        if (v.get("son8_hafta_degisim_yuzde") or 0) >= 20) or "yok")]
    if atlanan:
        satir.append("Google sınırladığı için atlananlar: " + ", ".join(atlanan))
    (CIKTI / "TAKVIM.md").write_text("\n".join(satir) + "\n", encoding="utf-8")
    print(f"{len(sonuc)} kelime güncellendi, {len(atlanan)} atlandı")
    return 0


if __name__ == "__main__":
    sys.exit(main())
