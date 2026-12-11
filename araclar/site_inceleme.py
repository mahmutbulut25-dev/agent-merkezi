"""Salt okunur site incelemesi (11.12.2026 Emmar ↔ FerroShop takası sonrası).

Her markanın gerçek feed'ini okur ve sistemin o siteyle doğru çalışıp çalışmadığını gösterir:
ürün sayısı, kategori dağılımı, ürün/foto adres kalıpları, paylaşım dışı (hariç) ürünler, öncelikli ürünler,
Shorts hikâye türü dağılımı ve kısa ad örnekleri, örnek fotoğraf indirme. Hiçbir şey yazmaz/yayınlamaz.
Kullanım: python3 araclar/site_inceleme.py emmar ferroshop
"""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortak as o  # noqa: E402
import urun_listesi as ul  # noqa: E402


def incele(marka: str) -> None:
    b = o.markalar_yukle()[marka]
    print(f"\n==================== {marka} ({b['site']}) ====================")
    urunler = ul.feed_indir(b["urun_feed"])
    stokta = [u for u in urunler if ul.stokta_mi(u)]
    sayfalar = {ul.ana_link(u["link"]) for u in urunler}
    print(f"feed: {len(urunler)} satır, {len(sayfalar)} ürün sayfası, stokta {len(stokta)} satır")
    hostlar = collections.Counter(urlparse(u["link"]).netloc for u in urunler)
    yollar = collections.Counter("/" + urlparse(u["link"]).path.strip("/").split("/")[0] + "/" for u in urunler)
    foto_host = collections.Counter(urlparse(u["foto"]).netloc for u in urunler)
    print(f"ürün adresi hostları: {dict(hostlar)} · yol kalıbı: {dict(yollar.most_common(4))}")
    print(f"foto hostları: {dict(foto_host.most_common(4))}")
    print(f"fiyatsız satır: {sum(1 for u in urunler if not u.get('fiyat'))}")
    ust = collections.Counter((u.get("kategori") or "(yok)").split(">")[0].strip() for u in stokta)
    print("üst kategoriler (stokta):")
    for k, n in ust.most_common(30):
        ornek = next(u["baslik"] for u in stokta if (u.get("kategori") or "(yok)").split(">")[0].strip() == k)
        print(f"  {n:5d}  {k}   örn: {ornek[:70]}")
    haric = b.get("haric_kelimeler") or []
    hk = [u for u in stokta if haric and ul._iceriyor(u, haric)]
    print(f"hariç (paylaşılmaz): {len(hk)} satır · örnekler: {[u['baslik'][:40] for u in hk[:6]]}")
    kalan = collections.Counter((u.get("kategori") or "").split(">")[0].strip() for u in stokta if u not in hk)
    print(f"hariç sonrası üst kategoriler: {dict(kalan.most_common(12))}")
    onc = b.get("oncelikli_kelimeler") or []
    print(f"öncelikli eşleşen: {sum(1 for u in stokta if onc and ul._iceriyor(u, onc))}")
    # Shorts eşlemesi
    try:
        import shorts_hikaye as sh
        import shorts_uret as su
        turler = collections.Counter(sh.tur_bul(su.sade(u["baslik"]), marka) for u in stokta if u not in hk)
        print(f"Shorts hikâye türleri: {dict(turler)}")
        for u in stokta[:400:40]:
            print(f"   kısa ad: {su.kisa_ad(u['baslik'])!r}  ←  {u['baslik'][:80]!r}")
    except Exception as e:  # noqa: BLE001
        print(f"Shorts eşlemesi denenemedi: {e}")
    # Örnek foto
    try:
        import gorsel_uret
        veri = gorsel_uret.foto_indir(stokta[0]["foto"])
        print(f"örnek foto indirildi: {len(veri)} bayt ({stokta[0]['foto'][:90]})")
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ foto indirilemedi: {e}")
    diakritik = sum(1 for u in stokta if re.search(r"[ăâîșțşţ]", u["baslik"], re.I))
    print(f"başlıklarda Romence harf: {diakritik}/{len(stokta)}")


if __name__ == "__main__":
    for m in sys.argv[1:] or ["emmar", "ferroshop"]:
        try:
            incele(m)
        except Exception as e:  # noqa: BLE001
            print(f"❌ {m}: {e}")
