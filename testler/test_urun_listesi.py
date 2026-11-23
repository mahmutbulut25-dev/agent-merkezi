import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

import urun_listesi as ul  # noqa: E402

FEED = b"""<?xml version="1.0"?>
<rss xmlns:g="http://base.google.com/ns/1.0" version="2.0"><channel>
<item><g:id>1</g:id><g:title>Cutie pizza 32 cm</g:title><g:price>1.20 RON</g:price>
 <g:link>https://ambalajshop.ro/urun/cutie-pizza?v=1</g:link><g:image_link>https://ambalajshop.ro/storage/a.webp</g:image_link>
 <g:availability>in_stock</g:availability></item>
<item><g:id>2</g:id><g:title>Cutie pizza 40 cm</g:title><g:price>1.50 RON</g:price>
 <g:link>https://ambalajshop.ro/urun/cutie-pizza?v=2</g:link><g:image_link>https://ambalajshop.ro/storage/a.webp</g:image_link>
 <g:availability>in stock</g:availability></item>
<item><g:id>3</g:id><g:title>Detergent Persil 10 kg</g:title><g:price>68 RON</g:price>
 <g:link>https://emmar.ro/produs/persil</g:link><g:image_link>https://emmar.ro/p.webp</g:image_link>
 <g:availability>in stock</g:availability></item>
<item><g:id>4</g:id><g:title>Glob de Craciun rosu</g:title><g:price>5 RON</g:price>
 <g:link>https://emmar.ro/produs/glob</g:link><g:image_link>https://emmar.ro/g.webp</g:image_link>
 <g:availability>in stock</g:availability></item>
<item><g:id>5</g:id><g:title>Pahar stoc epuizat</g:title><g:price>1 RON</g:price>
 <g:link>https://emmar.ro/produs/pahar</g:link><g:image_link>https://emmar.ro/x.webp</g:image_link>
 <g:availability>out_of_stock</g:availability></item>
<item><g:id>6</g:id><g:title>Fara poza</g:title><g:link>https://emmar.ro/produs/y</g:link></item>
</channel></rss>"""


def test_feed_cozumlenir():
    u = ul.feed_cozumle(FEED)
    assert len(u) == 5 and u[0]["foto"].startswith("https://")


def test_varyantlar_birlesir_haric_ve_stok_cikar():
    u = ul.feed_cozumle(FEED)
    a = ul.adaylari_sec(u, {"haric_kelimeler": ["persil"]}, set(), 10, "t")
    basliklar = sorted(x["baslik"] for x in a)
    assert basliklar == ["Cutie pizza 32 cm", "Glob de Craciun rosu"]
    pizza = [x for x in a if "pizza" in x["baslik"]][0]
    assert pizza["varyant_sayisi"] == 2 and pizza["link"] == "https://ambalajshop.ro/urun/cutie-pizza"


def test_oncelikli_one_gelir_ve_tekrar_edilmez():
    u = ul.feed_cozumle(FEED)
    a = ul.adaylari_sec(u, {"oncelikli_kelimeler": ["craciun"]}, set(), 10, "t")
    assert a[0]["baslik"] == "Glob de Craciun rosu" and a[0]["oncelikli"]
    a2 = ul.adaylari_sec(u, {}, {"https://emmar.ro/produs/glob"}, 10, "t")
    assert all("Glob" not in x["baslik"] for x in a2)
